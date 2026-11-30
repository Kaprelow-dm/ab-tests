-- 03_segments.sql
-- Считаем конверсию по устройствам (mobile, desktop, tablet)

SELECT 
    device_type,
    "group",
    SUM(form_opened) AS opened,
    SUM(form_submitted) AS submitted,
    ROUND(100.0 * SUM(form_submitted) / NULLIF(SUM(form_opened), 0), 2) AS cr_pct
FROM ab_test
GROUP BY device_type, "group"
ORDER BY device_type, "group";