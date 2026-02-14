-- BI Analytics Pipeline - Database Schema
-- Use with SQLite or adapt for PostgreSQL

-- Customers (cleaned)
CREATE TABLE IF NOT EXISTS customers (
    customer_id TEXT PRIMARY KEY,
    signup_date DATE NOT NULL,
    region TEXT NOT NULL,
    segment TEXT NOT NULL,
    age_group TEXT NOT NULL
);

-- Products (cleaned)
CREATE TABLE IF NOT EXISTS products (
    product_id TEXT PRIMARY KEY,
    category TEXT NOT NULL,
    unit_price REAL NOT NULL CHECK (unit_price >= 0),
    cost_price REAL NOT NULL CHECK (cost_price >= 0),
    CONSTRAINT valid_margin CHECK (unit_price >= cost_price)
);

-- Transactions (cleaned with derived columns)
CREATE TABLE IF NOT EXISTS transactions (
    transaction_id TEXT PRIMARY KEY,
    customer_id TEXT NOT NULL,
    product_id TEXT NOT NULL,
    quantity INTEGER NOT NULL CHECK (quantity > 0),
    transaction_date DATE NOT NULL,
    discount REAL NOT NULL CHECK (discount >= 0 AND discount < 1),
    channel TEXT NOT NULL,
    revenue REAL NOT NULL CHECK (revenue >= 0),
    profit REAL,
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id),
    FOREIGN KEY (product_id) REFERENCES products(product_id)
);

-- Indexes for KPI queries
CREATE INDEX IF NOT EXISTS idx_transactions_date ON transactions(transaction_date);
CREATE INDEX IF NOT EXISTS idx_transactions_customer ON transactions(customer_id);
CREATE INDEX IF NOT EXISTS idx_transactions_region ON transactions(customer_id);  -- join via customers
CREATE INDEX IF NOT EXISTS idx_customers_region ON customers(region);
