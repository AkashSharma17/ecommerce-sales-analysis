-- ============================================================================
-- 01_schema_and_setup.sql
-- E-Commerce Sales Analytics (SQLite / Standard SQL)
-- ============================================================================

CREATE TABLE IF NOT EXISTS raw_sales (
    Order_ID INTEGER,
    Product TEXT,
    Quantity REAL,
    Price_Per_Unit REAL,
    Order_Date TEXT,
    Customer_Region TEXT
);

CREATE TABLE IF NOT EXISTS processed_sales (
    Order_ID INTEGER,
    Product TEXT,
    Quantity REAL,
    Price_Per_Unit REAL,
    Order_Date TEXT,
    Customer_Region TEXT,
    Total_Sales REAL,
    Month INTEGER,
    Year INTEGER
);

CREATE INDEX IF NOT EXISTS idx_processed_sales_product ON processed_sales(Product);
CREATE INDEX IF NOT EXISTS idx_processed_sales_region ON processed_sales(Customer_Region);
CREATE INDEX IF NOT EXISTS idx_processed_sales_order_date ON processed_sales(Order_Date);
CREATE INDEX IF NOT EXISTS idx_processed_sales_year_month ON processed_sales(Year, Month);
