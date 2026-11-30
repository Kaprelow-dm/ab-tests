-- 04_ttest.sql
-- Считаем среднее время на форме по группам и устройствам
SELECT 
    device_type,
    "group",
    COUNT(*) AS n,
    ROUND(AVG(time_on_form), 2) AS avg_time,
    ROUND(STDEV(time_on_form), 2) AS std_dev
FROM ab_test
WHERE time_on_form > 0
GROUP BY device_type, "group"
ORDER BY device_type, "group";