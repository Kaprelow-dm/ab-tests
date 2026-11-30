"""
credit_form_ztest.py
Считает общую конверсию + сегментацию по устройствам (эффект Симпсона).
"""
import sqlite3
import numpy as np
from scipy import stats

DB_PATH = 'db/ab_test_credit_form.db'

def get_data(segment=None):
    """Вытаскиваем данные. Если segment=None, то общие, иначе по конкретному устройству."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    where_clause = f"WHERE device_type = '{segment}'" if segment else ""
    
    query = f"""
    SELECT 
        "group",
        SUM(form_opened) AS opened,
        SUM(form_submitted) AS submitted
    FROM ab_test
    {where_clause}
    GROUP BY "group"
    """
    cursor.execute(query)
    rows = cursor.fetchall()
    conn.close()
    
    data = {}
    for row in rows:
        data[row[0]] = {'opened': row[1], 'submitted': row[2]}
    return data

def run_z_test(c_a, n_a, c_b, n_b):
    """Возвращает p-value, разницу и CI для двух групп."""
    p_a = c_a / n_a if n_a > 0 else 0
    p_b = c_b / n_b if n_b > 0 else 0
    abs_diff = p_b - p_a
    
    # Z-тест
    p_pool = (c_a + c_b) / (n_a + n_b)
    se_pool = np.sqrt(p_pool * (1 - p_pool) * (1/n_a + 1/n_b))
    z_stat = abs_diff / se_pool if se_pool > 0 else 0
    p_value = 2 * (1 - stats.norm.cdf(abs(z_stat)))
    
    # CI для разницы
    se_diff = np.sqrt((p_a*(1-p_a)/n_a) + (p_b*(1-p_b)/n_b))
    margin_diff = 1.96 * se_diff
    ci_diff = (abs_diff - margin_diff, abs_diff + margin_diff)
    
    return p_a, p_b, abs_diff, p_value, ci_diff

def print_result(title, data):
    if 'A' not in data or 'B' not in data:
        print(f"--- {title}: нет данных ---")
        return
        
    n_a, c_a = data['A']['opened'], data['A']['submitted']
    n_b, c_b = data['B']['opened'], data['B']['submitted']
    
    p_a, p_b, abs_diff, p_val, ci = run_z_test(c_a, n_a, c_b, n_b)
    
    print(f"\n--- {title} ---")
    print(f"  A: {p_a*100:.2f}% (n={n_a}) | B: {p_b*100:.2f}% (n={n_b})")
    print(f"  Разница: {abs_diff*100:+.3f} п.п. | p-value: {p_val:.5f}")
    print(f"  95% CI для разницы: [{ci[0]*100:.3f}; {ci[1]*100:.3f}] п.п.")
    
    if p_val < 0.05:
        winner = "B" if abs_diff > 0 else "A"
        print(f"  ✅ ЗНАЧИМО! Победитель: {winner}")
    else:
        print(f"  ❌ Не значимо (шум)")

def main():
    # 1. Общие данные
    data_all = get_data()
    print_result("ОБЩИЙ РЕЗУЛЬТАТ (ВСЕ УСТРОЙСТВА)", data_all)

    # 2. Сегменты
    segments = ['mobile', 'desktop', 'tablet']
    for seg in segments:
        data_seg = get_data(seg)
        print_result(f"СЕГМЕНТ: {seg.upper()}", data_seg)

    # 3. Вывод по эффекту Симпсона
    print("\n" + "="*50)
    print("АНАЛИЗ ЭФФЕКТА СИМПСОНА")
    print("="*50)
    print("Смотри на цифры выше. Если общий результат говорит 'не значимо',")
    print("а в сегментах есть значимые различия — значит, общая картина врет.")
    print("Мы найдем, где фичу катить, а где оставить как было.")

if __name__ == '__main__':
    main()
