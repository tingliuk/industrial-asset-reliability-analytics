# Industrial Equipment Maintenance — Executive Summary

**Author:** Ting Liu  
**Dataset:** AI4I 2020 Predictive Maintenance Dataset (10,000 records)

---

## Purpose

This short report summarises the business findings from the industrial equipment maintenance analysis. It is designed for managers who need decisions without opening the full notebook.

---

## Headline KPIs

| KPI | Insight |
|-----|---------|
| Total machines analysed | 10,000 |
| Overall failure rate | ~3.5% of observations |
| Dominant machine type | Type L (largest share of fleet) |
| Highest-risk machine type | Type L (highest failure rate) |
| Data quality | No missing values; no invalid sensor ranges detected |

---

## Key Findings

1. **Fleet composition:** Production relies mainly on Type L machines, with fewer Type M and Type H units.
2. **Failure rarity:** Failures are uncommon but still operationally important.
3. **Risk by type:** Failure rates differ by machine type; Type L warrants closer preventive attention.
4. **Tool wear signal:** Failed machines show higher average tool wear.
5. **Operating stress:** Torque and RPM profiles differ between failed and non-failed machines.
6. **Data integrity:** Validation checks support high confidence in reporting outputs.

---

## Recommendations

| Priority | Action | Expected Benefit |
|----------|--------|------------------|
| 1 | Increase preventive maintenance for higher-risk machine groups | Lower unexpected downtime |
| 2 | Monitor tool wear with threshold alerts | Earlier intervention |
| 3 | Enforce data validation before database insert | More reliable reporting |
| 4 | Deploy a maintenance dashboard (Power BI) | Faster operational visibility |
| 5 | Prepare cleaned data for predictive models | Future failure prediction capability |

---

## Evidence Sources

- Full analysis: `notebooks/Equipment_Maintenance_Analysis.ipynb`
- SQL reports: `sql/maintenance_analysis.sql`
- Dashboard preview: `images/dashboard.png`

---

## Next Step

Build an interactive Power BI dashboard using the cleaned dataset and publish KPI cards for failure rate, tool wear and machine-type risk.
