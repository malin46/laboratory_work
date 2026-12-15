import json
import os
import requests
import telebot
from telebot import types

TOKEN = "ВАШ_ТОКЕН_БОТА"
bot = telebot.TeleBot(TOKEN)

FILE_NAME = "settings.json"


# Загружаем настройки из файла
def get_settings():
    if os.path.exists(FILE_NAME):
        f = open(FILE_NAME, "r", encoding="utf-8")
        data = json.load(f)
        f.close()
        return data
    return {}


# Сохраняем настройки в файл
def set_settings(data):
    f = open(FILE_NAME, "w", encoding="utf-8")
    json.dump(data, f, ensure_ascii=False, indent=2)
    f.close()


# Запрос погоды по названию города через Open-Meteo API
def fetch_weather(city, unit):
    try:
        # Сначала узнаем координаты города
        url1 = f"https://geocoding-api.open-meteo.com/v1/search?name={city}&count=1&language=ru"
        r1 = requests.get(url1, timeout=5)
        data1 = r1.json()

        if "results" not in data1:
            return None

        info = data1["results"][0]
        lat = info["latitude"]
        lon = info["longitude"]
        name = info["name"]

        # Теперь запрашиваем саму погоду по координатам
        url2 = (
            f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}"
            f"&current_weather=true&temperature_unit={unit}"
        )
        r2 = requests.get(url2, timeout=5)
        data2 = r2.json()
        weather = data2["current_weather"]

        temp = weather["temperature"]
        wind = weather["windspeed"]
        sign = "°F" if unit == "fahrenheit" else "°C"

        answer = f"Город: {name}\nТемпература: {temp} {sign}\nВетер: {wind} км/ч"
        return answer

    except requests.exceptions.RequestException:
        return "Ошибка сети. Не удалось подключиться к серверу погоды."
    except Exception:
        return "Произошла ошибка при получении погоды."


# Обычная клавиатура снизу
def get_menu():
    kb = types.ReplyKeyboardMarkup(resize_keyboard=True)
    kb.add("Погода в городе", "Мой город")
    kb.add("Единицы измерения", "Помощь")
    return kb


@bot.message_handler(commands=["start"])
def start_message(message):
    uid = str(message.from_user.id)
    settings = get_settings()

    if uid not in settings:
        settings[uid] = {"city": "Москва", "unit": "celsius"}
        set_settings(settings)

    bot.send_message(
        message.chat.id,
        "Привет! Напиши название города, и я пришлю текущую погоду.",
        reply_markup=get_menu()
    )


@bot.message_handler(func=lambda msg: msg.text == "Помощь")
def help_message(message):
    bot.send_message(
        message.chat.id,
        "Просто отправь название города текстом.\n"
        "Последний найденный город запоминается в 'Мой город'.\n"
        "В 'Единицы измерения' можно переключить °C и °F."
    )


@bot.message_handler(func=lambda msg: msg.text == "Единицы измерения")
def choose_units(message):
    kb = types.InlineKeyboardMarkup()
    b1 = types.InlineKeyboardButton("Цельсий (°C)", callback_data="set_celsius")
    b2 = types.InlineKeyboardButton("Фаренгейт (°F)", callback_data="set_fahrenheit")
    kb.add(b1, b2)
    bot.send_message(message.chat.id, "В чем показывать температуру?", reply_markup=kb)


@bot.callback_query_handler(func=lambda call: call.data.startswith("set_"))
def save_units(call):
    uid = str(call.from_user.id)
    unit = call.data.replace("set_", "")

    settings = get_settings()
    if uid not in settings:
        settings[uid] = {"city": "Москва", "unit": unit}
    else:
        settings[uid]["unit"] = unit
    set_settings(settings)

    bot.answer_callback_query(call.id, "Сохранено")
    bot.send_message(call.message.chat.id, "Настройки единиц обновлены!")


@bot.message_handler(func=lambda msg: msg.text == "Мой город")
def my_city(message):
    uid = str(message.from_user.id)
    settings = get_settings()
    user_info = settings.get(uid, {"city": "Москва", "unit": "celsius"})

    res = fetch_weather(user_info["city"], user_info["unit"])
    bot.send_message(message.chat.id, res)


@bot.message_handler(func=lambda msg: msg.text == "Погода в городе")
def ask_city_name(message):
    msg = bot.send_message(message.chat.id, "Напиши название города:")
    bot.register_next_step_handler(msg, read_city_name)


def read_city_name(message):
    if message.content_type != "text":
        bot.send_message(message.chat.id, "Нужно ввести название города текстом.")
        return
    check_city(message)


@bot.message_handler(content_types=["text"])
def check_city(message):
    city = message.text.strip()
    uid = str(message.from_user.id)
    settings = get_settings()

    unit = "celsius"
    if uid in settings:
        unit = settings[uid]["unit"]

    res = fetch_weather(city, unit)
    if res is None:
        bot.send_message(message.chat.id, "Такой город не найден, попробуй еще раз.")
    else:
        settings[uid] = {"city": city, "unit": unit}
        set_settings(settings)
        bot.send_message(message.chat.id, res)


@bot.message_handler(content_types=["photo", "sticker", "voice", "document"])
def wrong_message(message):
    bot.send_message(message.chat.id, "Я умею работать только с текстом. Напиши город.")


bot.infinity_polling()
