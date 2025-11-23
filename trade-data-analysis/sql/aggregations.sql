-- Trade Data Aggregation Queries
-- Macro Growth Trends, Pareto Analysis, Supplier Logic

-- ============================================================================
-- 1. MACRO GROWTH TRENDS: Year-over-Year Growth
-- ============================================================================

-- Annual aggregates
CREATE VIEW annual_summary AS
SELECT 
    year,
    COUNT(*) as shipment_count,
    SUM(total_value_inr) as total_value,
    SUM(duty_paid_inr) as total_duty,
    SUM(grand_total_inr) as total_grand_total,
    AVG(duty_percentage) as avg_duty_pct,
    COUNT(DISTINCT supplier_name_clean) as unique_suppliers,
    COUNT(DISTINCT hsn_code) as unique_hsn_codes
FROM shipments
WHERE year IS NOT NULL
GROUP BY year
ORDER BY year;

-- YoY Growth calculation
CREATE VIEW yoy_growth AS
SELECT 
    curr.year,
    curr.total_value,
    prev.total_value as prev_year_value,
    ROUND(((curr.total_value - prev.total_value) / prev.total_value) * 100, 2) as value_yoy_growth_pct,
    
    curr.total_duty,
    prev.total_duty as prev_year_duty,
    ROUND(((curr.total_duty - prev.total_duty) / prev.total_duty) * 100, 2) as duty_yoy_growth_pct,
    
    curr.total_grand_total,
    prev.total_grand_total as prev_year_grand_total,
    ROUND(((curr.total_grand_total - prev.total_grand_total) / prev.total_grand_total) * 100, 2) as grand_total_yoy_growth_pct,
    
    curr.shipment_count,
    prev.shipment_count as prev_year_shipments,
    ROUND(((CAST(curr.shipment_count AS REAL) - prev.shipment_count) / prev.shipment_count) * 100, 2) as shipment_yoy_growth_pct
FROM annual_summary curr
LEFT JOIN annual_summary prev ON curr.year = prev.year + 1
WHERE prev.year IS NOT NULL
ORDER BY curr.year;

-- ============================================================================
-- 2. PARETO ANALYSIS: Top 25 HSN Codes by Value
-- ============================================================================

-- HSN Code analysis
CREATE VIEW hsn_value_analysis AS
SELECT 
    hsn_code,
    hsn_description,
    COUNT(*) as shipment_count,
    SUM(quantity) as total_quantity,
    SUM(total_value_inr) as total_value,
    SUM(duty_paid_inr) as total_duty,
    SUM(grand_total_inr) as total_grand_total,
    AVG(duty_percentage) as avg_duty_pct,
    AVG(landed_cost_per_unit) as avg_landed_cost_per_unit
FROM shipments
WHERE hsn_code IS NOT NULL
GROUP BY hsn_code, hsn_description
ORDER BY total_value DESC;

-- Top 25 HSN codes with percentage contribution
CREATE VIEW top_25_hsn_codes AS
WITH total_trade AS (
    SELECT SUM(total_value_inr) as overall_total
    FROM shipments
),
ranked_hsn AS (
    SELECT 
        h.*,
        ROUND((h.total_value / t.overall_total) * 100, 2) as pct_contribution,
        SUM(ROUND((h.total_value / t.overall_total) * 100, 2)) OVER (
            ORDER BY h.total_value DESC
            ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
        ) as cumulative_pct
    FROM hsn_value_analysis h
    CROSS JOIN total_trade t
)
SELECT 
    ROW_NUMBER() OVER (ORDER BY total_value DESC) as rank,
    hsn_code,
    hsn_description,
    shipment_count,
    total_value,
    pct_contribution,
    cumulative_pct,
    CASE 
        WHEN ROW_NUMBER() OVER (ORDER BY total_value DESC) <= 25 THEN 'Top 25'
        ELSE 'Others'
    END as hsn_group
FROM ranked_hsn
ORDER BY total_value DESC;

-- Others aggregate for Top 25 + Others view
CREATE VIEW pareto_summary AS
SELECT 
    hsn_group,
    COUNT(DISTINCT hsn_code) as hsn_count,
    SUM(shipment_count) as total_shipments,
    SUM(total_value) as total_value,
    SUM(pct_contribution) as total_pct_contribution
FROM top_25_hsn_codes
GROUP BY hsn_group;

-- ============================================================================
-- 3. SUPPLIER LOGIC: Active vs Historical Suppliers
-- ============================================================================

-- Current year (2025) suppliers
CREATE VIEW active_suppliers_2025 AS
SELECT DISTINCT 
    supplier_name_clean,
    'Active' as status,
    2025 as year
FROM shipments
WHERE year = 2025;

-- Historical suppliers not in 2025
CREATE VIEW churned_suppliers AS
SELECT DISTINCT
    s.supplier_name_clean,
    'Churned' as status,
    MAX(s.year) as last_active_year,
    COUNT(DISTINCT s.year) as years_active,
    SUM(s.grand_total_inr) as lifetime_value
FROM shipments s
WHERE s.supplier_name_clean NOT IN (
    SELECT supplier_name_clean FROM active_suppliers_2025
)
GROUP BY s.supplier_name_clean;

-- Supplier longevity analysis
CREATE VIEW supplier_longevity AS
SELECT 
    supplier_name_clean,
    MIN(year) as first_year,
    MAX(year) as last_year,
    MAX(year) - MIN(year) + 1 as years_span,
    COUNT(DISTINCT year) as years_active,
    COUNT(*) as total_shipments,
    SUM(grand_total_inr) as lifetime_value,
    AVG(grand_total_inr) as avg_shipment_value,
    CASE 
        WHEN MAX(year) = (SELECT MAX(year) FROM shipments) THEN 'Active'
        ELSE 'Churned'
    END as supplier_status
FROM shipments
GROUP BY supplier_name_clean
ORDER BY lifetime_value DESC;

-- ============================================================================
-- 4. CATEGORY ANALYSIS
-- ============================================================================

-- Category-wise yearly trends
CREATE VIEW category_yearly_trends AS
SELECT 
    year,
    category,
    COUNT(*) as shipment_count,
    SUM(quantity) as total_quantity,
    SUM(total_value_inr) as total_value,
    SUM(duty_paid_inr) as total_duty,
    SUM(grand_total_inr) as total_grand_total,
    AVG(duty_percentage) as avg_duty_pct,
    AVG(landed_cost_per_unit) as avg_landed_cost_per_unit
FROM shipments
WHERE category IS NOT NULL AND year IS NOT NULL
GROUP BY year, category
ORDER BY year, total_value DESC;

-- Sub-category analysis
CREATE VIEW sub_category_analysis AS
SELECT 
    category,
    sub_category,
    COUNT(*) as shipment_count,
    SUM(quantity) as total_quantity,
    SUM(total_value_inr) as total_value,
    SUM(grand_total_inr) as total_grand_total,
    AVG(landed_cost_per_unit) as avg_landed_cost_per_unit,
    COUNT(DISTINCT supplier_name_clean) as unique_suppliers
FROM shipments
WHERE category IS NOT NULL AND sub_category IS NOT NULL
GROUP BY category, sub_category
ORDER BY total_value DESC;

-- ============================================================================
-- 5. QUARTERLY TRENDS
-- ============================================================================

-- Quarterly aggregates
CREATE VIEW quarterly_trends AS
SELECT 
    year,
    quarter,
    quarter_year,
    COUNT(*) as shipment_count,
    SUM(total_value_inr) as total_value,
    SUM(duty_paid_inr) as total_duty,
    SUM(grand_total_inr) as total_grand_total,
    AVG(duty_percentage) as avg_duty_pct
FROM shipments
WHERE year IS NOT NULL AND quarter IS NOT NULL
GROUP BY year, quarter, quarter_year
ORDER BY year, quarter;
