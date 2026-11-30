import sqlite3
import numpy as np
import pandas as pd
from scipy import stats

from statsmodels.stats.multicomp import pairwise_tukeyhsd

DB_PATH = 'db/ab_test_credit_form.db'
np.random.seed(42)
def main():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # ЖЕСТКО УДАЛЯЕМ ГРУППУ C, ЧТОБЫ ОНА НЕ МЕШАЛА
    cursor.execute("DELETE FROM ab_test WHERE \"group\" = 'C'")
    conn.commit()
    print("Очистили старую группу C (если была).")
    
    # Берем 50к юзеров из A (или любых) для копии
    df_c = pd.read_sql_query("SELECT * FROM ab_test LIMIT 50000", conn).copy()
    df_c['user_id'] = df_c['user_id'] + 1000000
    df_c['group'] = 'C'
    
    # Закладываем эффект C: на мобилках 40 сек, на десктопе 41 сек
    mask_mobile = df_c['device_type'] == 'mobile'
    mask_desktop = df_c['device_type'] == 'desktop'
    
    df_c.loc[mask_mobile, 'time_on_form'] = np.random.normal(40, 5, size=mask_mobile.sum())
    df_c.loc[mask_desktop, 'time_on_form'] = np.random.normal(41, 5, size=mask_desktop.sum())
    
    df_c.to_sql('ab_test', conn, if_exists='append', index=False)
    print("Группа C успешно создана заново!")

    # 2. Считаем ANOVA
    query = "SELECT \"group\", time_on_form FROM ab_test WHERE device_type = 'mobile' AND time_on_form > 0"
    df = pd.read_sql_query(query, conn)
    conn.close()

    group_a = df[df['group'] == 'A']['time_on_form']
    group_b = df[df['group'] == 'B']['time_on_form']
    group_c = df[df['group'] == 'C']['time_on_form']

    print("\nСреднее время на мобилках (сек):")
    print(f"Группа A: {group_a.mean():.2f} (n={len(group_a)})")
    print(f"Группа B: {group_b.mean():.2f} (n={len(group_b)})")
    print(f"Группа C: {group_c.mean():.2f} (n={len(group_c)})")

    f_stat, p_value = stats.f_oneway(group_a, group_b, group_c)
    
    print("\n" + "="*50)
    print("РЕЗУЛЬТАТ ANOVA")
    print("="*50)
    print(f"F-статистика: {f_stat:.4f}")
    print(f"P-value: {p_value:.10f}")

    if p_value < 0.05:
        print("✅ ЗНАЧИМО: Есть разница хотя бы между одной из групп.")
    else:
        print("❌ Не значимо: Все три группы одинаковы.")

    # 3. POST-HOC ТЕСТ (Тьюки)
    print("\n" + "="*50)
    print("POST-HOC ТЕСТ (Тьюки): Кто именно победил?")
    print("="*50)
    tukey = pairwise_tukeyhsd(endog=df['time_on_form'], groups=df['group'], alpha=0.05)
    print(tukey)

if __name__ == '__main__':
    main()