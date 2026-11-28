import os

from telegram import WebAppInfo
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import CallbackQueryHandler
from database import create_database, register_user, get_user

from dotenv import load_dotenv
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters
)

# Загружаем токен из .env
load_dotenv()
TOKEN = os.getenv("BOT_TOKEN")


# Команда /start
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user

    is_new_user = register_user(
        user.id,
        user.username,
        user.first_name,
        user.last_name
    )

    if is_new_user:
        await update.message.reply_text(
            f"Привет, {user.first_name}! 👋\n\n"
            "Твоя регистрация прошла успешно! 🎉"
        )
    else:
        await update.message.reply_text(
            f"С возвращением, {user.first_name}! 👋\n\n"
            "Ты уже зарегистрирован."
        )


# Команда /help
async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Доступные команды:\n"
        "/start — запустить бота\n"
        "/help — помощь"
    )

async def profile(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user

    user_data = get_user(user.id)

    if user_data is None:
        await update.message.reply_text(
            "Ты ещё не зарегистрирован. Отправь /start"
        )
        return

    user_id, username, first_name, last_name, registration_date = user_data

    username_text = f"@{username}" if username else "Не указан"
    last_name_text = last_name if last_name else "Не указана"

    await update.message.reply_text(
        "👤 ТВОЙ ПРОФИЛЬ\n\n"
        f"🆔 Telegram ID: {user_id}\n"
        f"👤 Имя: {first_name}\n"
        f"👥 Фамилия: {last_name_text}\n"
        f"📅 Дата регистрации: {registration_date}\n"
    )
# Ответ на обычные сообщения
async def echo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    message = update.message.text

    await update.message.reply_text(
        f"Ты написал: {message}"
    )
CATALOG = {
    "💪 Силовые": [
        ("Разборная гантель, 10 кг", 2990),
        ("Гиря, 8 кг", 2490),
        ("Утяжелители на лодыжки, пара", 990),
        ("Утяжелённый жилет", 3490),
        ("Сэндбэг с ручками, 10 кг", 2190),
        ("Складная силовая скамья", 5990),
    ],
    "🏃 Кардио": [
        ("Скоростная скакалка", 490),
        ("Степ-платформа", 1990),
        ("Мини-степпер", 4490),
        ("Фитнес-батут", 4990),
        ("Педальный мини-велотренажёр", 3990),
        ("Боксёрская груша на стойке", 6490),
    ],
    "🤸 С весом тела": [
        ("Дверной турник", 1690),
        ("Упоры для отжиманий, пара", 790),
        ("Ролик для пресса", 690),
        ("Подвесные тренировочные петли", 1890),
        ("Гимнастические кольца, пара", 1990),
        ("Скользящие диски для выпадов, пара", 490),
    ],
    "🧘 Йога и пилатес": [
        ("Нескользящий коврик", 1290),
        ("Пробковый блок для йоги", 590),
        ("Ремень для растяжки", 390),
        ("Кольцо для пилатеса", 890),
        ("Фитбол, 65 см", 1190),
        ("Валик для йоги", 1490),
    ],
    "🎯 Баланс и координация": [
        ("Балансировочная доска", 1990),
        ("Надувная балансировочная подушка", 890),
        ("Гимнастический обруч", 790),
        ("Координационная лестница", 690),
        ("Тренировочные конусы, 6 шт.", 390),
        ("Мяч для тренировки реакции", 350),
    ],
}


async def menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    web_app=WebAppInfo(url="https://cool-pastelito-1fc33b.netlify.app/#home")
    keyboard = [
        [InlineKeyboardButton(
            "🛍️ Магазин",
            web_app=WebAppInfo(url="https://cool-pastelito-1fc33b.netlify.app/#home")
        )],
        [InlineKeyboardButton("👤 Мой профиль", callback_data="profile")],
        [InlineKeyboardButton("⚙️ Настройки", callback_data="settings")],
        [InlineKeyboardButton("ℹ️ Помощь", callback_data="help")],
    ]
    await update.message.reply_text(
        "Выбери нужный раздел:",
        reply_markup=InlineKeyboardMarkup(keyboard),
    )


async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if query.data == "catalog":
        keyboard = []
        for category in CATALOG:
            button = InlineKeyboardButton(
                category,
                callback_data=f"section:{category}",
            )
            keyboard.append([button])

        await query.edit_message_text(
            "🛍️ Магазин для домашних тренировок\n\nВыбери раздел:",
            reply_markup=InlineKeyboardMarkup(keyboard),
        )

    elif query.data.startswith("section:"):
        category = query.data.removeprefix("section:")
        products = CATALOG.get(category)
        back_button = InlineKeyboardButton("⬅️ К разделам", callback_data="catalog")

        if products is None:
            text = "Этот раздел обновился. Выбери другой."
        else:
            lines = [category, ""]
            for name, price in products:
                lines.append(f"• {name} — {price} ₽")
            text = "\n".join(lines)

        await query.edit_message_text(
            text,
            reply_markup=InlineKeyboardMarkup([[back_button]]),
        )

    elif query.data == "profile":
        await query.edit_message_text("👤 Чтобы открыть свой профиль, отправь /profile.")

    elif query.data == "settings":
        await query.edit_message_text("⚙️ Здесь будут настройки!")

    elif query.data == "help":
        await query.edit_message_text(
            "ℹ️ /menu — открыть меню\n"
            "/profile — посмотреть профиль\n"
            "/start — зарегистрироваться"
        )
# Основная функция
def main():
    create_database()

    if not TOKEN:
        raise ValueError(
            "Не найден токен! Проверь файл .env"
        )

    app = Application.builder().token(TOKEN).build()

    # Подключаем команды
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("menu", menu))
    app.add_handler(CommandHandler("profile", profile))
    app.add_handler(CallbackQueryHandler(button_handler))
    

    # Подключаем обработку текста
    app.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, echo)
    )

    print("Бот успешно запущен!")

    # Запускаем бота
    app.run_polling()


if __name__ == "__main__":
    main()
