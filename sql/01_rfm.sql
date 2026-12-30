SELECT customer_unique_id,
 CAST(julianday((SELECT date(MAX(order_purchase_timestamp),'+1 day') FROM pedidos))-julianday(MAX(order_purchase_timestamp)) AS INTEGER) AS recencia_dias,
 COUNT(DISTINCT order_id) AS frequencia,
 ROUND(SUM(payment_value),2) AS monetario
FROM pedidos GROUP BY customer_unique_id;
