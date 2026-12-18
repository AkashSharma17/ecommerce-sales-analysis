-- ============================================================================
-- 02_business_queries.sql
-- E-Commerce Sales Analytics Queries (SQLite / Standard SQL)
-- Target Table: processed_sales
-- ============================================================================

-- 1. Executive KPIs: Total Orders, Total Quantity, Total Revenue, AOV
SELECT
    COUNT(DISTINCT Order_ID) AS total_orders,
    ROUND(SUM(Quantity), 2) AS total_quantity_sold,
    ROUND(SUM(Total_Sales), 2) AS total_revenue,
    ROUND(SUM(Total_Sales) / NULLIF(COUNT(DISTINCT Order_ID), 0), 2) AS avg_order_value
FROM processed_sales;


-- 2. Monthly Revenue & Month-over-Month (MoM) Growth % (Window Function: LAG)
WITH monthly_sales AS (
    SELECT
        Year,
        Month,
        printf('%04d-%02d', Year, Month) AS year_month,
        COUNT(DISTINCT Order_ID) AS total_orders,
        ROUND(SUM(Quantity), 2) AS total_quantity,
        ROUND(SUM(Total_Sales), 2) AS monthly_revenue
    FROM processed_sales
    GROUP BY Year, Month
)
SELECT
    year_month,
    total_orders,
    total_quantity,
    monthly_revenue,
    LAG(monthly_revenue) OVER (ORDER BY Year, Month) AS prev_month_revenue,
    ROUND(
        (monthly_revenue - LAG(monthly_revenue) OVER (ORDER BY Year, Month)) * 100.0
        / NULLIF(LAG(monthly_revenue) OVER (ORDER BY Year, Month), 0),
        2
    ) AS mom_growth_pct
FROM monthly_sales
ORDER BY Year, Month;


-- 3. Top Products by Revenue & Revenue Share %
WITH product_summary AS (
    SELECT
        Product,
        COUNT(DISTINCT Order_ID) AS total_orders,
        ROUND(SUM(Quantity), 2) AS total_quantity_sold,
        ROUND(AVG(Price_Per_Unit), 2) AS avg_unit_price,
        ROUND(SUM(Total_Sales), 2) AS product_revenue
    FROM processed_sales
    GROUP BY Product
)
SELECT
    Product,
    total_orders,
    total_quantity_sold,
    avg_unit_price,
    product_revenue,
    ROUND(product_revenue * 100.0 / NULLIF(SUM(product_revenue) OVER (), 0), 2) AS revenue_share_pct,
    RANK() OVER (ORDER BY product_revenue DESC) AS revenue_rank
FROM product_summary
ORDER BY revenue_rank, Product;


-- 4. Top Products by Quantity Sold
SELECT
    Product,
    ROUND(SUM(Quantity), 2) AS total_quantity_sold,
    ROUND(SUM(Total_Sales), 2) AS total_revenue,
    RANK() OVER (ORDER BY SUM(Quantity) DESC) AS quantity_rank
FROM processed_sales
GROUP BY Product
ORDER BY quantity_rank, Product;


-- 5. Regional Performance by Customer_Region
WITH region_summary AS (
    SELECT
        Customer_Region,
        COUNT(DISTINCT Order_ID) AS total_orders,
        ROUND(SUM(Quantity), 2) AS total_quantity_sold,
        ROUND(SUM(Total_Sales), 2) AS total_revenue
    FROM processed_sales
    GROUP BY Customer_Region
)
SELECT
    Customer_Region,
    total_orders,
    total_quantity_sold,
    total_revenue,
    ROUND(total_revenue * 100.0 / NULLIF(SUM(total_revenue) OVER (), 0), 2) AS revenue_share_pct,
    ROUND(total_revenue / NULLIF(total_orders, 0), 2) AS avg_order_value
FROM region_summary
ORDER BY total_revenue DESC;
