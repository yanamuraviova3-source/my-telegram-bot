import telebot
from telebot.types import ReplyKeyboardMarkup, KeyboardButton
from datetime import datetime, timedelta
import json
import random

# ====== ВАШ ТОКЕН ======
TOKEN = "8413026476:AAFWcfMpsLTjFzm1SykmYCmZVVIOnVLg_J0"
bot = telebot.TeleBot(TOKEN)

# ====== Данные пользователей ======
try:
    with open("users_data.json", "r", encoding="utf-8") as f:
        users_data = json.load(f)
except FileNotFoundError:
    users_data = {}

def save_users():
    with open("users_data.json", "w", encoding="utf-8") as f:
        json.dump(users_data, f, ensure_ascii=False, indent=2)

# ====== Проверка пробного периода ======
def has_access(user_id):
    user_id = str(user_id)
    user = users_data.get(user_id)
    if not user:
        return False

    now = datetime.now()

    # Проверка пробного периода
    trial_end_str = user.get('trial_end')
    if trial_end_str and now > datetime.fromisoformat(trial_end_str) and not user.get('subscribed', False):
        return False

    # Проверка платной подписки (каждые 30 дней)
    last_paid_str = user.get('last_paid')
    if last_paid_str and now > datetime.fromisoformat(last_paid_str) + timedelta(days=30):
        user['subscribed'] = False
        save_users()
        return False

    return True
# ====== Команда /start ======
@bot.message_handler(commands=['start'])
def start_registration(message):
    user_id = str(message.from_user.id)
    users_data[user_id] = {}
    bot.send_message(message.chat.id, "👋 Привет! Давай создадим твою анкету.\nКак тебя зовут?")
    bot.register_next_step_handler(message, get_name)

def get_name(message):
    user_id = str(message.from_user.id)
    users_data[user_id]['name'] = message.text
    bot.send_message(message.chat.id, "🎂 Сколько тебе лет?")
    bot.register_next_step_handler(message, get_age)

def get_age(message):
    user_id = str(message.from_user.id)
    users_data[user_id]['age'] = message.text
    markup = ReplyKeyboardMarkup(resize_keyboard=True)
    markup.row("🏙 Рышкановка", "🌳 Чеканы")
    markup.row("🌺 Ботаника", "🏘 Буюканы")
    markup.row("🚏 Старая почта", "🏛 Центр")
    bot.send_message(message.chat.id, "📍 Выбери свой район:", reply_markup=markup)
    bot.register_next_step_handler(message, get_district)

def get_district(message):
    user_id = str(message.from_user.id)
    users_data[user_id]['district'] = message.text
    markup = ReplyKeyboardMarkup(resize_keyboard=True)
    markup.row("🍺Втоптать пивка", "🎣На рыбалочку")
    markup.row("🍒🫦Интим", "🚴Спорт")
    bot.send_message(message.chat.id, "✨ Выбери свои интересы:", reply_markup=markup)
    bot.register_next_step_handler(message, get_interests)

def get_interests(message):
    user_id = str(message.from_user.id)
    if 'interests' not in users_data[user_id]:
        users_data[user_id]['interests'] = []
    if message.text not in ["✅ Готово"]:
        users_data[user_id]['interests'].append(message.text)
    markup = ReplyKeyboardMarkup(resize_keyboard=True)
    markup.row("🍺Втоптать пивка", "🎣На рыбалочку")
    markup.row("🍒🫦Интим", "🚴Спорт")
    markup.row("✅ Готово")
    bot.send_message(message.chat.id, "💫 Выбери ещё или нажми «✅ Готово»:", reply_markup=markup)
    bot.register_next_step_handler(message, get_interests_step)

def get_interests_step(message):
    if message.text == "✅ Готово":
        bot.send_message(message.chat.id, "📝 Напиши планы на сегодня:")
        bot.register_next_step_handler(message, get_daily_plans)
    else:
        get_interests(message)

def get_daily_plans(message):
    user_id = str(message.from_user.id)
    users_data[user_id]['daily_plan'] = message.text
    bot.send_message(message.chat.id, "📸 Отправь свою фотографию:")
    bot.register_next_step_handler(message, get_photo)

@bot.message_handler(content_types=['photo'])
def get_photo(message):
    user_id = str(message.from_user.id)
    if user_id not in users_data:
        return
    users_data[user_id]['photo'] = message.photo[-1].file_id
    users_data[user_id]['registration_time'] = datetime.now().isoformat()  # момент регистрации
    users_data[user_id]['trial_end'] = (datetime.now() + timedelta(hours=24)).isoformat()  # пробный период 24 часа
    users_data[user_id]['subscribed'] = False  # пока не оплачено
    users_data[user_id]['last_paid'] = None  # дата последней оплаты
    users_data[user_id]['blocked'] = False
    users_data[user_id]['likes'] = 0
    users_data[user_id]['dislikes'] = 0
    users_data[user_id]['username'] = message.from_user.username or "не указан"
    save_users()
    show_profile(message)

def show_profile(message):
    user_id = str(message.from_user.id)
    user = users_data[user_id]
    markup = ReplyKeyboardMarkup(resize_keyboard=True)
    markup.row("🏠 Домой", "🔍 Поиск", "💳 Оплатить")
    profile_text = (
        f"👤 {user['name']}, {user['age']} лет\n"
        f"📍 {user['district']}\n"
        f"📝 Планы на день: {user['daily_plan']}\n"
        f"💖 Интересы: {', '.join(user['interests'])}\n"
        f"⏰ Пробный период: 24 часа"
    )
    bot.send_photo(message.chat.id, user['photo'], caption=profile_text, reply_markup=markup)
    bot.send_message(message.chat.id, "🔗 Группа: https://t.me/+_28XfCHYxlkyNDE6\n🔗 Канал: https://t.me/+LSawrV7i0bswZTEy")

# ====== Поиск ======
@bot.message_handler(func=lambda message: message.text == "🔍 Поиск")
def search_profiles(message):
    user_id = str(message.from_user.id)

    # Проверяем доступ
    if not has_access(user_id):
        markup = ReplyKeyboardMarkup(resize_keyboard=True)
        markup.row("💳 Оплатить", "🏠 Домой")
        bot.send_message(
            message.chat.id,
            "⛔️ Доступ заблокирован! Пробный период закончился или подписка истекла.\n"
            "Чтобы продолжить — оплатите 50 лей.",
            reply_markup=markup
        )
        return

    user = users_data.get(user_id)
    if not user:
        bot.send_message(message.chat.id, "⚠️ Ошибка данных пользователя. Попробуйте /start")
        return

    # Список кандидатов
    candidates = [
        u for uid, u in users_data.items()
        if uid != user_id
        and not u.get('blocked', False)
        and (
            u.get('district') == user.get('district')
            or any(i in user.get('interests', []) for i in u.get('interests', []))
        )
    ]

    # Если никого не нашли
    if not candidates:
        markup = ReplyKeyboardMarkup(resize_keyboard=True)
        markup.row("🏠 Домой", "🔍 Поиск")
        bot.send_message(message.chat.id, "😕 Пока нет анкет поблизости.", reply_markup=markup)
        return

    # Если анкеты есть
    candidate = random.choice(candidates)
    show_candidate(message.chat.id, candidate)


    user = users_data[user_id]
    candidates = [
        u for uid, u in users_data.items()
        if uid != user_id and not u.get('blocked', False)
    ]

    if not candidates:
        bot.send_message(message.chat.id, "😕 Пока нет анкет поблизости.")
        return

    candidate = random.choice(candidates)
    show_candidate(message.chat.id, candidate)

def show_candidate(chat_id, candidate):
    markup = ReplyKeyboardMarkup(resize_keyboard=True)
    markup.row("🍻Бахнем", "🧊Не сегодня", "🏠 Домой")
    text = (
        f"👤 {candidate['name']}, {candidate['age']} лет\n"
        f"📍 {candidate['district']}\n"
        f"💖 Интересы: {', '.join(candidate['interests'])}\n"
        f"📝 Планы: {candidate['daily_plan']}\n"
        f"📌 @{candidate.get('username', 'не указан')}\n"
        f"👍 {candidate.get('likes', 0)} | 👎 {candidate.get('dislikes', 0)}"
    )
    bot.send_photo(chat_id, candidate['photo'], caption=text, reply_markup=markup)

@bot.message_handler(func=lambda message: message.text in ["👍 Нравится", "👎 Не нравится"])
def handle_reaction(message):
    bot.send_message(message.chat.id, "🔄 Поиск следующей анкеты...")
    search_profiles(message)

# ====== Домой ======
@bot.message_handler(func=lambda message: message.text == "🏠 Домой")
def home_menu(message):
    markup = ReplyKeyboardMarkup(resize_keyboard=True)
    markup.row("✏️ Заполнить анкету заново", "📝 Изменить планы на день")
    markup.row("🔍 Поиск", "💳 Оплатить")
    bot.send_message(message.chat.id, "🏡 Главное меню:", reply_markup=markup)

# ====== Изменить анкету ======
@bot.message_handler(func=lambda message: message.text == "✏️ Заполнить анкету заново")
def edit_profile(message):
    bot.send_message(message.chat.id, "🔄 Начинаем заново регистрацию!")
    start_registration(message)

# ====== Изменить планы ======
@bot.message_handler(func=lambda message: message.text == "📝 Изменить планы на день")
def change_plans(message):
    bot.send_message(message.chat.id, "📝 Напиши новые планы на сегодня:")
    bot.register_next_step_handler(message, save_new_plan)

def save_new_plan(message):
    user_id = str(message.from_user.id)
    users_data[user_id]['daily_plan'] = message.text
    save_users()
    bot.send_message(message.chat.id, "✅ Планы успешно обновлены!")

# ====== Оплата ======
@bot.message_handler(func=lambda message: message.text == "💳 Оплатить")
def payment_info(message):
    markup = ReplyKeyboardMarkup(resize_keyboard=True)
    markup.row("✅ Оплачено", "🏠 Домой")
    bot.send_message(
        message.chat.id,
        "💸 *Стоимость подписки — 50 лей / месяц*\n\n"
        "📱 Перевод на карту:\n💳 **5188 9403 1101 9517**\n"
        "После перевода нажми «✅ Оплачено».",
        parse_mode="Markdown",
        reply_markup=markup
    )

@bot.message_handler(func=lambda message: message.text == "✅ Оплачено")
def payment_done(message):
    user_id = str(message.from_user.id)
    users_data[user_id]['subscribed'] = True
    users_data[user_id]['last_paid'] = datetime.now().isoformat()
    save_users()
    bot.send_message(message.chat.id, "✅ Оплата подтверждена! Доступ восстановлен на 30 дней.")
    

def verify_payment(message):
    if message.content_type == 'photo':
        user_id = str(message.from_user.id)
        users_data[user_id]['blocked'] = False
        save_users()
        bot.send_message(message.chat.id, "✅ Оплата подтверждена! Доступ восстановлен 🙌")
    else:
        bot.send_message(message.chat.id, "⚠️ Отправь фото скриншота.")

# ====== Проверка окончания пробного периода ======
@bot.message_handler(func=lambda message: True)
def check_trial(message):
    user_id = str(message.from_user.id)
    if not has_access(user_id) and not users_data[user_id].get('blocked', False): # type: ignore
        users_data[user_id]['blocked'] = True    
        save_users()
    
        markup = ReplyKeyboardMarkup(resize_keyboard=True)
        markup.row("💳 Оплатить", "🏠 Домой")
    
        bot.send_message(
        message.chat.id,
            "⏰ Твой пробный период закончился или подписка просрочена!\n"
            "Чтобы продолжить — оплатите 50 лей.",
            reply_markup=markup
        )


bot.polling(none_stop=True)
   