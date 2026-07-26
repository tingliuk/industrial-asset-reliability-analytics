# Visual config JSON (classic Layout format)

Used by BOTH routes: PBIT (`Report/sections/<page>/visualContainers/<vc>/config.json`, plain JSON) and PBIP-legacy (`report.json` → `sections[].visualContainers[].config`, **stringified**). Calibrated 2026-06-11 (compiled + zip-validated).

## Container skeleton

```json
{
  "name": "a1b2c3d4e5f600000001",
  "layouts": [{ "id": 0, "position": { "x": 40, "y": 40, "z": 0, "width": 280, "height": 110 } }],
  "singleVisual": {
    "visualType": "card",
    "projections": { },
    "prototypeQuery": { "Version": 2, "From": [], "Select": [] },
    "drillFilterOtherVisuals": true
  }
}
```

`name` = 20 hex chars, unique per visual. Position duplicated in `visualContainer.json` (PBIT route) / container envelope (PBIP route).

## Building blocks

**From** — one entry per table used: `{ "Name": "e", "Entity": "dim_employee", "Type": 0 }` (alias `e` is yours).

**Select** entries:

```json
// measure
{ "Measure": { "Expression": { "SourceRef": { "Source": "f" } }, "Property": "Total Hours" },
  "Name": "fact_activity.Total Hours", "NativeReferenceName": "Total Hours" }
// column
{ "Column": { "Expression": { "SourceRef": { "Source": "e" } }, "Property": "department" },
  "Name": "dim_employee.department", "NativeReferenceName": "department" }
```

`Name` = `"table.field"` — and the `projections` `queryRef` values must match these exactly.

**OrderBy** (optional): `[{ "Direction": 2, "Expression": { "Measure": { "Expression": { "SourceRef": { "Source": "f" } }, "Property": "Total Hours" } } }]` — `1` asc, `2` desc.

## Projection roles per visual type

| visualType | Roles |
|---|---|
| `card` | `Values` (1 measure) |
| `multiRowCard` | `Values` |
| `clusteredBarChart` / `clusteredColumnChart` | `Category` + `Y` (+ `Series` for grouping) |
| `lineChart` / `areaChart` | `Category` + `Y` (+ `Series`) |
| `pieChart` / `donutChart` | `Category` + `Y` |
| `tableEx` | `Values` (ordered list of columns/measures) |
| `pivotTable` | `Rows` + `Columns` + `Values` |
| `slicer` | `Values` (1 column) |
| `scatterChart` | `Category` + `X` + `Y` |
| `textbox` | none — content goes in `objects.general[0].properties.paragraphs[].textRuns[]` |

## Worked example — bar chart, hours by department, sorted desc

```json
{
  "name": "c0ffee0000000000ba01",
  "layouts": [{ "id": 0, "position": { "x": 40, "y": 180, "z": 3, "width": 600, "height": 250 } }],
  "singleVisual": {
    "visualType": "clusteredBarChart",
    "projections": {
      "Category": [{ "queryRef": "dim_employee.department" }],
      "Y": [{ "queryRef": "fact_activity.Total Hours" }]
    },
    "prototypeQuery": {
      "Version": 2,
      "From": [
        { "Name": "e", "Entity": "dim_employee", "Type": 0 },
        { "Name": "f", "Entity": "fact_activity", "Type": 0 }
      ],
      "Select": [
        { "Column": { "Expression": { "SourceRef": { "Source": "e" } }, "Property": "department" },
          "Name": "dim_employee.department", "NativeReferenceName": "department" },
        { "Measure": { "Expression": { "SourceRef": { "Source": "f" } }, "Property": "Total Hours" },
          "Name": "fact_activity.Total Hours", "NativeReferenceName": "Total Hours" }
      ],
      "OrderBy": [{ "Direction": 2, "Expression": {
        "Measure": { "Expression": { "SourceRef": { "Source": "f" } }, "Property": "Total Hours" } } }]
    },
    "drillFilterOtherVisuals": true
  }
}
```

## Default layout grid (1280×720, when the operator says "you lay it out")

| Slot | x, y, w, h |
|---|---|
| KPI cards (3-4 across the top) | `40,40,280,110` · `360,40,280,110` · `680,40,280,110` · `1000,40,240,110` |
| Two charts side by side | `40,180,600,250` · `660,180,580,250` |
| Full-width table at the bottom | `40,460,1200,220` |

## Gotchas

- `queryRef` ≠ `Select[].Name` → visual renders blank. Keep them identical.
- The compiler/Desktop does NOT validate visual configs deeply — a typo'd `visualType` only fails at render time. Stick to the table above.
- Sorting a `tableEx` uses the same `OrderBy` on the prototypeQuery.
- Keep z-order = creation order; folder prefix (PBIT route) `00000_`, `00001_`… mirrors it.
