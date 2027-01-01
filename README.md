# Ecommerce Sales Analysis (Python + SQL + Tableau)

I cleaned and analyzed ecommerce orders from January to April 2026 to see which products and regions bring in the most revenue.

**[View the live dashboard](https://public.tableau.com/views/E-CommerceSalesPerformance_17975264470380/Dashboard1)**

## Dashboard

You can switch the dashboard between USD and PKR.

![E-commerce sales dashboard in USD](dashboard/sales-dashboard-usd.png)

<details>
<summary>See the PKR view</summary>

![E-commerce sales dashboard in PKR](dashboard/sales-dashboard-pkr.png)

</details>

## Key numbers

| Orders | Units sold | Revenue (USD) | Average order value (USD) |
|--------|------------|---------------|---------------------------|
| 196 | 298 | 93,730 | 478.21 |

## What I found

- Laptops bring in about 57% of revenue (USD 53,400).
- East is the top region with USD 23,870, about 25% of revenue.
- Central is the smallest region with USD 10,580.

## How the project works

Python loads 200 raw rows, fills missing values, removes 4 invalid rows and adds sales, month and year columns. The clean data goes into a SQLite database, where SQL queries cover KPIs, monthly growth, product rankings and regional performance.

## Tools

Python, Pandas, SQL (SQLite) and Tableau Public

## Run it yourself

You'll need Python 3.8 or newer.

```bash
git clone https://github.com/AkashSharma17/ecommerce-sales-analysis.git
cd ecommerce-sales-analysis

python3 -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate

pip install -r requirements.txt
python3 main.py
```

## Project structure

- `src/` has the Python code for loading, cleaning, analysis and charts
- `sql/` has the table setup and business queries
- `dashboard/` has the Tableau workbook and screenshots
- `data/raw/` has the original data

## License

[MIT](LICENSE)