# Power BI Dashboard

## Purpose

Create a single-page interactive dashboard for maintenance managers using the cleaned predictive maintenance dataset.

## Recommended Visuals

1. **KPI cards**
   - Total Machines
   - Total Failures
   - Overall Failure Rate
   - Average Tool Wear

2. **Charts**
   - Failure Rate by Machine Type (bar)
   - Failure Type Distribution (bar / donut)
   - Average Tool Wear by Failure Status
   - Average Torque / RPM by Failure Status
   - Machine Type Distribution

3. **Slicers**
   - Machine Type (`L`, `M`, `H`)
   - Failure Type
   - Failure Status (`Target`)

## Data Source

Import `data/predictive_maintenance.csv` (or a cleaned export from the notebook).

## Output

Save the completed Power BI file here as:

`Maintenance_Dashboard.pbix`

Then export a screenshot to:

`../images/dashboard.png`
