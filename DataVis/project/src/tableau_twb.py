"""Write a small Tableau workbook (.twb) that opens a CSV extract placed next to it.

The workbook holds one worksheet: one field on Columns, one on Rows, a mark type, and optional
Color / Detail / Label encodings. Tableau re-reads the CSV when it opens the file, so the column list
only needs names and types. Fields are written with Tableau's derivation prefixes
(none: for dimensions, sum:/avg: for measures).
"""
from xml.sax.saxutils import quoteattr

import pandas as pd


def _type(s: pd.Series):
    if pd.api.types.is_integer_dtype(s):
        return "integer", "quantitative"
    if pd.api.types.is_float_dtype(s):
        return "real", "quantitative"
    return "string", "nominal"


def _ref(ds, field, df, agg):
    dtype, kind = _type(df[field])
    if kind == "quantitative" and agg:
        return f"[{ds}].[{agg}:{field}:qk]"
    suffix = "ok" if kind == "quantitative" else "nk"
    return f"[{ds}].[none:{field}:{suffix}]"


def write_twb(path, csv_name, df, sheet, cols, rows, mark="Circle", color=None, detail=None, label=None,
              cols_agg="sum", rows_agg="sum", title=None):
    """cols/rows: field names; *_agg: 'sum', 'avg' or None (None = use the field as a dimension)."""
    ds = "federated." + csv_name.replace(".", "_")
    columns = []
    for c in df.columns:
        dtype, kind = _type(df[c])
        role = "measure" if kind == "quantitative" else "dimension"
        columns.append(f"      <column datatype='{dtype}' name='[{c}]' role='{role}' type='{kind}' />")
    enc = []
    if color:
        enc.append(f"<color column='{_ref(ds, color, df, 'avg' if _type(df[color])[1] == 'quantitative' else None)}' />")
    for d in (detail or []):
        enc.append(f"<lod column='{_ref(ds, d, df, None)}' />")
    if label:
        enc.append(f"<text column='{_ref(ds, label, df, None)}' />")
    deps = "\n".join(columns)
    xml = f"""<?xml version='1.0' encoding='utf-8' ?>
<workbook source-build='2024.2.0' source-platform='win' version='18.1' xmlns:user='http://www.tableausoftware.com/xml/user'>
  <preferences />
  <datasources>
    <datasource caption={quoteattr(csv_name)} inline='true' name='{ds}' version='18.1'>
      <connection class='federated'>
        <named-connections>
          <named-connection caption={quoteattr(csv_name)} name='textscan.{ds}'>
            <connection class='textscan' directory='.' filename={quoteattr(csv_name)} password='' server='' />
          </named-connection>
        </named-connections>
        <relation connection='textscan.{ds}' name={quoteattr(csv_name)} table='[{csv_name.replace('.', '#')}]' type='table'>
          <columns character-set='UTF-8' header='yes' locale='en_US' separator=','>
{chr(10).join(f"            <column datatype='{_type(df[c])[0]}' name={quoteattr(c)} ordinal='{i}' />" for i, c in enumerate(df.columns))}
          </columns>
        </relation>
      </connection>
{deps}
    </datasource>
  </datasources>
  <worksheets>
    <worksheet name={quoteattr(sheet)}>
      <layout-options><title><formatted-text><run>{title or sheet}</run></formatted-text></title></layout-options>
      <table>
        <view>
          <datasources><datasource caption={quoteattr(csv_name)} name='{ds}' /></datasources>
          <datasource-dependencies datasource='{ds}'>
{deps}
          </datasource-dependencies>
          <aggregation value='true' />
        </view>
        <style />
        <panes>
          <pane selection-relaxation-option='selection-relaxation-allow'>
            <view><breakdown value='auto' /></view>
            <mark class='{mark}' />
            <encodings>
              {' '.join(enc)}
            </encodings>
          </pane>
        </panes>
        <rows>{_ref(ds, rows, df, rows_agg)}</rows>
        <cols>{_ref(ds, cols, df, cols_agg)}</cols>
      </table>
    </worksheet>
  </worksheets>
  <windows>
    <window class='worksheet' maximized='true' name={quoteattr(sheet)}><cards /></window>
  </windows>
</workbook>
"""
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(xml)
    print("wrote", path)
