-- Trade Data Database Schema
-- SQLite Database for International Trade Analysis

-- Drop tables if they exist
DROP TABLE IF EXISTS inventory_logs;
DROP TABLE IF EXISTS supplier_analysis;
DROP TABLE IF EXISTS shipments;

-- Main shipments table
CREATE TABLE shipments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    date_of_shipment DATE,
    year INTEGER,
    month INTEGER,
    quarter INTEGER,
    quarter_year TEXT,
    
    -- Product Information
    hsn_code INTEGER,
    hsn_description TEXT,
    goods_description TEXT,
    
    -- Parsed Product Details
    model_name TEXT,
    model_number TEXT,
    capacity TEXT,
    material_type TEXT,
    category TEXT,
    sub_category TEXT,
    
    -- Quantity and Units
    quantity REAL,
    unit_original TEXT,
    unit_standardized TEXT,
    embedded_quantity INTEGER,
    
    -- Pricing
    unit_price_inr REAL,
    usd_unit_price REAL,
    total_value_inr REAL,
    duty_paid_inr REAL,
    grand_total_inr REAL,
    landed_cost_per_unit REAL,
    value_per_unit REAL,
    duty_percentage REAL,
    
    -- Supplier Information
    supplier_name TEXT,
    supplier_name_clean TEXT,
    supplier_address TEXT,
    supplier_longevity INTEGER,
    supplier_status TEXT,
    supplier_active_current_year BOOLEAN,
    
    -- Additional Attributes
    shipment_size TEXT,
    period_type TEXT,
    is_current_year BOOLEAN,
    has_model_info BOOLEAN,
    has_material_info BOOLEAN,
    has_capacity_info BOOLEAN,
    
    -- Anomaly Detection
    anomaly_flag BOOLEAN,
    anomaly_reason TEXT,
    
    -- Timestamps
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create indexes for performance
CREATE INDEX idx_shipments_date ON shipments(date_of_shipment);
CREATE INDEX idx_shipments_year ON shipments(year);
CREATE INDEX idx_shipments_hsn ON shipments(hsn_code);
CREATE INDEX idx_shipments_category ON shipments(category);
CREATE INDEX idx_shipments_supplier ON shipments(supplier_name_clean);
CREATE INDEX idx_shipments_year_category ON shipments(year, category);

-- Supplier analysis summary table
CREATE TABLE supplier_analysis (
    supplier_name_clean TEXT PRIMARY KEY,
    first_transaction_year INTEGER,
    last_transaction_year INTEGER,
    years_active INTEGER,
    total_shipments INTEGER,
    total_value_inr REAL,
    total_duty_paid_inr REAL,
    total_grand_total_inr REAL,
    avg_shipment_value REAL,
    avg_duty_percentage REAL,
    supplier_status TEXT,
    primary_category TEXT,
    hsn_codes_count INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Inventory/Stock log table (for tracking changes over time)
CREATE TABLE inventory_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    year INTEGER,
    quarter INTEGER,
    month INTEGER,
    category TEXT,
    sub_category TEXT,
    hsn_code INTEGER,
    total_quantity REAL,
    total_value_inr REAL,
    total_duty_paid_inr REAL,
    total_grand_total_inr REAL,
    shipment_count INTEGER,
    avg_unit_price REAL,
    avg_landed_cost_per_unit REAL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_inventory_year_category ON inventory_logs(year, category);
CREATE INDEX idx_inventory_quarter ON inventory_logs(year, quarter);
