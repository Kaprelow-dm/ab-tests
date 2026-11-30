"""
credit_form_plots.py
Строит графики для портфолио (Общая конверсия и по сегментам).
"""
import matplotlib.pyplot as plt
import numpy as np

# Данные из твоего консольного вывода
segments = ['Overall', 'Mobile', 'Desktop', 'Tablet']
conv_a = [11.22, 10.10, 14.26, 11.68]
conv_b = [11.39, 10.65, 13.33, 12.26]

x = np.arange(len(segments))
width = 0.35

fig, ax = plt.subplots(figsize=(10, 6))
rects1 = ax.bar(x - width/2, conv_a, width, label='Group A (Control)', color='#4c72b0')
rects2 = ax.bar(x + width/2, conv_b, width, label='Group B (Treatment)', color='#dd8452')

ax.set_ylabel('Conversion Rate (%)')
ax.set_title('A/B Test Results: Overall vs Segments (Simpson\'s Paradox)')
ax.set_xticks(x)
ax.set_xticklabels(segments)
ax.legend()
ax.grid(axis='y', linestyle='--', alpha=0.7)

# Подписываем значения над столбцами
def autolabel(rects):
    for rect in rects:
        height = rect.get_height()
        ax.annotate(f'{height:.2f}%',
                    xy=(rect.get_x() + rect.get_width() / 2, height),
                    xytext=(0, 3),  # 3 points vertical offset
                    textcoords="offset points",
                    ha='center', va='bottom', fontsize=9)

autolabel(rects1)
autolabel(rects2)

fig.tight_layout()
plt.savefig('reports/ab_test_results.png', dpi=300) # Сохраняем в папку reports
print("График сохранен в reports/ab_test_results.png")
plt.show()