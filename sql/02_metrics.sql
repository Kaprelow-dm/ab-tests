-- 02_metrics.sql
-- Считаем конверсию в отправку заявки и guardrail-метрику (одобрение)

SELECT 
    "group",
    SUM(form_opened) AS total_opened,
    SUM(form_submitted) AS total_submitted,
    ROUND(100.0 * SUM(form_submitted) / NULLIF(SUM(form_opened), 0), 2) AS cr_submit_pct,
    
    -- Guardrail: процент одобренных от отправивших
    SUM(approved) AS total_approved,
    ROUND(100.0 * SUM(approved) / NULLIF(SUM(form_submitted), 0), 2) AS cr_approve_pct
FROM ab_test
GROUP BY "group";