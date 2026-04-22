import matplotlib.pyplot as plt
import pandas as pd
from sqlalchemy import create_engine

# Подключение к базе данных PostgreSQL
db_url = 'postgresql+psycopg2://postgres:N584@localhost:5432/shop_analytics_db'
engine = create_engine(db_url)

# Исправленный SQL-запрос: выбираем дату и сумму продажи
query = 'SELECT sale_date, total_amount FROM sales ORDER BY sale_date ASC;'

# Загружаем данные в DataFrame
df = pd.read_sql(query, engine)

# Преобразуем столбец даты в формат datetime
df['sale_date'] = pd.to_datetime(df['sale_date'])

# Делаем дату индексом
df.set_index('sale_date', inplace=True)

# 1. Дневная выручка
daily_sales = df['total_amount'].resample('D').sum().fillna(0)
print("--- 1. Дневная выручка (последние 5 дней) ---")
print(daily_sales.tail(5))
print("\n")

# 2. Накопительная выручка
cumulative_sales = daily_sales.cumsum()
print("--- 2. Накопительная выручка (последние 5 дней) ---")
print(cumulative_sales.tail(5))
print("\n")

# 3. Скользящее среднее за 7 дней
rolling_avg_7d = daily_sales.rolling(window=7).mean().fillna(0)
print("--- 3. Скользящее среднее за 7 дней ---")
print(rolling_avg_7d.tail(5))
print("\n")

# Итоговая таблица динамики
analytics_df = pd.DataFrame({
    'Дневная выручка': daily_sales,
    'Накопительный итог': cumulative_sales,
    'Тренд (7 дней)': rolling_avg_7d
})

analytics_df = analytics_df.round(2)

print("--- ИТОГОВАЯ ТАБЛИЦА ДИНАМИКИ (фрагмент) ---")
print(analytics_df.tail(10))

# Создаем фигуру и два подграфика (ось сверху и снизу)
fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 8), sharex=True)

# --- Верхний график: Столбцы дневной выручки + линия тренда ---
ax1.bar(daily_sales.index, daily_sales.values, label='Дневная выручка', color='skyblue')
ax1.plot(rolling_avg_7d.index, rolling_avg_7d.values, label='Тренд (7 дней)', color='orange', linewidth=2)

ax1.set_title('Ежедневная выручка и тренд')
ax1.set_ylabel('Сумма продаж')
ax1.legend()

# --- Нижний график: Накопительная выручка с заливкой ---
ax2.plot(cumulative_sales.index, cumulative_sales.values, label='Накопительный итог', color='green')
ax2.fill_between(cumulative_sales.index, cumulative_sales.values, color='lightgreen', alpha=0.5)

ax2.set_title('Накопительная выручка')
ax2.set_xlabel('Дата')
ax2.set_ylabel('Сумма продаж')
ax2.legend()

# Общий заголовок для всего Dashboard-а
fig.suptitle('Dashboard продаж', fontsize=16)

# Автоматическая подгонка элементов
plt.tight_layout(rect=[0, 0, 1, 0.96])

# Показ графика
plt.show()