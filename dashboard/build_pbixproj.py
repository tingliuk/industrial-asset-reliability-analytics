#!/usr/bin/env python
"""Generate PbixProj source for Industrial Equipment Maintenance dashboard."""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

PROJECT = "Maintenance_Dashboard"
PAGE = {"name": "Maintenance Overview", "width": 1280, "height": 720}

TABLES = {
    "Maintenance": {
        "columns": [
            ("UDI", "int64", {}),
            ("Product_ID", "string", {}),
            ("Type", "string", {}),
            ("Air_temperature_K", "double", {"summarizeBy": "average"}),
            ("Process_temperature_K", "double", {"summarizeBy": "average"}),
            ("Rotational_speed_rpm", "int64", {"summarizeBy": "average"}),
            ("Torque_Nm", "double", {"summarizeBy": "average"}),
            ("Tool_wear_min", "int64", {"summarizeBy": "average"}),
            ("Target", "int64", {"summarizeBy": "sum"}),
            ("Failure_Type", "string", {}),
            ("Failure_Status", "string", {}),
        ],
        "measures": [
            ("Total Machines", "COUNTROWS ( Maintenance )", "#,0"),
            ("Total Failures", "SUM ( Maintenance[Target] )", "#,0"),
            (
                "Failure Rate",
                "DIVIDE ( SUM ( Maintenance[Target] ), COUNTROWS ( Maintenance ) )",
                "0.00%",
            ),
            ("Avg Tool Wear", "AVERAGE ( Maintenance[Tool_wear_min] )", "#,0.0"),
            ("Avg Torque", "AVERAGE ( Maintenance[Torque_Nm] )", "#,0.00"),
            ("Avg RPM", "AVERAGE ( Maintenance[Rotational_speed_rpm] )", "#,0"),
        ],
    }
}

RELATIONSHIPS: list = []

M_TYPES = {
    "int64": "Int64.Type",
    "string": "Text.Type",
    "double": "Double.Type",
    "dateTime": "Date.Type",
    "boolean": "Logical.Type",
    "decimal": "Currency.Type",
}


def jwrite(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2) + "\n", encoding="utf-8")


def m_escape(value) -> str:
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        if pd_isna(value):
            return "null"
        if isinstance(value, float):
            return repr(float(value))
        return str(int(value))
    text = str(value).replace('"', '""')
    return f'"{text}"'


def pd_isna(value) -> bool:
    try:
        import math

        return isinstance(value, float) and math.isnan(value)
    except Exception:
        return False


def build_m_from_csv(csv_path: Path) -> str:
    """Build a credential-free M query with embedded rows from CSV."""
    import csv

    with csv_path.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        rows = list(reader)

    col_specs = TABLES["Maintenance"]["columns"]
    fields = ", ".join(f"{c} = {M_TYPES[d]}" for c, d, _ in col_specs)

    def row_literal(row: dict) -> str:
        values = []
        for cname, dtype, _ in col_specs:
            raw = row.get(cname, "")
            if dtype in {"int64"}:
                values.append(str(int(float(raw))) if raw != "" else "null")
            elif dtype in {"double", "decimal"}:
                values.append(repr(float(raw)) if raw != "" else "null")
            else:
                values.append(m_escape(raw))
        return "{" + ", ".join(values) + "}"

    # Embed all rows so the template is portable (no local file permission needed).
    body = ",\n        ".join(row_literal(r) for r in rows)
    return (
        "let\n"
        "    Source = #table(\n"
        f"        type table [{fields}],\n"
        "        {\n"
        f"        {body}\n"
        "        }\n"
        "    )\n"
        "in\n"
        "    Source\n"
    )


def write_model(out: Path, csv_path: Path) -> None:
    jwrite(
        out / "Model" / "database.json",
        {
            "name": PROJECT,
            "compatibilityLevel": 1550,
            "model": {
                "culture": "en-US",
                "dataAccessOptions": {
                    "legacyRedirects": True,
                    "returnErrorValuesAsNull": True,
                },
                "defaultPowerBIDataSourceVersion": "powerBI_V3",
                "sourceQueryCulture": "en-US",
                "relationships": [
                    {
                        "name": n,
                        "fromTable": ft,
                        "fromColumn": fc,
                        "toTable": tt,
                        "toColumn": tc,
                        **({} if active else {"isActive": False}),
                    }
                    for n, ft, fc, tt, tc, active in RELATIONSHIPS
                ],
                "annotations": [
                    {"name": "__PBI_TimeIntelligenceEnabled", "value": "0"},
                    {
                        "name": "PBIDesktopVersion",
                        "value": "2.99.621.0 (21.11)",
                    },
                    {
                        "name": "PBI_QueryOrder",
                        "value": json.dumps(list(TABLES), separators=(",", ":")),
                    },
                ],
            },
        },
    )

    for tname, spec in TABLES.items():
        tdir = out / "Model" / "tables" / tname
        tjson = {"name": tname}
        if spec.get("dataCategory"):
            tjson["dataCategory"] = spec["dataCategory"]
        jwrite(tdir / "table.json", tjson)

        for cname, dtype, extras in spec["columns"]:
            col = {
                "name": cname,
                "dataType": dtype,
                "sourceColumn": cname,
                "summarizeBy": extras.get("summarizeBy", "none"),
                "annotations": [{"name": "SummarizationSetBy", "value": "User"}],
            }
            if extras.get("isKey"):
                col["isKey"] = True
            if extras.get("formatString"):
                col["formatString"] = extras["formatString"]
            if extras.get("sortByColumn"):
                col["sortByColumn"] = extras["sortByColumn"]
            jwrite(tdir / "columns" / f"{cname}.json", col)

        for mname, dax, fmt in spec["measures"]:
            mdir = tdir / "measures"
            mdir.mkdir(parents=True, exist_ok=True)
            (mdir / f"{mname}.dax").write_text(dax + "\n", encoding="utf-8")
            (mdir / f"{mname}.xml").write_text(
                f'<Measure Name="{mname}">\n  <FormatString>{fmt}</FormatString>\n</Measure>',
                encoding="utf-8",
            )

        qdir = out / "Model" / "queries"
        qdir.mkdir(parents=True, exist_ok=True)
        (qdir / f"{tname}.m").write_text(build_m_from_csv(csv_path), encoding="utf-8")


def entity_ref(alias):
    return {"SourceRef": {"Source": alias}}


def measure_sel(alias, table, prop):
    return {
        "Measure": {"Expression": entity_ref(alias), "Property": prop},
        "Name": f"{table}.{prop}",
        "NativeReferenceName": prop,
    }


def column_sel(alias, table, prop):
    return {
        "Column": {"Expression": entity_ref(alias), "Property": prop},
        "Name": f"{table}.{prop}",
        "NativeReferenceName": prop,
    }


def vc_config(name, vtype, pos, froms, selects, projections, order_by=None):
    pq = {
        "Version": 2,
        "From": [{"Name": a, "Entity": e, "Type": 0} for a, e in froms],
        "Select": selects,
    }
    if order_by:
        pq["OrderBy"] = order_by
    return {
        "name": name,
        "layouts": [{"id": 0, "position": pos}],
        "singleVisual": {
            "visualType": vtype,
            "projections": projections,
            "prototypeQuery": pq,
            "drillFilterOtherVisuals": True,
        },
    }


def write_report(out: Path, theme_src: Path, visuals) -> None:
    theme_name = theme_src.stem
    jwrite(
        out / "Report" / "report.json",
        {
            "id": 0,
            "layoutOptimization": 0,
            "resourcePackages": [
                {
                    "resourcePackage": {
                        "disabled": False,
                        "name": "SharedResources",
                        "type": 2,
                        "items": [
                            {
                                "name": theme_name,
                                "path": f"BaseThemes/{theme_src.name}",
                                "type": 202,
                            }
                        ],
                    }
                }
            ],
        },
    )
    jwrite(
        out / "Report" / "config.json",
        {
            "version": "5.9",
            "themeCollection": {
                "baseTheme": {"name": theme_name, "version": "5.10", "type": 2}
            },
            "activeSectionIndex": 0,
            "defaultDrillFilterOtherVisuals": True,
            "settings": {"useNewFilterPaneExperience": True},
        },
    )
    dst = out / "StaticResources" / "SharedResources" / "BaseThemes" / theme_src.name
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(theme_src, dst)

    sec = out / "Report" / "sections" / f"000_{PAGE['name']}"
    jwrite(
        sec / "section.json",
        {
            "displayName": PAGE["name"],
            "displayOption": 1,
            "height": PAGE["height"],
            "name": "ReportSection",
            "ordinal": 0,
            "width": PAGE["width"],
        },
    )
    jwrite(sec / "config.json", {})
    jwrite(sec / "filters.json", [])

    for folder, cfg in visuals:
        vdir = sec / "visualContainers" / folder
        pos = cfg["layouts"][0]["position"]
        jwrite(
            vdir / "visualContainer.json",
            {k: pos[k] for k in ("height", "width", "x", "y", "z")},
        )
        jwrite(vdir / "config.json", cfg)
        jwrite(vdir / "filters.json", [])


def write_root(out: Path) -> None:
    jwrite(
        out / ".pbixproj.json",
        {"version": "1.0", "settings": {"model": {"serializationMode": "Default"}}},
    )
    (out / "Version.txt").write_text("1.25", encoding="utf-8")
    jwrite(
        out / "ReportMetadata.json",
        {
            "Version": 5,
            "AutoCreatedRelationships": [],
            "FileDescription": "Industrial equipment maintenance dashboard",
            "CreatedFrom": "Cloud",
            "CreatedFromRelease": "2021.11",
        },
    )
    jwrite(
        out / "ReportSettings.json",
        {
            "Version": 1,
            "ReportSettings": {},
            "QueriesSettings": {
                "TypeDetectionEnabled": True,
                "RelationshipImportEnabled": True,
                "RunBackgroundAnalysis": True,
                "Version": "2.81.5831.821",
            },
        },
    )
    jwrite(
        out / "DiagramLayout.json",
        {
            "version": "1.1.0",
            "diagrams": [
                {
                    "ordinal": 0,
                    "scrollPosition": {"x": 0, "y": 0},
                    "nodes": [
                        {
                            "location": {"x": 40 + 280 * i, "y": 40},
                            "nodeIndex": t,
                            "size": {"height": 300, "width": 260},
                            "zIndex": i + 1,
                        }
                        for i, t in enumerate(TABLES)
                    ],
                    "name": "All tables",
                    "zoomValue": 100,
                    "pinKeyFieldsToTop": False,
                    "showExtraHeaderInfo": False,
                    "hideKeyFieldsWhenCollapsed": False,
                }
            ],
            "selectedDiagram": "All tables",
            "defaultDiagram": "All tables",
        },
    )


def build_visuals():
    m = "Maintenance"
    total_machines = measure_sel("m", m, "Total Machines")
    total_failures = measure_sel("m", m, "Total Failures")
    failure_rate = measure_sel("m", m, "Failure Rate")
    avg_wear = measure_sel("m", m, "Avg Tool Wear")
    type_col = column_sel("m", m, "Type")
    failure_type_col = column_sel("m", m, "Failure_Type")
    failure_status_col = column_sel("m", m, "Failure_Status")

    return [
        (
            "00000_card_total_machines",
            vc_config(
                "vc_total_machines",
                "card",
                {"x": 20, "y": 20, "z": 0, "width": 200, "height": 100},
                [("m", m)],
                [total_machines],
                {"Values": [{"queryRef": f"{m}.Total Machines"}]},
            ),
        ),
        (
            "00001_card_total_failures",
            vc_config(
                "vc_total_failures",
                "card",
                {"x": 240, "y": 20, "z": 1, "width": 200, "height": 100},
                [("m", m)],
                [total_failures],
                {"Values": [{"queryRef": f"{m}.Total Failures"}]},
            ),
        ),
        (
            "00002_card_failure_rate",
            vc_config(
                "vc_failure_rate",
                "card",
                {"x": 460, "y": 20, "z": 2, "width": 200, "height": 100},
                [("m", m)],
                [failure_rate],
                {"Values": [{"queryRef": f"{m}.Failure Rate"}]},
            ),
        ),
        (
            "00003_card_avg_tool_wear",
            vc_config(
                "vc_avg_tool_wear",
                "card",
                {"x": 680, "y": 20, "z": 3, "width": 200, "height": 100},
                [("m", m)],
                [avg_wear],
                {"Values": [{"queryRef": f"{m}.Avg Tool Wear"}]},
            ),
        ),
        (
            "00004_slicer_type",
            vc_config(
                "vc_slicer_type",
                "slicer",
                {"x": 920, "y": 20, "z": 4, "width": 160, "height": 180},
                [("m", m)],
                [type_col],
                {"Values": [{"queryRef": f"{m}.Type"}]},
            ),
        ),
        (
            "00005_slicer_failure_status",
            vc_config(
                "vc_slicer_status",
                "slicer",
                {"x": 1100, "y": 20, "z": 5, "width": 160, "height": 180},
                [("m", m)],
                [failure_status_col],
                {"Values": [{"queryRef": f"{m}.Failure_Status"}]},
            ),
        ),
        (
            "00006_bar_failure_rate_by_type",
            vc_config(
                "vc_fail_rate_type",
                "clusteredColumnChart",
                {"x": 20, "y": 140, "z": 6, "width": 420, "height": 260},
                [("m", m)],
                [type_col, failure_rate],
                {
                    "Category": [{"queryRef": f"{m}.Type"}],
                    "Y": [{"queryRef": f"{m}.Failure Rate"}],
                },
            ),
        ),
        (
            "00007_bar_failure_type",
            vc_config(
                "vc_failure_type",
                "clusteredBarChart",
                {"x": 460, "y": 140, "z": 7, "width": 440, "height": 260},
                [("m", m)],
                [failure_type_col, total_machines],
                {
                    "Category": [{"queryRef": f"{m}.Failure_Type"}],
                    "Y": [{"queryRef": f"{m}.Total Machines"}],
                },
                order_by=[
                    {
                        "Direction": 2,
                        "Expression": {
                            "Measure": {
                                "Expression": entity_ref("m"),
                                "Property": "Total Machines",
                            }
                        },
                    }
                ],
            ),
        ),
        (
            "00008_slicer_failure_type",
            vc_config(
                "vc_slicer_failure_type",
                "slicer",
                {"x": 920, "y": 220, "z": 8, "width": 340, "height": 180},
                [("m", m)],
                [failure_type_col],
                {"Values": [{"queryRef": f"{m}.Failure_Type"}]},
            ),
        ),
        (
            "00009_col_tool_wear",
            vc_config(
                "vc_tool_wear",
                "clusteredColumnChart",
                {"x": 20, "y": 420, "z": 9, "width": 400, "height": 280},
                [("m", m)],
                [failure_status_col, avg_wear],
                {
                    "Category": [{"queryRef": f"{m}.Failure_Status"}],
                    "Y": [{"queryRef": f"{m}.Avg Tool Wear"}],
                },
            ),
        ),
        (
            "00010_col_torque",
            vc_config(
                "vc_torque",
                "clusteredColumnChart",
                {"x": 440, "y": 420, "z": 10, "width": 400, "height": 280},
                [("m", m)],
                [
                    failure_status_col,
                    measure_sel("m", m, "Avg Torque"),
                ],
                {
                    "Category": [{"queryRef": f"{m}.Failure_Status"}],
                    "Y": [{"queryRef": f"{m}.Avg Torque"}],
                },
            ),
        ),
        (
            "00011_col_rpm",
            vc_config(
                "vc_rpm",
                "clusteredColumnChart",
                {"x": 860, "y": 420, "z": 11, "width": 400, "height": 280},
                [("m", m)],
                [
                    failure_status_col,
                    measure_sel("m", m, "Avg RPM"),
                ],
                {
                    "Category": [{"queryRef": f"{m}.Failure_Status"}],
                    "Y": [{"queryRef": f"{m}.Avg RPM"}],
                },
            ),
        ),
    ]


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    out = root / "dashboard" / "pbixproj"
    csv_path = root / "dashboard" / "data" / "maintenance_clean.csv"
    theme = (
        root
        / ".tools"
        / "pbi-report-generator"
        / "CY19SU12.json"
    )
    if not csv_path.exists():
        raise SystemExit(f"Missing cleaned CSV: {csv_path}")
    if not theme.exists():
        raise SystemExit(f"Missing theme: {theme}")

    if out.exists():
        for p in sorted(out.rglob("*"), reverse=True):
            if p.is_file():
                p.unlink()

    write_root(out)
    write_model(out, csv_path)
    write_report(out, theme, build_visuals())
    n = sum(1 for p in out.rglob("*") if p.is_file())
    print(f"PbixProj written: {out} ({n} files)")


if __name__ == "__main__":
    main()
