import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

# Загружаем датасет напрямую по ссылке без регистрации
url = "https://raw.githubusercontent.com/selva86/datasets/master/Cars93_miss.csv"
df = pd.read_csv(url)

print("Размер таблицы до очистки:", df.shape)
print("Столбцы:", list(df.columns))

# Проверяем пропуски и дубликаты
print("\nПропуски по столбцам:")
print(df.isnull().sum()[df.isnull().sum() > 0])

df = df.drop_duplicates()
# Оставляем строки, где заполнены нужные нам числовые столбцы (Мощность и Цена)
df_clean = df.dropna(subset=["Horsepower", "Price"])
print("Размер после очистки:", df_clean.shape)

# Базовая статистика через NumPy и Pandas
hp = df_clean["Horsepower"].to_numpy()
price = df_clean["Price"].to_numpy()

print(f"\nМощность (л.с.): среднее = {np.mean(hp):.2f}, медиана = {np.median(hp):.2f}, ст. откл. = {np.std(hp):.2f}")
print(f"Цена (тыс. $): среднее = {np.mean(price):.2f}, медиана = {np.median(price):.2f}, ст. откл. = {np.std(price):.2f}")

# Проверка гипотезы: влияет ли мощность двигателя на цену автомобиля
corr = df_clean["Horsepower"].corr(df_clean["Price"])
print(f"\nКоэффициент корреляции Пирсона: {corr:.3f}")
if corr > 0.5:
    print("Вывод: гипотеза подтверждена — с ростом мощности цена заметно растет.")
else:
    print("Вывод: сильной линейной зависимости не обнаружено.")

# Визуализация данных (2 графика)
plt.figure(figsize=(12, 5))

plt.subplot(1, 2, 1)
plt.hist(df_clean["Price"], bins=15, color="skyblue", edgecolor="black")
plt.title("Распределение цен на автомобили")
plt.xlabel("Цена (тыс. $)")
plt.ylabel("Количество моделей")

plt.subplot(1, 2, 2)
plt.scatter(df_clean["Horsepower"], df_clean["Price"], color="coral", alpha=0.7)
plt.title("Зависимость цены от мощности")
plt.xlabel("Мощность (л.с.)")
plt.ylabel("Цена (тыс. $)")

plt.tight_layout()
plt.savefig("result_plots.png", dpi=150)
plt.show()