from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    ContextTypes,
    CallbackQueryHandler,
    MessageHandler,
    filters,
)

from config import token
from logic import game_manager


# ==========================================================
# /start
# ==========================================================

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user

    text = (
        f"Привет, {user.first_name}! 👋\n\n"
        "Я бот с мини-играми 🎮\n"
        "Напиши /play чтобы начать играть.\n"
        "Если захочешь выйти из игры — используй /cancel."
    )

    await update.message.reply_text(text)


# ==========================================================
# /help
# ==========================================================

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = (
        "🤖 Доступные команды:\n\n"
        "/start — перезапустить бота\n"
        "/play — выбрать игру\n"
        "/cancel — отменить текущую игру\n"
        "/help — помощь\n\n"
        "🎮 Доступные игры:\n"
        "• Угадай число\n"
        "• Правда или ложь\n"
        "• Математический челлендж"
    )

    await update.message.reply_text(text)


# ==========================================================
# /play
# ==========================================================

async def play(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("🎲 Угадай число", callback_data="guess")],
        [InlineKeyboardButton("❓ Правда или ложь", callback_data="truth")],
        [InlineKeyboardButton("⏳ Математический челлендж", callback_data="math")],
        [InlineKeyboardButton("❌ Крестики-нолики", callback_data="ttt")],
    ]

    reply_markup = InlineKeyboardMarkup(keyboard)

    await update.message.reply_text(
        "🎮 Выбери игру:",
        reply_markup=reply_markup
    )


# ==========================================================
# Обработка кнопок
# ==========================================================

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    user_id = query.from_user.id
    data = query.data

    # Запуск игры
    if data in ["guess", "truth", "math", "ttt"]:
        game_manager.cancel_game(user_id)
        result = game_manager.start_game(user_id, data)

        if isinstance(result, tuple):
            text, markup = result
            await query.edit_message_text(text, reply_markup=markup)
        else:
            await query.edit_message_text(result)
        return

    # Ход в крестики-нолики
    if data.startswith("ttt_"):
        index = int(data.split("_")[1])
        result = game_manager.handle_ttt_move(user_id, index)

        if result:
            text, markup = result
            await query.edit_message_text(text, reply_markup=markup)


# ==========================================================
# /cancel
# ==========================================================

async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    message = game_manager.cancel_game(user_id)
    await update.message.reply_text(message)


# ==========================================================
# Универсальный обработчик сообщений
# ==========================================================

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    text = update.message.text

    response = game_manager.handle_message(user_id, text)

    if response:
        await update.message.reply_text(response)


# ==========================================================
# MAIN
# ==========================================================

def main():
    app = ApplicationBuilder().token(token).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("play", play))
    app.add_handler(CommandHandler("cancel", cancel))

    app.add_handler(CallbackQueryHandler(button_handler))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    print("Бот запущен...")
    app.run_polling()


if __name__ == "__main__":
    main()