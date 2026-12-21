
-- Zippto Night Owl | DuckDB SQL
-- Load data/cleaned_orders.csv.gz as a table named clean_orders.
-- The clean table is already deduplicated, timezone-normalized, city-normalized,
-- excludes test orders/cancellations, and retains refunds as negative revenue rows.

-- Q01. What is the overall order and financial scale?
SELECT COUNT(*) FILTER (WHERE status='DELIVERED') AS delivered_orders,
       SUM(gmv) FILTER (WHERE status='DELIVERED') AS delivered_gmv,
       SUM(net_revenue) AS net_revenue,
       SUM(contribution_margin) AS contribution_margin
FROM clean_orders;

-- Q02. How does demand vary by city?
SELECT city_clean, COUNT(*) FILTER (WHERE status='DELIVERED') AS delivered_orders
FROM clean_orders GROUP BY 1 ORDER BY 2 DESC;

-- Q03. How does demand vary by hour band?
SELECT hour_band, COUNT(*) FILTER (WHERE status='DELIVERED') AS delivered_orders
FROM clean_orders GROUP BY 1 ORDER BY 1;

-- Q04. Are 00:00-04:00 orders contribution-margin positive?
SELECT SUM(contribution_margin) AS total_night_contribution_margin,
       COUNT(*) FILTER (WHERE status='DELIVERED') AS delivered_night_orders,
       SUM(contribution_margin) /
         NULLIF(COUNT(*) FILTER (WHERE status='DELIVERED'),0) AS net_cm_per_delivered_night_order
FROM clean_orders WHERE is_night;

-- Q05. Which cities have the weakest night economics?
SELECT city_clean,
       SUM(contribution_margin) AS night_contribution_margin,
       COUNT(*) FILTER (WHERE status='DELIVERED') AS delivered_night_orders,
       SUM(contribution_margin) /
         NULLIF(COUNT(*) FILTER (WHERE status='DELIVERED'),0) AS net_cm_per_delivered_night_order
FROM clean_orders WHERE is_night GROUP BY 1 ORDER BY 2;

-- Q06. What is contribution margin by city and hour band?
SELECT city_clean, hour_band,
       SUM(contribution_margin) AS net_contribution_margin,
       COUNT(*) FILTER (WHERE status='DELIVERED') AS delivered_orders
FROM clean_orders GROUP BY 1,2 ORDER BY 1,2;

-- Q07. What is the refund reversal and cancellation rate?
-- Cancellations were excluded from clean_orders; use raw deduplicated orders for cancellation denominator.
SELECT
  COUNT(*) FILTER (WHERE status='REFUNDED') AS refund_rows,
  COUNT(*) FILTER (WHERE status='DELIVERED') AS delivered_orders,
  COUNT(*) FILTER (WHERE status='REFUNDED')::DOUBLE /
    NULLIF(COUNT(*) FILTER (WHERE status='DELIVERED'),0) AS refund_rows_per_delivered_order
FROM clean_orders;

-- Q08. What is on-time delivery performance?
SELECT AVG(CASE WHEN delivered_minutes <= promised_minutes THEN 1.0 ELSE 0.0 END) AS on_time_rate,
       AVG(delivered_minutes-promised_minutes) AS avg_minutes_vs_promise
FROM clean_orders WHERE status='DELIVERED';

-- Q09. What is average order value and discount intensity?
SELECT AVG(gmv) AS avg_gmv_per_delivered_order,
       AVG(discount) AS avg_discount_per_delivered_order,
       AVG(delivery_fee) AS avg_delivery_fee
FROM clean_orders WHERE status='DELIVERED';

-- Q10. How much of demand uses a promo?
SELECT AVG(CASE WHEN promo_code IS NOT NULL THEN 1.0 ELSE 0.0 END) AS promo_order_share,
       AVG(discount) FILTER (WHERE promo_code IS NOT NULL) AS avg_discount_on_promo_orders
FROM clean_orders WHERE status='DELIVERED';

-- Q11. What does the free-delivery experiment do to customer outcomes?
-- Use outputs/experiment_customer_level.csv for customer-level zero-filled outcomes.
-- This query can be run after loading that file as experiment_customer_level.
SELECT experiment_group, AVG(converted) AS conversion,
       AVG(orders) AS orders_per_assigned_customer,
       AVG(contribution_margin) AS cm_per_assigned_customer
FROM experiment_customer_level GROUP BY 1;

-- Q12. Is night demand trending up or down?
SELECT week_start, COUNT(*) AS delivered_night_orders,
       SUM(contribution_margin) AS night_contribution_margin
FROM clean_orders
WHERE is_night AND status='DELIVERED'
GROUP BY 1 ORDER BY 1;
