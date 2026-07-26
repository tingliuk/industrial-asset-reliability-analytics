-- ==========================================================
-- Industrial Equipment Maintenance Analysis
-- SQL Reporting Examples
-- Author: Ting Liu
-- Dataset: AI4I 2020 Predictive Maintenance (Maintenance table)
-- ==========================================================
--
-- These queries demonstrate how similar analyses can be performed
-- within a relational database for Data Maintenance Officer /
-- Data Analyst workflows.
-- ==========================================================


-------------------------------------------------------------
-- SQL 1
-- Display all maintenance records
--
-- Business Question:
-- What records are currently stored in the maintenance system?
-------------------------------------------------------------

SELECT *
FROM Maintenance;


-------------------------------------------------------------
-- SQL 2
-- Count machines by type
--
-- Business Question:
-- Which machine type is most common in the fleet?
-------------------------------------------------------------

SELECT
    Type,
    COUNT(*) AS Machine_Count
FROM Maintenance
GROUP BY Type
ORDER BY Machine_Count DESC;


-------------------------------------------------------------
-- SQL 3
-- Failure rate by machine type
--
-- Business Question:
-- Which machine type has the highest failure rate?
-------------------------------------------------------------

SELECT
    Type,
    ROUND(AVG(Target) * 100, 2) AS Failure_Rate
FROM Maintenance
GROUP BY Type
ORDER BY Failure_Rate DESC;


-------------------------------------------------------------
-- SQL 4
-- Average tool wear by failure type
--
-- Business Question:
-- How does average tool wear differ across failure categories?
-------------------------------------------------------------

SELECT
    Failure_Type,
    AVG(Tool_Wear_Min) AS Avg_Tool_Wear
FROM Maintenance
GROUP BY Failure_Type
ORDER BY Avg_Tool_Wear DESC;


-------------------------------------------------------------
-- SQL 5
-- Invalid rotational speed records
--
-- Business Question:
-- Are there any invalid RPM values that require correction?
-------------------------------------------------------------

SELECT *
FROM Maintenance
WHERE Rotational_Speed_RPM <= 0;


-------------------------------------------------------------
-- SQL 6
-- Duplicate Product IDs
--
-- Business Question:
-- Are there duplicate product identifiers in the maintenance table?
-------------------------------------------------------------

SELECT
    Product_ID,
    COUNT(*) AS Record_Count
FROM Maintenance
GROUP BY Product_ID
HAVING COUNT(*) > 1
ORDER BY Record_Count DESC;


-------------------------------------------------------------
-- SQL 7
-- Machine performance summary
--
-- Business Question:
-- What are the key operational metrics by machine type?
-------------------------------------------------------------

SELECT
    Type,
    COUNT(*) AS Machine_Count,
    ROUND(AVG(Torque_Nm), 2) AS Avg_Torque,
    ROUND(AVG(Rotational_Speed_RPM), 2) AS Avg_RPM,
    ROUND(AVG(Tool_Wear_Min), 2) AS Avg_Tool_Wear,
    ROUND(AVG(Target) * 100, 2) AS Failure_Rate
FROM Maintenance
GROUP BY Type
ORDER BY Failure_Rate DESC;


-------------------------------------------------------------
-- SQL 8
-- Failure type distribution
--
-- Business Question:
-- Which failure type occurs most frequently?
-------------------------------------------------------------

SELECT
    Failure_Type,
    COUNT(*) AS Failure_Count,
    ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM Maintenance), 2) AS Percentage
FROM Maintenance
GROUP BY Failure_Type
ORDER BY Failure_Count DESC;


-------------------------------------------------------------
-- SQL 9
-- High tool wear monitoring
--
-- Business Question:
-- Which machines currently show elevated tool wear?
-------------------------------------------------------------

SELECT
    Product_ID,
    Type,
    Tool_Wear_Min,
    Torque_Nm,
    Rotational_Speed_RPM,
    Failure_Type,
    Target
FROM Maintenance
WHERE Tool_Wear_Min >= 200
ORDER BY Tool_Wear_Min DESC;


-------------------------------------------------------------
-- SQL 10
-- Executive KPI summary
--
-- Business Question:
-- What are the headline maintenance KPIs for management reporting?
-------------------------------------------------------------

SELECT
    COUNT(*) AS Total_Machines,
    SUM(Target) AS Total_Failures,
    ROUND(AVG(Target) * 100, 2) AS Overall_Failure_Rate,
    ROUND(AVG(Tool_Wear_Min), 2) AS Avg_Tool_Wear,
    ROUND(AVG(Torque_Nm), 2) AS Avg_Torque,
    ROUND(AVG(Rotational_Speed_RPM), 2) AS Avg_RPM
FROM Maintenance;
