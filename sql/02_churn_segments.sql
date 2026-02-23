WITH ticket_stats AS(
    SELECT
        customer_id,
        COUNT(*) AS ticket_count,
        SUM(CASE WHEN first_contact_resolution = 0 THEN 1 ELSE 0 END) AS unresolved_count,
        AVG(handle_minutes) AS avg_handle_minutes
    FROM    
        support_tickets
    GROUP BY
        customer_id
),
order_stats AS(
    SELECT
        customer_id,
        COUNT(*) AS orders_2025,
        SUM(order_amount) AS revenue_2025,
        AVG(order_amount) AS aov_2025
    FROM
        orders
    GROUP BY
        customer_id
)
SELECT
      c.segment,
  c.region,
  c.triangle_member,
  COUNT(*) AS customers,
  ROUND(AVG(COALESCE(o.orders_2025, 0)), 2) AS avg_orders,
  ROUND(AVG(COALESCE(o.revenue_2025, 0)), 2) AS avg_revenue,
  ROUND(AVG(COALESCE(t.ticket_count, 0)), 2) AS avg_tickets,
  ROUND(AVG(COALESCE(t.unresolved_count, 0)), 2) AS avg_unresolved
FROM customers c
LEFT JOIN order_stats o ON o.customer_id = c.customer_id
LEFT JOIN ticket_stats t ON t.customer_id = c.customer_id
GROUP BY c.segment, c.region, c.triangle_member
ORDER BY avg_unresolved DESC
LIMIT 20;