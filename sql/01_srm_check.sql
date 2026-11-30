-- 01_srm_check.sql
-- Проверка SRM + качество данных

-- 1. Юзеры по группам + доля
SELECT 
    "group" AS grp,
    COUNT(*) AS users,
    ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM ab_test), 2) AS pct
FROM ab_test
GROUP BY "group"
ORDER BY "group";

-- 2. Хи-квадрат для SRM (сравниваем с критическим 3.84 для α=0.05, df=1)
WITH counts AS (
    SELECT "group", COUNT(*) AS n FROM ab_test GROUP BY "group"
),
total AS (
    SELECT SUM(n) AS total_n FROM counts
),
expected AS (
    SELECT c."group", t.total_n / 2.0 AS exp_n
    FROM counts c, total t
)
SELECT 
    ROUND(SUM((c.n - e.exp_n) * (c.n - e.exp_n) / e.exp_n), 4) AS chi_sq,
    CASE
        WHEN SUM((c.n - e.exp_n) * (c.n - e.exp_n) / e.exp_n) < 3.84
            THEN 'OK — SRM нет (chi_sq < 3.84, p > 0.05)'
        ELSE '⚠️ SRM! Перекос (chi_sq >= 3.84, p < 0.05)'
    END AS verdict
FROM counts c
JOIN expected e ON c."group" = e."group";

-- 3. Распределение по устройствам внутри каждой группы
SELECT 
    "group",
    device_type,
    COUNT(*) AS users,
    ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (PARTITION BY "group"), 2) AS pct_within_group
FROM ab_test
GROUP BY "group", device_type
ORDER BY device_type, "group";

-- 4. Проверка пропусков и дублей
SELECT 
    COUNT(*) AS total_rows,
    COUNT(DISTINCT user_id) AS unique_users,
    SUM(CASE WHEN form_opened    IS NULL THEN 1 ELSE 0 END) AS null_form_opened,
    SUM(CASE WHEN form_submitted IS NULL THEN 1 ELSE 0 END) AS null_form_submitted,
    SUM(CASE WHEN approved       IS NULL THEN 1 ELSE 0 END) AS null_approved
FROM ab_test;