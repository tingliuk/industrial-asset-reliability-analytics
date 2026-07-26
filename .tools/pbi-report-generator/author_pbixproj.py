#!/usr/bin/env python
"""PbixProj generator — emits the full pbi-tools source layout from the SPEC
dicts below, ready for `pbi-tools.core.exe compile <out> <file>.pbit PBIT true`.

PROVEN: this exact generator pattern compiled first-try on 2026-06-11
(pbi-tools Core 1.2.0). Adapt the SPEC section per project; the writers
below it should not need changes.

Usage:
  python author_pbixproj.py <output-folder> [--theme <base-theme.json>]

The base theme (CY19SU12.json or similar) is REQUIRED by the report; grab it
from the pbi-tools repo sample (data/Samples/Adventure Works DW 2020/
StaticResources/SharedResources/BaseThemes/) or any extracted PBIX.
"""
import json
import shutil
import sys
from pathlib import Path

# ════════════════════════════════════════════════════════ SPEC — EDIT HERE
PROJECT = "my-report"
PAGE = {"name": "Page 1", "width": 1280, "height": 720}

# table -> {dataCategory?, columns: [(name, dataType, extras)], measures: [(name, dax, formatString)]}
# dataType: int64 | string | double | dateTime | boolean | decimal
# extras: {summarizeBy, isKey, formatString, sortByColumn}
TABLES = {
    "dim_customer": {
        "columns": [
            ("customer_sk", "int64", {}),
            ("customer_name", "string", {}),
            ("segment", "string", {}),
        ],
        "measures": [
            ("Customers", "COUNTROWS ( dim_customer )", "0"),
        ],
    },
    "dim_date": {
        "dataCategory": "Time",
        "columns": [
            ("date_sk", "int64", {}),
            ("date", "dateTime", {"isKey": True, "formatString": "Short Date"}),
            ("year_month", "string", {}),
        ],
        "measures": [],
    },
    "fact_sales": {
        "columns": [
            ("date_sk", "int64", {}),
            ("customer_sk", "int64", {}),
            ("amount", "double", {"summarizeBy": "sum"}),
        ],
        "measures": [
            ("Total Amount", "SUM ( fact_sales[amount] )", "#,0.00"),
        ],
    },
}

RELATIONSHIPS = [  # (name, fromTable, fromColumn, toTable, toColumn, isActive)
    ("rel-sales-customer", "fact_sales", "customer_sk", "dim_customer", "customer_sk", True),
    ("rel-sales-date", "fact_sales", "date_sk", "dim_date", "date_sk", True),
]

# Visuals: built in main() below — edit the `visuals` list there.
# ═══════════════════════════════════════════════════════════ END OF SPEC

M_TYPES = {"int64": "Int64.Type", "string": "Text.Type", "double": "Double.Type",
           "dateTime": "Date.Type", "boolean": "Logical.Type", "decimal": "Currency.Type"}


def jwrite(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2) + "\n", encoding="utf-8")


def write_model(out: Path) -> None:
    jwrite(out / "Model" / "database.json", {
        "name": PROJECT,
        "compatibilityLevel": 1550,
        "model": {
            "culture": "en-US",
            "dataAccessOptions": {"legacyRedirects": True, "returnErrorValuesAsNull": True},
            "defaultPowerBIDataSourceVersion": "powerBI_V3",
            "sourceQueryCulture": "en-US",
            "relationships": [
                {"name": n, "fromTable": ft, "fromColumn": fc,
                 "toTable": tt, "toColumn": tc,
                 **({} if active else {"isActive": False})}
                for n, ft, fc, tt, tc, active in RELATIONSHIPS
            ],
            "annotations": [
                {"name": "__PBI_TimeIntelligenceEnabled", "value": "0"},
                {"name": "PBIDesktopVersion", "value": "2.99.621.0 (21.11)"},
                {"name": "PBI_QueryOrder",
                 "value": json.dumps(list(TABLES), separators=(",", ":"))},
            ],
        },
    })
    for tname, spec in TABLES.items():
        tdir = out / "Model" / "tables" / tname
        tjson = {"name": tname}
        if spec.get("dataCategory"):
            tjson["dataCategory"] = spec["dataCategory"]
        jwrite(tdir / "table.json", tjson)

        for cname, dtype, extras in spec["columns"]:
            col = {"name": cname, "dataType": dtype, "sourceColumn": cname,
                   "summarizeBy": extras.get("summarizeBy", "none")}
            if extras.get("isKey"):
                col["isKey"] = True
            if extras.get("formatString"):
                col["formatString"] = extras["formatString"]
            if extras.get("sortByColumn"):
                col["sortByColumn"] = extras["sortByColumn"]
            col["annotations"] = [{"name": "SummarizationSetBy", "value": "User"}]
            jwrite(tdir / "columns" / f"{cname}.json", col)

        for mname, dax, fmt in spec["measures"]:
            mdir = tdir / "measures"
            mdir.mkdir(parents=True, exist_ok=True)
            (mdir / f"{mname}.dax").write_text(dax + "\n", encoding="utf-8")
            (mdir / f"{mname}.xml").write_text(
                f'<Measure Name="{mname}">\n  <FormatString>{fmt}</FormatString>\n</Measure>',
                encoding="utf-8")

        fields = ", ".join(f"{c} = {M_TYPES[d]}" for c, d, _ in spec["columns"])
        qdir = out / "Model" / "queries"
        qdir.mkdir(parents=True, exist_ok=True)
        (qdir / f"{tname}.m").write_text(
            "let\n    Source = #table(\n"
            f"        type table [{fields}],\n"
            "        {}\n    )\nin\n    Source\n", encoding="utf-8")


def entity_ref(alias): return {"SourceRef": {"Source": alias}}


def measure_sel(alias, table, prop):
    return {"Measure": {"Expression": entity_ref(alias), "Property": prop},
            "Name": f"{table}.{prop}", "NativeReferenceName": prop}


def column_sel(alias, table, prop):
    return {"Column": {"Expression": entity_ref(alias), "Property": prop},
            "Name": f"{table}.{prop}", "NativeReferenceName": prop}


def vc_config(name, vtype, pos, froms, selects, projections, order_by=None):
    pq = {"Version": 2,
          "From": [{"Name": a, "Entity": e, "Type": 0} for a, e in froms],
          "Select": selects}
    if order_by:
        pq["OrderBy"] = order_by
    return {"name": name,
            "layouts": [{"id": 0, "position": pos}],
            "singleVisual": {"visualType": vtype, "projections": projections,
                             "prototypeQuery": pq, "drillFilterOtherVisuals": True}}


def write_report(out: Path, theme_src: Path, visuals) -> None:
    theme_name = theme_src.stem
    jwrite(out / "Report" / "report.json", {
        "id": 0, "layoutOptimization": 0,
        "resourcePackages": [{"resourcePackage": {
            "disabled": False, "name": "SharedResources", "type": 2,
            "items": [{"name": theme_name, "path": f"BaseThemes/{theme_src.name}", "type": 202}],
        }}],
    })
    jwrite(out / "Report" / "config.json", {
        "version": "5.9",
        "themeCollection": {"baseTheme": {"name": theme_name, "version": "5.10", "type": 2}},
        "activeSectionIndex": 0,
        "defaultDrillFilterOtherVisuals": True,
        "settings": {"useNewFilterPaneExperience": True},
    })
    dst = out / "StaticResources" / "SharedResources" / "BaseThemes" / theme_src.name
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(theme_src, dst)

    sec = out / "Report" / "sections" / f"000_{PAGE['name']}"
    jwrite(sec / "section.json", {"displayName": PAGE["name"], "displayOption": 1,
                                  "height": PAGE["height"], "name": "ReportSection",
                                  "ordinal": 0, "width": PAGE["width"]})
    jwrite(sec / "config.json", {})
    jwrite(sec / "filters.json", [])

    for folder, cfg in visuals:
        vdir = sec / "visualContainers" / folder
        pos = cfg["layouts"][0]["position"]
        jwrite(vdir / "visualContainer.json",
               {k: pos[k] for k in ("height", "width", "x", "y", "z")})
        jwrite(vdir / "config.json", cfg)
        jwrite(vdir / "filters.json", [])


def write_root(out: Path) -> None:
    jwrite(out / ".pbixproj.json",
           {"version": "1.0", "settings": {"model": {"serializationMode": "Default"}}})
    (out / "Version.txt").write_text("1.25", encoding="utf-8")
    # ASCII-only FileDescription (keep the part byte-conservative)
    jwrite(out / "ReportMetadata.json", {
        "Version": 5, "AutoCreatedRelationships": [],
        "FileDescription": "",
        "CreatedFrom": "Cloud", "CreatedFromRelease": "2021.11"})
    # Populated QueriesSettings is REQUIRED — empty {} contributes to Desktop's
    # MashupValidationError ("corrupted or unrecognized version") on open.
    jwrite(out / "ReportSettings.json",
           {"Version": 1, "ReportSettings": {},
            "QueriesSettings": {"TypeDetectionEnabled": True,
                                "RelationshipImportEnabled": True,
                                "RunBackgroundAnalysis": True,
                                "Version": "2.81.5831.821"}})
    # /DiagramLayout package part is REQUIRED by Desktop's template import —
    # omitting it = "file is corrupted or unrecognized version" (verified 2026-06-12).
    jwrite(out / "DiagramLayout.json", {
        "version": "1.1.0",
        "diagrams": [{
            "ordinal": 0,
            "scrollPosition": {"x": 0, "y": 0},
            "nodes": [
                {"location": {"x": 40 + 280 * i, "y": 40},
                 "nodeIndex": t, "size": {"height": 200, "width": 230},
                 "zIndex": i + 1}
                for i, t in enumerate(TABLES)
            ],
            "name": "All tables", "zoomValue": 100,
            "pinKeyFieldsToTop": False, "showExtraHeaderInfo": False,
            "hideKeyFieldsWhenCollapsed": False,
        }],
        "selectedDiagram": "All tables",
        "defaultDiagram": "All tables",
    })


def main() -> None:
    args = sys.argv[1:]
    if not args:
        raise SystemExit("usage: author_pbixproj.py <output-folder> [--theme <base-theme.json>]")
    out = Path(args[0]).resolve()
    theme = Path(args[args.index("--theme") + 1]) if "--theme" in args else None
    if not theme or not theme.exists():
        raise SystemExit("--theme <base-theme.json> is required (CY19SU12.json from the "
                         "pbi-tools repo sample or any extracted PBIX)")

    # ─────────────────────────────────────── visuals spec — EDIT PER PROJECT
    ta = measure_sel("f", "fact_sales", "Total Amount")
    visuals = [
        ("00000_card (amt00)", vc_config(
            "vc00000000000amount1", "card",
            {"x": 40, "y": 40, "z": 0, "width": 280, "height": 110},
            [("f", "fact_sales")], [ta],
            {"Values": [{"queryRef": "fact_sales.Total Amount"}]})),
        ("00001_clusteredBarChart (seg00)", vc_config(
            "vc00000000000byseg01", "clusteredBarChart",
            {"x": 40, "y": 180, "z": 1, "width": 600, "height": 250},
            [("c", "dim_customer"), ("f", "fact_sales")],
            [column_sel("c", "dim_customer", "segment"), ta],
            {"Category": [{"queryRef": "dim_customer.segment"}],
             "Y": [{"queryRef": "fact_sales.Total Amount"}]},
            order_by=[{"Direction": 2, "Expression": {
                "Measure": {"Expression": entity_ref("f"), "Property": "Total Amount"}}}])),
    ]
    # ────────────────────────────────────────────────────────────────────────

    # Delete FILES only — sync engines (OneDrive/SharePoint) hold locks on
    # directories and make rmtree fail mid-run, leaving a half-deleted tree
    # that still compiles into a PBIT with NO model. Files-only is safe:
    # every file is rewritten below.
    if out.exists():
        for p in sorted(out.rglob("*"), reverse=True):
            if p.is_file():
                p.unlink()
    write_root(out)
    write_model(out)
    write_report(out, theme, visuals)
    n = sum(1 for p in out.rglob("*") if p.is_file())
    print(f"PbixProj written: {out}  ({n} files)")
    print(f"next: pbi-tools.core.exe compile \"{out}\" \"{out.with_suffix('.pbit')}\" PBIT true")


if __name__ == "__main__":
    main()
