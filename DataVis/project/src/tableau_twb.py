"""Write packaged Tableau workbooks (.twbx): a .twb (XML) and its data as a Tableau extract (.hyper).

Tableau Public only opens workbooks whose data is an extract, so each CSV is copied into one. The XML
holds the parts Tableau needs: the connection, the columns, one "column instance" per field used on a shelf (field + aggregation), the worksheets
(shelves, marks, encodings, axes) and a dashboard of fixed size.
"""
from xml.sax.saxutils import escape, quoteattr

import tempfile
import zipfile
from pathlib import Path

import pandas as pd
from tableauhyperapi import (NULLABLE, Connection, CreateMode, HyperProcess, Inserter, SqlType, TableDefinition,
                             TableName, Telemetry)

INK, INK2 = "#222222", "#666666"
DERIVATION = {"none": "None", "avg": "Avg", "sum": "Sum", "attr": "Attribute"}


def q(s):
    return quoteattr(str(s))


class Source:
    """One CSV file. `calcs`: {name: (datatype, formula)}; `colors`: {field: {value: hex}};
    `geo`: {field: semantic role}."""

    def __init__(self, csv, df, calcs=None, colors=None, geo=None):
        self.csv, self.stem, self.df = csv, csv.rsplit(".", 1)[0], df
        self.id = "federated." + csv.replace(".", "_")
        self.calcs, self.colors, self.geo = calcs or {}, colors or {}, geo or {}

    def datatype(self, f):
        if f in self.calcs:
            return self.calcs[f][0]
        s = self.df[f]
        return ("integer" if pd.api.types.is_integer_dtype(s) else
                "real" if pd.api.types.is_float_dtype(s) else "string")

    def column(self, f):
        t = self.datatype(f)
        num = t != "string"
        a = f"datatype='{t}' name={q(f'[{f}]')} role='{'measure' if num else 'dimension'}' type='{'quantitative' if num else 'nominal'}'"
        if f in self.geo:
            a += f" semantic-role={q(self.geo[f])}"
        if f in self.calcs:
            return f"<column caption={q(f)} {a}><calculation class='tableau' formula={q(self.calcs[f][1])} /></column>"
        return f"<column {a} />"

    def write_hyper(self, path):
        """The data as a Tableau extract, one table [Extract].[Extract]."""
        types = {"integer": SqlType.big_int(), "real": SqlType.double(), "string": SqlType.text()}
        table = TableDefinition(TableName("Extract", "Extract"),
                                [TableDefinition.Column(c, types[self.datatype(c)], NULLABLE) for c in self.df.columns])
        with HyperProcess(Telemetry.DO_NOT_SEND_USAGE_DATA_TO_TABLEAU, parameters={"log_config": ""}) as hyper:
            with Connection(hyper.endpoint, str(path), CreateMode.CREATE_AND_REPLACE) as con:
                con.catalog.create_schema("Extract")
                con.catalog.create_table(table)
                rows = self.df.astype(object).where(self.df.notna(), None).values.tolist()
                with Inserter(con, table) as ins:
                    ins.add_rows(rows)
                    ins.execute()

    def xml(self):
        fields = "\n".join("      " + self.column(f) for f in [*self.df.columns, *self.calcs])
        inst, enc = "", ""
        for f, m in self.colors.items():
            inst += f"\n      <column-instance column='[{f}]' derivation='None' name='[none:{f}:nk]' pivot='key' type='nominal' />"
            maps = "".join(f"<map to='{c}'><bucket>{escape(chr(34) + v + chr(34))}</bucket></map>" for v, c in m.items())
            enc += f"<encoding attr='color' field='[none:{f}:nk]' type='palette'>{maps}</encoding>"
        style = f"\n      <style><style-rule element='mark'>{enc}</style-rule></style>" if enc else ""
        return f"""    <datasource caption={q(self.csv)} inline='true' name='{self.id}' version='18.1'>
      <connection class='federated'>
        <named-connections>
          <named-connection caption={q(self.stem)} name='hyper.{self.stem}'>
            <connection authentication='auth-none' class='hyper' dbname={q(f'Data/{self.stem}.hyper')} default-settings='yes' schema='Extract' sslmode='' tablename='Extract' username='tableau_internal_user' />
          </named-connection>
        </named-connections>
        <relation connection='hyper.{self.stem}' name='Extract' table='[Extract].[Extract]' type='table' />
      </connection>
{fields}{inst}{style}
    </datasource>"""


class Sheet:
    def __init__(self, name, src, title=None, subtitle=None, font=13, title_size=20):
        self.name, self.src, self.title, self.subtitle = name, src, title, subtitle
        self.used, self.axis, self.panes, self.sorts, self.extra = {}, [], [], [], []
        self.rows = self.cols = ""
        self.font, self.title_size, self.formats = font, title_size, {}
        self.legend, self.map = [], False

    def f(self, field, agg="none", kind=None):
        """Reference to a field on a shelf. kind: 'qk' continuous, 'nk'/'ok' discrete."""
        kind = kind or ("nk" if self.src.datatype(field) == "string" else "qk")
        name = f"[{agg}:{field}:{kind}]"
        self.used[name] = (field, agg, kind)
        return f"[{self.src.id}].{name}"

    def axis_opt(self, ref, scope, title=None, lo=None, hi=None, reverse=False, dual=False, hide=False):
        if lo is not None or reverse:
            r = f" max='{hi}' min='{lo}' range-type='fixed'" if lo is not None else ""
            self.axis.insert(0, f"<encoding attr='space' class='0' field='{ref}' field-type='quantitative'{r}"
                             f"{' reverse=' + chr(39) + 'true' + chr(39) if reverse else ''} scope='{scope}' type='space' />")
        if dual:
            self.axis.insert(0, f"<encoding attr='space' class='1' field='{ref}' field-type='quantitative' fold='true'"
                             f" scope='{scope}' synchronized='true' type='space' />")
            self.axis.append(f"<format attr='display' class='1' field='{ref}' scope='{scope}' value='false' />")
        if hide:
            self.axis.append(f"<format attr='display' class='0' field='{ref}' scope='{scope}' value='false' />")
        if title is not None:
            self.axis.append(f"<format attr='title' class='0' field='{ref}' scope='{scope}' value={q(title)} />")

    def pane(self, mark, enc=(), style=(), labels=None, attrs="", lines=(), size=None, align=None):
        """enc: [(channel, ref)], channel in color / size / lod / path / text / geometry."""
        e = "".join(f"<{c} column='{r}' />" for c, r in enc)
        st = "".join(f"<format attr='{a}' value='{v}' />" for a, v in style)
        if labels:
            st += "<format attr='mark-labels-show' value='true' />"
            st += "".join(f"<format attr='{a}' value='{v}' />" for a, v in labels.items())
        if size:
            st += f"<format attr='size' value='{size}' />"
        cell = "".join(f"<format attr='{a}' value='{v}' />" for a, v in (align or {}).items())
        cell += "".join(f"<format attr='text-format' field='{r}' value='{v}' />" for r, v in self.formats.items())
        cell = f"<style-rule element='cell'>{cell}</style-rule>" if cell else ""
        self.panes.append(f"""          <pane selection-relaxation-option='selection-relaxation-allow'{attrs}>
            <view><breakdown value='auto' /></view>
            <mark class='{mark}' />
            <encodings>{e}</encodings>
            {''.join(lines)}
            <style>{cell}<style-rule element='mark'>{st}</style-rule></style>
          </pane>""")

    @staticmethod
    def constant_line(ref, value, i):
        return (f"<reference-line axis-column='{ref}' enable-instant-analytics='true' fill-above='false' "
                f"fill-below='false' formula='constant' id='refline{i}' label-type='none' scope='per-table' "
                f"symmetric='false' value='{value}' value-column='{ref}' z-order='{i + 1}' />")

    def sort_by(self, ref, using, direction="ASC"):
        self.sorts.append(f"<sort class='computed' column='{ref}' direction='{direction}' using='{using}' />")

    def sort_manual(self, ref, values):
        b = "".join(f"<bucket>{escape(chr(34) + v + chr(34))}</bucket>" for v in values)
        self.sorts.append(f"<sort class='manual' column='{ref}' direction='ASC'><dictionary>{b}</dictionary></sort>")

    def xml(self):
        s = self.src
        names = list(dict.fromkeys(f for f, _, _ in self.used.values()))
        for n in list(names):  # a calculation needs the columns of its formula
            if n in s.calcs:
                names += [c for c in s.df.columns if f"[{c}]" in s.calcs[n][1] and c not in names]
        deps = [s.column(n) for n in names]
        for name, (f, agg, kind) in self.used.items():
            t = {"qk": "quantitative", "ok": "ordinal", "nk": "nominal"}[kind]
            deps.append(f"<column-instance column='[{f}]' derivation='{DERIVATION[agg]}' name='{name}' pivot='key' type='{t}' />")
        title = ""
        if self.title:
            title = f"<run bold='true' fontcolor='{INK}' fontsize='{self.title_size}'>{escape(self.title)}</run>"
            if self.subtitle:
                title += f"<run>Æ&#10;</run><run fontcolor='{INK2}' fontsize='14'>{escape(self.subtitle)}</run>"
            title = f"\n      <layout-options><title><formatted-text>{title}</formatted-text></title></layout-options>"
        ax = f"<style-rule element='axis'>{''.join(self.axis)}</style-rule>" if self.axis else ""
        maps = "<mapsources><mapsource name='Tableau' /></mapsources>" if self.map else ""
        d = "\n            ".join(deps)
        nl = "\n"
        return f"""    <worksheet name={q(self.name)}>{title}
      <table>
        <view>
          <datasources><datasource caption={q(s.csv)} name='{s.id}' /></datasources>
          {maps}
          <datasource-dependencies datasource='{s.id}'>
            {d}
          </datasource-dependencies>
          {''.join(self.sorts)}
          <aggregation value='true' />
        </view>
        <style>{ax}{''.join(self.extra)}<style-rule element='worksheet'><format attr='font-size' value='{self.font}' /></style-rule></style>
        <panes>
{nl.join(self.panes)}
        </panes>
        <rows>{self.rows}</rows>
        <cols>{self.cols}</cols>
      </table>
    </worksheet>"""

    def window(self):
        cards = "".join(f"<card pane-specification-id='{i}' param='{r}' type='color' />" for i, r in self.legend)
        right = f"<edge name='right'><strip size='160'>{cards}</strip></edge>" if cards else ""
        return f"""    <window class='worksheet' maximized='true' name={q(self.name)}>
      <cards>
        <edge name='left'><strip size='160'><card type='pages' /><card type='filters' /><card type='marks' /></strip></edge>
        <edge name='top'><strip size='31'><card type='columns' /></strip><strip size='31'><card type='rows' /></strip><strip size='31'><card type='title' /></strip></edge>
        {right}
      </cards>
      <viewpoint><zoom type='entire-view' /></viewpoint>
    </window>"""


def write_twbx(path, sheets, dashboard=None):
    """dashboard: dict(name, size=(w, h), zones=[(sheet name or legend tuple, x, y, w, h)]) with zones in
    1/100000 of the dashboard."""
    sources = list({id(s.src): s.src for s in sheets}.values())
    dash, windows = "", [s.window() for s in sheets]
    if dashboard:
        w, h = dashboard["size"]
        z = "".join(
            f"<zone h='{zh}' id='{i + 10}' name={q(n)} w='{zw}' x='{x}' y='{y}'{extra} />"
            for i, (n, extra, x, y, zw, zh) in enumerate(dashboard["zones"]))
        dash = f"""  <dashboards>
    <dashboard name={q(dashboard['name'])}>
      <style />
      <size maxheight='{h}' maxwidth='{w}' minheight='{h}' minwidth='{w}' sizing-mode='fixed' />
      <zones><zone h='100000' id='4' type-v2='layout-basic' w='100000' x='0' y='0'>{z}</zone></zones>
    </dashboard>
  </dashboards>
"""
        windows = [w_.replace(" maximized='true'", "") for w_ in windows]
        windows.append(f"    <window class='dashboard' maximized='true' name={q(dashboard['name'])}>"
                       "<viewpoints>" + "".join(f"<viewpoint name={q(s.name)}><zoom type='entire-view' /></viewpoint>"
                                                for s in sheets) + "</viewpoints><active id='-1' /></window>")
    nl = "\n"
    xml = f"""<?xml version='1.0' encoding='utf-8' ?>
<workbook source-build='2025.1.0' source-platform='win' version='18.1' xmlns:user='http://www.tableausoftware.com/xml/user'>
  <preferences />
  <datasources>
{nl.join(s.xml() for s in sources)}
  </datasources>
  <worksheets>
{nl.join(s.xml() for s in sheets)}
  </worksheets>
{dash}  <windows>
{nl.join(windows)}
  </windows>
</workbook>
"""
    path = Path(path)
    with tempfile.TemporaryDirectory() as tmp, zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr(path.stem + ".twb", xml)
        for s in sources:
            s.write_hyper(Path(tmp) / f"{s.stem}.hyper")
            z.write(Path(tmp) / f"{s.stem}.hyper", f"Data/{s.stem}.hyper")
    print("wrote", path)
