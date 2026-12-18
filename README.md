# Ecommerce Sales Analysis Pipeline

An end-to-end analytics pipeline that processes raw ecommerce order data to deliver SQL queries, cleaned datasets, visual charts, and an interactive Tableau dashboard.

---

## Project Overview

This pipeline covers the full analytics workflow for ecommerce sales data:

- Data ingestion and validation
- Cleaning (duplicates, missing values, data types, anomalies)
- Feature engineering (revenue, monthly and yearly breakdowns)
- SQL schema setup and business queries
- Automated chart generation and interactive BI reporting
- Separate export of cleaned and processed datasets for traceability

---

## Interactive Dashboard

Overview of the E-Commerce Sales Performance dashboard with dynamic currency switching (**USD / PKR**) across monthly trends, regions, and top-selling products.

![E-Commerce Sales Dashboard (USD)](dashboard/sales-dashboard-usd.png)

<details>
<summary>View PKR currency toggle preview</summary>

![E-Commerce Sales Dashboard (PKR)](dashboard/sales-dashboard-pkr.png)

</details>

- [Live Tableau Dashboard](https://public.tableau.com/app/profile/akash.sharma8/viz/E-CommerceSalesPerformance_17975264470380/Dashboard1)
- [Tableau Public Profile](https://public.tableau.com/app/profile/akash.sharma8)

---

## Tech Stack

| Tool | Purpose |
|------|---------|
| Python 3.8+ | Core runtime and pipeline scripts |
| SQL | Schema setup and business querying |
| Tableau | Interactive dashboarding and currency switching |

---

## Quick Start

### Prerequisites

- Python 3.8 or higher
- pip

### Installation

```bash
# Clone the repository
git clone [https://github.com/AkashSharma17/ecommerce-sales-analysis.git](https://github.com/AkashSharma17/ecommerce-sales-analysis.git)
cd ecommerce-sales-analysis

# Create and activate a virtual environment
python -m venv venv
source .venv/bin/activate        # macOS / Linux
venv\Scripts\activate           # Windows

# Install dependencies
pip install -r requirements.txt
```

### Run the Pipeline

```bash
python main.py
```

---

## Project Structure

```text
ecommerce-sales-analysis/
├── main.py                      # Pipeline orchestrator
├── dashboard/
│   ├── E-Commerce Sales Performance.twb
│   ├── sales-dashboard-usd.png
│   └── sales-dashboard-pkr.png
├── sql/
│   ├── 01_schema_and_setup.sql
│   └── 02_business_queries.sql
├── src/
│   ├── logger.py                # Logging configuration
│   ├── loader.py                # Data ingestion
│   ├── data_cleaner.py          # Cleaning and validation
│   ├── feature_engineering.py   # Derived metrics
│   ├── data_analyzer.py         # Business KPI computation
│   ├── visualizer.py            # Chart generation
│   └── exporter.py              # Data export
├── data/
│   ├── raw/                     # Original input data
│   ├── cleaned/                 # Post-cleaning dataset
│   └── processed/               # Feature-engineered dataset
├── visualization/               # Generated charts (PNG)
├── logs/                        # Execution logs
├── setup_project.py             # Folder structure initializer
├── requirements.txt
├── .gitignore
└── README.md
```

---

## Input Data Format

The pipeline expects a CSV file at `data/raw/raw_data.csv` with the following columns:

| Column | Format | Description |
|--------|--------|-------------|
| `Order_ID` | Integer | Unique order identifier |
| `Product` | String | Product name |
| `Quantity` | Float | Units ordered |
| `Price_Per_Unit` | Float | Unit selling price |
| `Order_Date` | `YYYY-MM-DD` | Date of order |
| `Customer_Region` | String | Customer region |

---

## Generated Outputs

### Business Metrics & KPIs
- Total revenue across all orders
- Top 5 selling products by quantity
- Sales and order volume by region
- Monthly sales trend
- Highest revenue-generating product

### Dashboard & Charts
- **Tableau Dashboard:** KPI cards, monthly sales trend, regional sales, top products, price vs. quantity, and USD/PKR switcher
- **Exported Visualizations:** Charts saved under `visualization/`

### Exported Datasets
- `data/cleaned/clean_sales_data.csv` — Cleaned dataset before feature engineering
- `data/processed/processed_sales_data.csv` — Final dataset with engineered features

---

## Skills & Concepts Covered

| Area | Details |
|------|---------|
| **Data Engineering** | End-to-end pipeline from raw ingestion to structured output |
| **Data Cleaning** | Null handling, type normalization, duplicate and anomaly removal |
| **Feature Engineering** | Deriving revenue, month, and year from transactional fields |
| **SQL Analytics** | Schema setup and analytical queries |
| **Business Intelligence** | Interactive Tableau reporting with dynamic currency views |
| **Logging** | Dual-handler logging to file and console |
| **Project Architecture** | Modular Python project organization |

---

## Author

**Akash Sharma**  
GitHub: [@AkashSharma17](https://github.com/AkashSharma17)  
Tableau Public: [akash.sharma8](https://public.tableau.com/app/profile/akash.sharma8)

---

## License

This project is open source and available under the [MIT License](LICENSE).
