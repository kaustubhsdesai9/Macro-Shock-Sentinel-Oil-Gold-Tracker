# Macro-Shock Sentinel: Oil & Gold Price Tracker

## Executive Summary
The **Macro-Shock Sentinel** is an automated intelligence pipeline designed to monitor and alert on significant price volatility in the Oil and Gold markets. By tracking these critical commodities in real-time, the system provides early warning signals for broader "Macro-Shocks," assisting in portfolio hedging and inflationary risk mitigation.

## Key Objectives
*   **Automated Intelligence:** Continuous monitoring of commodity price action using Python-driven pipelines.
*   **Risk Mitigation:** Identify supply-shock signals and safe-haven rotation (Gold) during market stress.
*   **High-Impact BI:** Feeds clean, aggregated data into interactive Tableau dashboards for executive visualization.

## Methodology
The pipeline executes a **Three-Stage Monitoring Cycle**:
1.  **Ingestion:** Real-time commodity price extraction via financial APIs.
2.  **Sentinel Logic:** Algorithmic detection of "Price Shocks" (volatility exceeding historical standard deviations).
3.  **Alerting & Logging:** Automated logging of macro-events and updates to the central data store.

## Tools & Technologies
*   **Language:** Python 3.x (sentinel_pipeline.py).
*   **Libraries:** Pandas, YFinance, Logging.
*   **Automation:** Bash (run_sentinel.sh) and macOS `.command` scheduling.
*   **Visualization:** Tableau (`.twbx` workbook).

## Project Structure
*   `Macro-Shock Sentinel/`: The core Python pipeline and requirements.
*   `Oil and Gold Price Tracker Dashboards.twbx`: Executive Tableau dashboard.
*   `run_sentinel.sh`: Shell script for manual pipeline execution.

---
**Kaustubh Sardesai**  
[LinkedIn](https://www.linkedin.com/in/kaustubhsardesai/) | [Professional Site](https://sites.google.com/view/kaustubhsardesai/home)
