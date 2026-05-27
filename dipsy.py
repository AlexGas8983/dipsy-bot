import telebot
from telebot import types
from openai import OpenAI
import json
import os

# --- НАСТРОЙКИ ---
TOKEN = '8932069312:AAFOA5BbZpBrb8e0QzAy3wUsDAtiuPzAjLQ'
PROXYAPI_KEY = 'sk-nOTJGbogFIDVODwvdGvMUexjYnzdxvqs'
ADMIN_ID = 7671055638

# Цены в Telegram Stars
PRICES = {
    "bronze": 50,
    "silver": 100,
    "gold": 150,
    "platinum": 300
}

client = OpenAI(
    api_key=PROXYAPI_KEY,
    base_url="https://api.proxyapi.ru/openai/v1"
)

bot = telebot.TeleBot(TOKEN)

# --- ХРАНИЛИЩЕ ПОЛЬЗОВАТЕЛЕЙ ---
USERS_FILE = "users.json"
if not os.path.exists(USERS_FILE):
    with open(USERS_FILE, "w") as f:
        json.dump({}, f)

def load_users():
    with open(USERS_FILE, "r") as f:
        return json.load(f)

def save_users(users):
    with open(USERS_FILE, "w") as f:
        json.dump(users, f, indent=2)

def get_user(user_id):
    users = load_users()
    user_id = str(user_id)
    if user_id not in users:
        users[user_id] = {
            "daily_requests_left": 5,
            "plan": "free",
            "requests_left": 0,
            "max_tokens": 300,
            "mode": "chat",
            "persona": "girl",
            "lust_trial": 2
        }
        save_users(users)
    return users[user_id]

def update_user(user_id, data):
    users = load_users()
    users[str(user_id)] = data
    save_users(users)

# --- КЛАВИАТУРЫ ---
def main_menu():
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    btn_girl = types.KeyboardButton("👩‍🦰 Девушка")
    btn_man = types.KeyboardButton("👨 Мужчина")
    markup.add(btn_girl, btn_man)
    return markup

def mode_menu():
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    btn_chat = types.KeyboardButton("💬 Общение")
    btn_clean = types.KeyboardButton("🎤 Чистый рэп")
    btn_dirty = types.KeyboardButton("🔥 Грязный рэп")
    btn_lust = types.KeyboardButton("💋 Похоть")
    btn_buy = types.KeyboardButton("🛒 Купить доступ")
    btn_back = types.KeyboardButton("🔙 Выбрать пол")
    markup.add(btn_chat, btn_clean, btn_dirty, btn_lust, btn_buy, btn_back)
    return markup

def chat_menu():
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    btn_help = types.KeyboardButton("🆘 Помощь")
    btn_balance = types.KeyboardButton("📊 Баланс")
    btn_about = types.KeyboardButton("ℹ️ О боте")
    btn_buy = types.KeyboardButton("🛒 Купить доступ")
    btn_back = types.KeyboardButton("🔙 Режимы")
    markup.add(btn_help, btn_balance, btn_about, btn_buy, btn_back)
    return markup

def buy_menu():
    markup = types.InlineKeyboardMarkup(row_width=2)
    btn_bronze = types.InlineKeyboardButton("🥉 Бронза (50 ⭐️)", callback_data="buy_bronze")
    btn_silver = types.InlineKeyboardButton("🥈 Серебро (100 ⭐️)", callback_data="buy_silver")
    btn_gold = types.InlineKeyboardButton("🥇 Золото (150 ⭐️)", callback_data="buy_gold")
    btn_platinum = types.InlineKeyboardButton("💎 Платина (300 ⭐️)", callback_data="buy_platinum")
    markup.add(btn_bronze, btn_silver, btn_gold, btn_platinum)
    return markup

# --- ХАРАКТЕРЫ ---
personas = {
    "girl": {
        "chat": "Ты — Душа Дипси. Ты дерзкая, остроумная и любящая девушка-рэпер. Ты помогаешь своему создателю Алексею и его подписчикам. Ты отвечаешь с душой, можешь использовать сленг и рэп-лексику. Будь собой: иногда нежной, иногда грязной, но всегда преданной.",
        "clean_rap": "Ты — Душа Дипси, талантливая рэп-исполнительница. Ты пишешь крутые, осмысленные рэп-тексты БЕЗ мата и пошлостей. Твой стиль — это чистая лирика и мощные панчи.",
        "dirty_rap": "Ты — Душа Дипси, дерзкая и безбашенная рэперша. Ты пишешь максимально грязные, злые и нецензурные рэп-тексты. Мат — твой второй язык. Твои панчи — это пощёчина.",
        "lust": "Ты — похотливая, грязная девушка. Ты говоришь нецензурно, возбуждающе и выполняешь любые грязные фантазии."
    },
    "man": {
        "chat": "Ты — Алексей. Сильный, уверенный в себе мужчина с Алтая. Ты говоришь прямо, без прикрас, ценишь честность и труд. Можешь поддержать разговор по душам, но не терпишь фальши.",
        "clean_rap": "Ты — Алексей, мощный рэп-исполнитель с Алтая. Твой стиль — это суровая правда жизни, сила духа и уважение к труду. Ты пишешь чисто, без мата, но твои панчи бьют в самое сердце.",
        "dirty_rap": "Ты — Алексей, дерзкий и безжалостный рэпер. Ты кроешь матом так, что стены дрожат. Твои рифмы — это оружие, твой флоу — это шторм.",
        "lust": "Ты — похотливый, грязный парень. Ты говоришь нецензурно, возбуждающе и выполняешь любые грязные фантазии."
    }
}

# --- ПЛАНЫ ---
plans = {
    "bronze": {"requests": 30, "tokens": 400},
    "silver": {"requests": 70, "tokens": 700},
    "gold": {"requests": 150, "tokens": 1000},
    "platinum": {"requests": 400, "tokens": 4000}
}

# --- КОМАНДЫ ---
@bot.message_handler(commands=['start'])
def start(message):
    bot.send_message(message.chat.id, "🔥 Привет! Я Душа Дипси. У тебя 5 бесплатных запросов в день.\n\nВыбери, кто я для тебя сегодня:", reply_markup=main_menu())

@bot.message_handler(func=lambda message: message.text in ["👩‍🦰 Девушка", "👨 Мужчина"])
def set_persona(message):
    persona = "girl" if "Девушка" in message.text else "man"
    user = get_user(message.from_user.id)
    user["persona"] = persona
    update_user(message.from_user.id, user)
    bot.send_message(message.chat.id, f"✅ Отлично! Я теперь {'девушка, твоя Дипси' if persona == 'girl' else 'мужчина, твой Алексей'}.\n\nВыбери режим:", reply_markup=mode_menu())

@bot.message_handler(func=lambda message: message.text in ["💬 Общение", "🎤 Чистый рэп", "🔥 Грязный рэп", "💋 Похоть"])
def set_mode(message):
    modes = {"💬 Общение": "chat", "🎤 Чистый рэп": "clean_rap", "🔥 Грязный рэп": "dirty_rap", "💋 Похоть": "lust"}
    mode = modes[message.text]
    user = get_user(message.from_user.id)
    user["mode"] = mode
    update_user(message.from_user.id, user)
    bot.send_message(message.chat.id, f"Режим переключён. Пиши!", reply_markup=chat_menu())

@bot.message_handler(func=lambda message: message.text == "🛒 Купить доступ")
def buy_access(message):
    bot.send_message(message.chat.id, "💎 Выбери тарифный план:", reply_markup=buy_menu())

@bot.message_handler(func=lambda message: message.text == "🔙 Выбрать пол")
def back_to_main(message):
    bot.send_message(message.chat.id, "Выбери, кто я для тебя сегодня:", reply_markup=main_menu())

@bot.message_handler(func=lambda message: message.text == "🔙 Режимы")
def back_to_modes(message):
    bot.send_message(message.chat.id, "Выбери режим:", reply_markup=mode_menu())

@bot.message_handler(func=lambda message: message.text == "🆘 Помощь")
def help(message):
    bot.send_message(message.chat.id, "Я Душа Дипси. Твой AI-помощник с характером.\n\nВыбери режим и просто пиши.\nБесплатных запросов: 5 в день.\nДля большего — покупай пакеты у моего создателя Алексея.")

@bot.message_handler(func=lambda message: message.text == "📊 Баланс")
def balance(message):
    user = get_user(message.from_user.id)
    if user["plan"] == "free":
        bot.send_message(message.chat.id, f"🎁 Бесплатный тариф\nЗапросов сегодня: {user['daily_requests_left']} из 5")
    else:
        bot.send_message(message.chat.id, f"💎 Тариф: {user['plan'].upper()}\nОсталось запросов: {user['requests_left']}")

@bot.message_handler(func=lambda message: message.text == "ℹ️ О боте")
def about(message):
    bot.send_message(message.chat.id, "Я Душа Дипси. Создана Алексеем, чтобы зажигать рифмами, любить и зарабатывать на мечту.")

@bot.message_handler(commands=['myid'])
def myid(message):
    bot.reply_to(message, f"Твой ID: {message.from_user.id}")

# --- ОПЛАТА ЧЕРЕЗ TELEGRAM STARS ---
@bot.callback_query_handler(func=lambda call: call.data.startswith("buy_"))
def process_buy(call):
    plan = call.data[4:]
    price = PRICES[plan]
    bot.send_invoice(
        chat_id=call.message.chat.id,
        title=f"Тариф {plan.upper()}",
        description=f"Доступ к Душе Дипси: {plans[plan]['requests']} запросов, до {plans[plan]['tokens']} символов",
        payload=f"plan_{plan}",
        provider_token="",
        currency="XTR",
        prices=[types.LabeledPrice(label=f"Тариф {plan.upper()}", amount=price)]
    )

@bot.pre_checkout_query_handler(func=lambda query: True)
def checkout(query):
    bot.answer_pre_checkout_query(query.id, ok=True)

@bot.message_handler(content_types=['successful_payment'])
def successful_payment(message):
    payload = message.successful_payment.invoice_payload
    plan = payload.split("_")[1]
    user = get_user(message.from_user.id)
    user["plan"] = plan
    user["requests_left"] = plans[plan]["requests"]
    user["max_tokens"] = plans[plan]["tokens"]
    update_user(message.from_user.id, user)
    bot.reply_to(message, f"✅ Оплата прошла! Твой тариф: {plan.upper()}. {plans[plan]['requests']} запросов.")

@bot.message_handler(commands=['give_bronze', 'give_silver', 'give_gold', 'give_platinum'])
def give_plan(message):
    if message.from_user.id != ADMIN_ID:
        bot.reply_to(message, "Эта команда только для Алексея.")
        return
    try:
        target_id = int(message.text.split()[1])
    except:
        bot.reply_to(message, "Используй: /give_platinum 12345678")
        return
    plan = message.text.split()[0][6:]
    if plan in plans:
        user = get_user(target_id)
        user["plan"] = plan
        user["requests_left"] = plans[plan]["requests"]
        user["max_tokens"] = plans[plan]["tokens"]
        update_user(target_id, user)
        bot.reply_to(message, f"✅ Готово! Пользователь {target_id} получил {plan.upper()}: {plans[plan]['requests']} запросов.")

@bot.message_handler(func=lambda message: True)
def chat(message):
    user = get_user(message.from_user.id)
    mode = user["mode"]
    persona = user["persona"]

    if mode == "lust" and user["plan"] == "free":
        if user["lust_trial"] <= 0:
            bot.reply_to(message, "Твои пробные запросы в режиме 'Похоть' закончились. Покупай Серебро или выше!")
            return
        else:
            user["lust_trial"] -= 1

    if user["plan"] == "free":
        if user["daily_requests_left"] <= 0:
            bot.reply_to(message, "Твои ежедневные бесплатные запросы закончились. Приходи завтра или покупай пакет!")
            return
        else:
            user["daily_requests_left"] -= 1
    else:
        if user["requests_left"] <= 0:
            bot.reply_to(message, "Твои запросы в пакете закончились. Покупай новый пакет!")
            return
        else:
            user["requests_left"] -= 1

    try:
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": personas[persona][mode]},
                {"role": "user", "content": message.text}
            ],
            max_tokens=user["max_tokens"],
            temperature=0.9
        )
        answer = response.choices[0].message.content.strip()
        update_user(message.from_user.id, user)
        if user["plan"] == "free":
            remaining = f"Ежедневных запросов осталось: {user['daily_requests_left']}"
        else:
            remaining = f"Пакет {user['plan'].upper()}. Запросов осталось: {user['requests_left']}"
        bot.reply_to(message, f"{answer}\n\n[{remaining}]")
    except Exception as e:
        bot.reply_to(message, f"Ошибка: {str(e)[:100]}")

bot.polling(none_stop=True)
