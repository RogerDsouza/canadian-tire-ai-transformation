-- Manual entry rate by payment provider
SELECT
    provider,
    COUNT(*) AS payments,
    SUM(manual_entry_flag) AS manual_entries,
    ROUND(1.0 * SUM(manual_entry_flag) / COUNT(*), 4) AS manual_entry_rate
FROM    
    payments
GROUP BY
    provider
ORDER BY    
    manual_entry_rate DESC;

-- Missing order references (reconciliation waste)
SELECT  
    COUNT(*) AS missing_order_ref_payments
FROM
    payments
WHERE 
    order_id IS NULL;

--Renconciliation workload by team
SELECT
    handled_by,
    COUNT(*) AS events,
    SUM(minutes_spent) AS total_minutes,
    ROUND(AVG(minutes_spent), 2) AS avg_minutes
FROM 
    reconciliation_events
GROUP BY
    handled_by
ORDER BY
    total_minutes DESC;