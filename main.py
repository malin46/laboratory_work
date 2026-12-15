import tkinter as tk
from tkinter import ttk, messagebox

# Словарь с коэффициентами перевода в базовые единицы (метры, килограммы, секунды)
UNITS = {
    "Длина": {
        "Метры (м)": 1.0,
        "Километры (км)": 1000.0,
        "Сантиметры (см)": 0.01,
        "Миллиметры (мм)": 0.001,
        "Мили": 1609.34
    },
    "Масса": {
        "Килограммы (кг)": 1.0,
        "Граммы (г)": 0.001,
        "Тонны (т)": 1000.0,
        "Фунты": 0.453592
    },
    "Время": {
        "Секунды (с)": 1.0,
        "Минуты (мин)": 60.0,
        "Часы (ч)": 3600.0,
        "Сутки": 86400.0
    }
}


def update_units(event=None):
    # Обновляем списки единиц при выборе другой физической величины
    cat = combo_category.get()
    unit_list = list(UNITS[cat].keys())

    combo_from["values"] = unit_list
    combo_to["values"] = unit_list

    combo_from.current(0)
    combo_to.current(1)
    label_result.config(text="Результат: ")


def calculate():
    # Получаем строку из поля и меняем запятую на точку, если пользователь ввел дробь через запятую
    text_val = entry_value.get().strip().replace(",", ".")

    try:
        if text_val == "":
            raise ValueError("Введите число для перевода")

        val = float(text_val)

        if val < 0:
            raise ValueError("Физическая величина не может быть меньше нуля")

        cat = combo_category.get()
        u_from = combo_from.get()
        u_to = combo_to.get()

        # Переводим сначала в базовую единицу, потом в нужную
        in_base = val * UNITS[cat][u_from]
        res = in_base / UNITS[cat][u_to]

        # Округляем до 5 знаков после запятой и убираем лишние нули
        res_str = f"{res:.5f}".rstrip("0").rstrip(".")
        if res_str == "":
            res_str = "0"

        label_result.config(text=f"Результат: {res_str} {u_to}")

    except ValueError as e:
        messagebox.showerror("Ошибка", str(e))
    except Exception:
        messagebox.showerror("Ошибка", "Проверьте правильность введенных данных")


def clear_all():
    entry_value.delete(0, tk.END)
    label_result.config(text="Результат: ")


def show_info():
    messagebox.showinfo("О программе", "Конвертер физических величин.\nЛабораторная работа №3.")


# Создаем главное окно
root = tk.Tk()
root.title("Конвертер величин")
root.geometry("400x310")
root.minsize(320, 270)  # Ограничиваем минимальный размер, чтобы элементы не наезжали друг на друга

# Делаем сетку адаптивной при растягивании окна
root.columnconfigure(0, weight=1)
root.rowconfigure(0, weight=1)

# Верхнее меню
main_menu = tk.Menu(root)
file_menu = tk.Menu(main_menu, tearoff=0)
file_menu.add_command(label="Очистить", command=clear_all)
file_menu.add_separator()
file_menu.add_command(label="Выход", command=root.destroy)

main_menu.add_cascade(label="Файл", menu=file_menu)
main_menu.add_command(label="Справка", command=show_info)
root.config(menu=main_menu)

# Основной контейнер с отступами
frame = ttk.Frame(root, padding=15)
frame.grid(row=0, column=0, sticky="nsew")
frame.columnconfigure(1, weight=1)

# Элементы интерфейса
ttk.Label(frame, text="Конвертер физических величин", font=("Segoe UI", 12, "bold")).grid(
    row=0, column=0, columnspan=2, pady=(0, 15)
)

ttk.Label(frame, text="Величина:").grid(row=1, column=0, sticky="w", pady=5)
combo_category = ttk.Combobox(frame, values=list(UNITS.keys()), state="readonly")
combo_category.grid(row=1, column=1, sticky="ew", padx=(10, 0), pady=5)
combo_category.current(0)
combo_category.bind("<<ComboboxSelected>>", update_units)

ttk.Label(frame, text="Значение:").grid(row=2, column=0, sticky="w", pady=5)
entry_value = ttk.Entry(frame)
entry_value.grid(row=2, column=1, sticky="ew", padx=(10, 0), pady=5)

ttk.Label(frame, text="Из:").grid(row=3, column=0, sticky="w", pady=5)
combo_from = ttk.Combobox(frame, state="readonly")
combo_from.grid(row=3, column=1, sticky="ew", padx=(10, 0), pady=5)

ttk.Label(frame, text="В:").grid(row=4, column=0, sticky="w", pady=5)
combo_to = ttk.Combobox(frame, state="readonly")
combo_to.grid(row=4, column=1, sticky="ew", padx=(10, 0), pady=5)

btn_convert = ttk.Button(frame, text="Перевести", command=calculate)
btn_convert.grid(row=5, column=0, columnspan=2, pady=15)

label_result = ttk.Label(frame, text="Результат: ", font=("Segoe UI", 10, "bold"))
label_result.grid(row=6, column=0, columnspan=2, pady=5)

# Заполняем выпадающие списки при запуске
update_units()

root.mainloop()
