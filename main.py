import os
import logging
from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters
)

TOKEN = os.getenv("BOT_TOKEN")
ALERT_CHAT_ID = os.getenv("ALERT_CHAT_ID")

logging.basicConfig(level=logging.INFO)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    await update.message.reply_text(
        f"Gift Monitor запущен!\n"
        f"Твой Chat ID: {chat_id}\n"
        f"Сохрани его для настройки уведомлений."
    )


async def handle_event(update: Update, context: ContextTypes.DEFAULT_TYPE):
    message = update.effective_message
    if not message or not ALERT_CHAT_ID:
        return

    username = (
        "@" + message.from_user.username
        if message.from_user and message.from_user.username
        else "Неизвестен"
    )

    gift = message.unique_gift
    upgrade = message.gift_upgrade_sent

    if gift:
        item = gift.gift
        details = (
            "🎁 Обнаружен коллекционный подарок!\n\n"
            f"Название: {item.name}\n"
            f"Модель: {item.model.name}\n"
            f"Символ: {item.symbol.name}\n"
            f"Фон: {item.backdrop.name}\n"
            f"Номер: #{item.number}\n"
            f"Событие: {gift.origin}"
        )
    elif upgrade:
        item = upgrade.gift
        details = (
            "⭐ Обнаружено улучшение подарка!\n\n"
            f"ID подарка: {item.id}\n"
            f"Эмодзи: {getattr(item.sticker, 'emoji', '—')}\n"
        )
    else:
        return

    chat = message.chat.title or str(message.chat.id)

    text = (
        f"{details}\n\n"
        f"👤 Пользователь: {username}\n"
        f"💬 Чат: {chat}\n"
        f"🕒 Время: {message.date}"
    )

    await context.bot.send_message(
        chat_id=int(ALERT_CHAT_ID),
        text=text
    )


def main():
    if not TOKEN:
        raise RuntimeError("BOT_TOKEN не задан")

    app = ApplicationBuilder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(
        MessageHandler(filters.ALL, handle_event),
        group=1
    )

    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
