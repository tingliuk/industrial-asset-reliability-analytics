# Industrial Equipment Maintenance Data Quality & Business Analysis

## Project Overview

This project demonstrates an end-to-end data analysis workflow using an industrial equipment maintenance dataset.

The analysis focuses on improving data quality, understanding machine performance and generating actionable business recommendations that support maintenance planning and operational decision-making.

---

## Business Problem

Manufacturing organisations rely on accurate maintenance data to minimise equipment downtime and protect production capacity.

The objective of this project is to identify operational risks through data quality assessment, exploratory analysis and statistical testing, then translate findings into practical recommendations.

---

## Objectives

- Assess data quality
- Clean and validate maintenance data
- Explore operational trends
- Identify failure patterns
- Perform statistical hypothesis testing
- Produce business recommendations
- Demonstrate SQL reporting techniques

---

## Dataset

**AI4I 2020 Predictive Maintenance Dataset**

- 10,000 machine observations
- 10 variables including temperature, rotational speed, torque, tool wear, failure status and failure type

---

## Technologies

- Python
- Pandas
- NumPy
- Matplotlib
- Seaborn
- SciPy
- SQL
- Power BI

---

## Project Workflow

```text
Business Understanding
        ↓
Data Inspection
        ↓
Data Cleaning
        ↓
Validation
        ↓
EDA
        ↓
Statistical Analysis
        ↓
Business Insights
        ↓
Recommendations
        ↓
SQL Reporting
```

---

## Key Findings

- Machine Type L represents the largest proportion of machines.
- Machine Type L also shows the highest failure rate (~3.9%).
- Higher tool wear is associated with machine failures.
- Machine failures are relatively rare but operationally significant.
- Data validation confirmed high data integrity (no missing values or invalid sensor ranges detected).
- Statistical testing supports tool wear and machine type as meaningful risk indicators.

---

## Business Recommendations

1. Increase preventive maintenance for high-risk machine groups.
2. Monitor tool wear continuously and trigger alerts at defined thresholds.
3. Implement automatic validation rules before maintenance records are stored.
4. Develop an interactive maintenance dashboard for operational monitoring.
5. Prepare the cleaned dataset for future predictive maintenance modelling.

---

## Repository Structure

```text
industrial-asset-reliability-analytics/
│
├── README.md
├── requirements.txt
├── data/
│   └── predictive_maintenance.csv
├── notebooks/
│   └── Equipment_Maintenance_Analysis.ipynb
├── sql/
│   ├── maintenance_analysis.sql
│   └── SQL_Report.md
├── images/
│   └── dashboard.png
├── dashboard/
│   └── (Power BI file placeholder)
└── report/
    └── executive_summary.md
```

---

## How to Run

```bash
pip install -r requirements.txt
jupyter notebook notebooks/Equipment_Maintenance_Analysis.ipynb
```

---

## Python Analysis

The notebook covers:

- Data quality assessment
- Data cleaning and business rule validation
- Exploratory data analysis with business questions
- Independent t-test (tool wear vs failure)
- Chi-square test (machine type vs failure)
- Business recommendations
- SQL reporting examples

---

## SQL Analysis

SQL scripts demonstrate:

1. Fleet composition reporting
2. Failure rate by machine type
3. Tool wear analysis
4. Invalid value detection
5. Duplicate identifier checks
6. Executive KPI summary

See `sql/maintenance_analysis.sql` and `sql/SQL_Report.md`.

---

## Power BI Dashboard

The cleaned dataset can be imported into Power BI to create an interactive maintenance dashboard including:

- Total Machines
- Failure Rate
- Machine Type Distribution
- Failure Type Distribution
- Average Tool Wear / Torque / RPM
- Interactive filters

Dashboard preview:

![Dashboard](images/dashboard.png)

---

## Future Improvements

- Power BI Dashboard (interactive `.pbix`)
- Machine Learning predictive maintenance models
- Automated ETL for scheduled data validation
- Cloud deployment and ERP integration

---

## Author

**Ting Liu**  
Perth, Western Australia
