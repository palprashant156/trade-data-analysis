-- SQL query for analytics

-- Top 5 trading partners for each country
WITH ranked_partners AS (
    SELECT
        country,
        partner_country,
        SUM(value_usd) AS total_trade_value,
        ROW_NUMBER() OVER(PARTITION BY country ORDER BY SUM(value_usd) DESC) as rank
    FROM
        trade_data
    GROUP BY
        country,
        partner_country
)
SELECT
    country,
    partner_country,
    total_trade_value
FROM
    ranked_partners
WHERE
    rank <= 5;
