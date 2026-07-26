# SQL Reporting Summary

## Overview

This folder contains SQL examples that replicate key Python analyses for industrial equipment maintenance reporting.

Script: `maintenance_analysis.sql`

These queries demonstrate how a Data Maintenance Officer or Data Analyst can validate records, generate operational reports, and support management decision-making inside a relational database.

---

## Reports Included

| Report | Business Purpose |
|--------|------------------|
| SQL 1 – All records | Inspect the full maintenance table |
| SQL 2 – Machines by type | Understand fleet composition |
| SQL 3 – Failure rate by type | Identify high-risk machine groups |
| SQL 4 – Tool wear by failure type | Link wear to failure categories |
| SQL 5 – Invalid RPM | Detect data quality issues |
| SQL 6 – Duplicate Product IDs | Detect duplicate identifiers |
| SQL 7 – Machine summary | Produce operational KPI table |
| SQL 8 – Failure type distribution | Prioritise failure modes |
| SQL 9 – High tool wear | Flag machines needing attention |
| SQL 10 – Executive KPI summary | Support management reporting |

---

## Suggested Table Schema

```sql
CREATE TABLE Maintenance (
    UDI INTEGER,
    Product_ID VARCHAR(20),
    Type CHAR(1),
    Air_Temperature_K DECIMAL(10, 2),
    Process_Temperature_K DECIMAL(10, 2),
    Rotational_Speed_RPM INTEGER,
    Torque_Nm DECIMAL(10, 2),
    Tool_Wear_Min INTEGER,
    Target INTEGER,
    Failure_Type VARCHAR(50)
);
```

---

## Business Value

SQL can be used to:

- Validate maintenance data before reporting
- Automate recurring operational reports
- Support dashboard extracts for Power BI
- Enforce data quality checks in production systems
