"""
credit_form_ttest.py
Считает T-тест Уэлча для числовой метрики (время на форме).
"""
import sqlite3
import pandas as pd
from scipy import stats

DB_PATH = 'db/ab_test_credit_form.db'

def main():
    # 1. Вытаскиваем сырые данные (время) для каждой группы
    conn = sqlite3.connect(DB_PATH)
    query = """
    SELECT "group", time_on_form 
    FROM ab_test 
    WHERE time_on_form > 0 AND device_type = 'mobile'
    """
    df = pd.read_sql_query(query, conn)
    conn.close()

    # Разделяем на две группы
    time_a = df[df['group'] == 'A']['time_on_form']
    time_b = df[df['group'] == 'B']['time_on_form']

    print("="*50)
    print("T-ТЕСТ (Мобилки): Время на форме (сек)")
    print("="*50)
    
    # Считаем средние
    mean_a = time_a.mean()
    mean_b = time_b.mean()
    print(f"Среднее время A: {mean_a:.2f} сек (n={len(time_a)})")
    print(f"Среднее время B: {mean_b:.2f} сек (n={len(time_b)})")
    print(f"Разница: {mean_b - mean_a:.2f} сек")

    # 2. Запускаем T-тест Уэлча (equal_var=False — потому что дисперсии могут быть разные)
    t_stat, p_value = stats.ttest_ind(time_a, time_b, equal_var=False)
    
    print("\n" + "="*50)
    print("РЕЗУЛЬТАТ T-ТЕСТА")
    print("="*50)
    print(f"T-статистика: {t_stat:.4f}")
    print(f"P-value: {p_value:.10f}")

    if p_value < 0.05:
        if mean_b < mean_a:
            print("✅ ЗНАЧИМО: Новая форма БЫСТРЕЕ (время уменьшилось).")
        else:
            print("✅ ЗНАЧИМО: Новая форма МЕДЛЕННЕЕ (время увеличилось).")
    else:
        print("❌ Не значимо: разница в пределах погрешности.")

if __name__ == '__main__':
    main()