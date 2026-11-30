"""
credit_form_gen_data.py
Генерирует реалистичный банковский A/B-датасет.
Создаёт: db/ab_test_credit_form.db и data/ab_test_credit_form.csv
"""
import numpy as np
import pandas as pd
import sqlite3
import os

np.random.seed(42)

N = 200_000

# --- Рандомизация ---
group = np.random.choice(['A', 'B'], size=N, p=[0.5, 0.5])
device = np.random.choice(['mobile', 'desktop', 'tablet'], size=N, p=[0.70, 0.25, 0.05])
channel = np.random.choice(['organic', 'ads', 'partner'], size=N, p=[0.40, 0.35, 0.25])
is_new_user = np.random.choice([0, 1], size=N, p=[0.35, 0.65])

# --- Открытие формы (95% открывают) ---
form_opened = np.random.binomial(1, 0.95, size=N)

# --- Конверсия в отправку (зависит от группы и устройства) ---
rates = {
    ('A', 'mobile'):  0.100,
    ('A', 'desktop'): 0.140,
    ('A', 'tablet'):  0.120,
    ('B', 'mobile'):  0.108,   # +8% отн.
    ('B', 'desktop'): 0.1372,  # -2% отн.
    ('B', 'tablet'):  0.1236,  # +3% отн.
}
conv_rates = np.array([rates[(g, d)] for g, d in zip(group, device)])
form_submitted = np.where(form_opened == 1, np.random.binomial(1, conv_rates), 0)

# --- Guardrail: approved (75% от отправивших, одинаково для A и B) ---
approved = np.where(form_submitted == 1, np.random.binomial(1, 0.75, size=N), 0)

# --- Числовая метрика: время на форме (сек) ---
time_base = np.random.lognormal(mean=3.5, sigma=0.7, size=N)
time_on_form = np.where(form_opened == 1, time_base, 0.0)
time_on_form = np.where((group == 'B') & (device == 'mobile'),  time_on_form * 0.92, time_on_form)
time_on_form = np.where((group == 'B') & (device == 'desktop'), time_on_form * 1.05, time_on_form)
time_on_form = np.round(time_on_form, 1)

# --- Скоринг (для контекста) ---
credit_score = np.random.normal(650, 100, size=N).clip(300, 850).astype(int)

# --- Таймстемпы (за 30 дней) ---
start = pd.Timestamp('2025-01-01')
timestamps = start + pd.to_timedelta(np.random.uniform(0, 30, size=N), unit='D')

# --- Сборка датафрейма ---
df = pd.DataFrame({
    'user_id':        np.arange(1, N + 1),
    'timestamp':      timestamps,
    'group':          group,
    'device_type':    device,
    'channel':        channel,
    'is_new_user':    is_new_user,
    'form_opened':    form_opened,
    'form_submitted': form_submitted,
    'approved':       approved,
    'time_on_form':   time_on_form,
    'credit_score':   credit_score,
})

# --- Сохранение ---
os.makedirs('db', exist_ok=True)
os.makedirs('data', exist_ok=True)

df.to_csv('data/ab_test_credit_form.csv', index=False)

conn = sqlite3.connect('db/ab_test_credit_form.db')
df.to_sql('ab_test', conn, if_exists='replace', index=False)
conn.close()

print(f"✅ Готово. Юзеров: {N}")
print(f"   БД:  db/ab_test_credit_form.db")
print(f"   CSV: data/ab_test_credit_form.csv")
print(f"   Группа A: {(group == 'A').sum()}, Группа B: {(group == 'B').sum()}")