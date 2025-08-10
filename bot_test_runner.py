import logging
import signal
import asyncio
from telegram import Update, Message, User, Chat, CallbackQuery
from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, ContextTypes
from database import init_db, init_test_data, get_conn
from handlers import test_reminders, start, handle_bonus_response, handle_privacy, handle_reminder_response, handle_final_choice
from admin import show_bookings, set_birthday_message, set_channel

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO
)
TOKEN = "7760558992:AAG8uSLEpHQQDA4TpNJSeVmy2crjQNxV7Bo"

async def simulate_booking(user_id, booking_data):
    app = ApplicationBuilder().token(TOKEN).build()
    context = ContextTypes.DEFAULT_TYPE(application=app)
    context.user_data = {
        'restaurant_id': booking_data.get('restaurant_id', 'default'),
        'hall': booking_data['hall'],
        'selected_date': booking_data['date'],
        'selected_time': booking_data['time'],
        'name': booking_data['name'],
        'phone': booking_data['phone'],
        'guests': booking_data['guests'],
        'preferences': booking_data['preferences'],
        'table_name': booking_data['table_name'],
        'language': 'ru'
    }
    user = User(id=int(user_id), first_name="Test", is_bot=False)
    chat = Chat(id=int(user_id), type="private")
    message = Message(message_id=1, date=None, chat=chat, from_user=user)
    query = CallbackQuery(id="1", from_user=user, chat_instance="123", message=message, data="confirm")
    update = Update(update_id=1, callback_query=query)
    with patch('telegram.CallbackQuery.answer', new=AsyncMock()):
        await handle_final_choice(update, context)
    logging.info(f"Бронирование для user_id={user_id} выполнено")

def setup_test_db(user_id, booking_count=1):
    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM bookings WHERE user_id = ?", (user_id,))
    cursor.execute("INSERT OR REPLACE INTO users (id, language, privacy_accepted) VALUES (?, ?, ?)", (user_id, 'ru', 1))
    cursor.execute("DELETE FROM clients WHERE user_id = ?", (user_id,))
    cursor.execute("INSERT OR REPLACE INTO restaurants (id, name, tariff, channel_id) VALUES (?, ?, ?, ?)",
                   ('test_premium', 'Test Premium', 'premium', '-4729492384'))
    conn.commit()
    conn.close()

def graceful_shutdown(signum, frame):
    logging.info("Получен сигнал завершения, останавливаем бот...")
    application.stop_running()
    exit(0)

if __name__ == "main":
    init_db()
    setup_test_db('7085299909', 1)
    application = ApplicationBuilder().token(TOKEN).build()
    application.add_handler(CommandHandler("test_reminders", test_reminders))
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("bookings", show_bookings))
    application.add_handler(CommandHandler("bonus", handle_bonus_response))
    application.add_handler(CommandHandler("set_birthday_message", set_birthday_message))
    application.add_handler(CommandHandler("set_channel", set_channel))
    application.add_handler(CallbackQueryHandler(handle_privacy, pattern='^privacy_yes$'))
    application.add_handler(CallbackQueryHandler(handle_reminder_response, pattern='^(confirm_reminder_|cancel_reminder_)'))
    async def debug_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
        logging.info(f"Получена команда: {update.message.text} от user_id={update.effective_user.id}")
        await update.message.reply_text(f"Получена команда: {update.message.text}")
    application.add_handler(CommandHandler("debug", debug_command))
    signal.signal(signal.SIGINT, graceful_shutdown)
    signal.signal(signal.SIGTERM, graceful_shutdown)
    booking_data = {
        'restaurant_id': 'test_premium',
        'hall': 'Караоке зал',
        'date': '2025-06-26',
        'time': '21:30',
        'name': 'Test User',
        'phone': '123456789',
        'guests': '4',
        'preferences': 'Нет пожеланий',
        'table_name': 'center'
    }
    asyncio.run(simulate_booking('7085299909', booking_data))
    application.run_polling()
