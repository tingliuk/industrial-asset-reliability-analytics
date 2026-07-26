# PbixProj → PBIT via `pbi-tools compile` (Desktop-free)

Calibrated 2026-06-11/12 against pbi-tools **Core 1.2.0** (self-contained win-x64) and **verified opening in Power BI Desktop 2.155 (26.06)**.

## ⚠ REQUIRED package parts (learned the hard way)

`pbi-tools compile` only writes parts for source files PRESENT — it will happily build a PBIT that Desktop rejects with **"This file is corrupted or was created by an unrecognized version of Power BI Desktop"** (+ `MashupValidationError` in the frown log). Verified root cause (2026-06-12): the source MUST include, besides Model/ and Report/:

| Source file | Becomes part | If missing |
|---|---|---|
| `DiagramLayout.json` | `/DiagramLayout` | Desktop REFUSES to open the PBIT |
| `ReportSettings.json` with **populated** `QueriesSettings` (`{"TypeDetectionEnabled":true,"RelationshipImportEnabled":true,"RunBackgroundAnalysis":true,"Version":"2.81.5831.821"}`) | `/Settings` | MashupValidationError |
| `ReportMetadata.json` | `/Metadata` | required |
| `Version.txt` (`1.25`) | `/Version` | required |

Minimal valid `DiagramLayout.json` (one node per table):

```json
{"version":"1.1.0","diagrams":[{"ordinal":0,"scrollPosition":{"x":0,"y":0},
  "nodes":[{"location":{"x":40,"y":40},"nodeIndex":"<table>","size":{"height":200,"width":230},"zIndex":1}],
  "name":"All tables","zoomValue":100,"pinKeyFieldsToTop":false,
  "showExtraHeaderInfo":false,"hideKeyFieldsWhenCollapsed":false}],
 "selectedDiagram":"All tables","defaultDiagram":"All tables"}
```

Also mimic in `Model/database.json` annotations: `PBIDesktopVersion` (e.g. `"2.99.621.0 (21.11)"`) alongside `__PBI_TimeIntelligenceEnabled` and `PBI_QueryOrder` (compact JSON, no spaces). Keep `FileDescription` ASCII-only.

## The one thing people get wrong

`pbi-tools compile` reads **PbixProj** — pbi-tools' OWN source layout (created by its `extract` command). It does **NOT** read Power BI Desktop's PBIP/PBIR folders. Author the PbixProj directly.

PBIT is metadata-only (model + report, no data) — exactly what importers like Databricks AI/BI `/importBI` want. PBIT also supports models; PBIX output supports thin reports only.

## Toolchain

```powershell
# Self-contained build: no Desktop, no .NET SDK. ~10 MB zip from GitHub releases.
pbi-tools.core.exe info        # sanity check (prints version/edition json)
pbi-tools.core.exe compile <folder> <outPath> PBIT <overwrite:true|false>   # POSITIONAL args
```

## PbixProj anatomy (serializationMode "Default" = split)

```
<project>/
  .pbixproj.json                 {"version":"1.0","settings":{"model":{"serializationMode":"Default"}}}
  Version.txt                    1.25
  ReportMetadata.json            {"Version":5,"AutoCreatedRelationships":[],"FileDescription":"","CreatedFrom":"Cloud","CreatedFromRelease":"2021.11"}
  ReportSettings.json            {"Version":1,"ReportSettings":{},"QueriesSettings":{ POPULATED — see required parts above }}
  DiagramLayout.json             REQUIRED — see required parts above
  Model/
    database.json                model-level ONLY: name, compatibilityLevel 1550, culture,
                                 defaultPowerBIDataSourceVersion "powerBI_V3",
                                 relationships[], annotations[] (incl. PBI_QueryOrder)
    queries/<table>.m            ← table partitions, MATCHED BY FILENAME (import mode, kind m)
    tables/<table>/
      table.json                 {"name":"<table>"}  (+ "dataCategory":"Time" for the date table)
      columns/<col>.json         one file per column (shape below)
      measures/<Name>.dax        the DAX expression (text)
      measures/<Name>.xml        <Measure Name="..."><FormatString>#,0.0</FormatString></Measure>
  Report/
    report.json                  {"id":0,"layoutOptimization":0,"resourcePackages":[...themes...]}
    config.json                  {"version":"5.9","themeCollection":{"baseTheme":{...}},"activeSectionIndex":0,...}
    sections/000_<Page>/
      section.json               {"displayName","displayOption":1,"height":720,"name":"ReportSection","ordinal":0,"width":1280}
      config.json                {}
      filters.json               []
      visualContainers/<zindex>_<type> (<id5>)/
        visualContainer.json     {"height","width","x","y","z"}
        config.json              full visual config (see visual-layout.md)
        filters.json             []
  StaticResources/SharedResources/BaseThemes/CY19SU12.json   (base theme bytes; grab from any extracted PBIX or the pbi-tools repo sample)
```

A complete reference sample lives in the pbi-tools repo: `data/Samples/Adventure Works DW 2020` (sparse-clone it: `git clone --depth 1 --filter=blob:none --sparse https://github.com/pbi-tools/pbi-tools` then `git sparse-checkout set "data/Samples/Adventure Works DW 2020"`).

## Column file shape

```json
{
  "name": "hours_worked",
  "dataType": "double",            // int64 | string | double | dateTime | boolean | decimal
  "sourceColumn": "hours_worked",
  "summarizeBy": "sum",            // "none" for keys/dims; "sum" for additive fact columns
  "annotations": [{ "name": "SummarizationSetBy", "value": "User" }]
}
```

Extras: `"isKey": true` + `"formatString": "Short Date"` on the date column of the date table; `"sortByColumn": "month"` on e.g. `month_name`.

## Partitions: typed empty `#table` (the credential-free trick)

The importer/template reader only needs schema. An empty typed table is valid M, refresh-safe, and asks for no credentials:

```
let
    Source = #table(
        type table [customer_sk = Int64.Type, customer_name = Text.Type, signup_date = Date.Type],
        {}
    )
in
    Source
```

M type map: `int64→Int64.Type, string→Text.Type, double→Double.Type, dateTime→Date.Type, boolean→Logical.Type, decimal→Currency.Type`.

## database.json essentials

```json
{
  "name": "<project>",
  "compatibilityLevel": 1550,
  "model": {
    "culture": "en-US",
    "dataAccessOptions": { "legacyRedirects": true, "returnErrorValuesAsNull": true },
    "defaultPowerBIDataSourceVersion": "powerBI_V3",
    "sourceQueryCulture": "en-US",
    "relationships": [
      { "name": "rel-fact-dim", "fromTable": "fact_x", "fromColumn": "dim_sk",
        "toTable": "dim_x", "toColumn": "dim_sk" }
      // inactive: add "isActive": false
    ],
    "annotations": [
      { "name": "__PBI_TimeIntelligenceEnabled", "value": "0" },
      { "name": "PBI_QueryOrder", "value": "[\"dim_x\",\"fact_x\"]" }
    ]
  }
}
```

## Validation (the PBIT is a zip)

```powershell
Copy-Item out.pbit "$env:TEMP\x.zip"; Expand-Archive "$env:TEMP\x.zip" "$env:TEMP\x"
# Parts: DataModelSchema, Report\Layout, Metadata, Settings, Version, [Content_Types].xml
# DataModelSchema and Report\Layout are UTF-16 LE:
$j = [System.IO.File]::ReadAllText("$env:TEMP\x\DataModelSchema", [System.Text.Encoding]::Unicode) | ConvertFrom-Json
$j.model.tables | % name                       # tables present?
$j.model.relationships.Count                   # relationships?
$j.model.tables | % { $_.measures } | % name   # measures?
$j.model.tables | % { $_.partitions[0].mode }  # all "import"?
```

## Gotchas paid for

| Gotcha | Detail |
|---|---|
| **Missing /DiagramLayout or empty QueriesSettings** | Compiles fine but Desktop refuses the PBIT ("corrupted or unrecognized version" + MashupValidationError). See required parts at the top. |
| Positional CLI args | `compile <folder> <outPath> PBIT true` — NOT `-folder`/`-format` flags |
| Measures need BOTH files | `<Name>.dax` (expression) + `<Name>.xml` (FormatString metadata) |
| Partition by filename | `Model/queries/foo.m` becomes table `foo`'s partition; no explicit wiring |
| Base theme required | Copy a `BaseThemes/CY19SU12.json` into StaticResources + reference it in `report.json` resourcePackages AND `config.json` themeCollection |
| **OneDrive/SharePoint-synced output folder** | Sync engine locks DIRECTORIES → `rmtree` fails mid-run and a then-run compile produces a PBIT with NO model. Regenerate by deleting FILES only; ALWAYS re-validate the zip after compile. |
| DataModelSchema / Report\Layout encoding | UTF-16 LE **without BOM** — decode with `utf-16-le`, not BOM-sniffing |
| Windows console + ✓ | Python scripts printing Unicode: set `PYTHONIOENCODING=utf-8` (cp1252 chokes) |
| If naming UC/warehouse tables | Mirror physical table/column names 1:1 — importers (Databricks `/importBI`) map by name |
| Debugging a rejected PBIT | Compile the AW sample from the pbi-tools repo as a KNOWN-GOOD CONTROL and diff part lists + part contents against yours |

## When the destination is an importer (e.g. Databricks AI/BI)

Authoring rule only: mirror the physical table/column names 1:1 so importers map by name. The import workflow itself lives in the companion skill **pbi-aibi-migrator** — this skill ends at the compiled `.pbit`.
