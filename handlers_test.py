import pytest
from datetime import datetime
from telegram import Update, Message, Chat, User, Bot
from telegram.ext import Application, ContextTypes
from unittest.mock import AsyncMock, patch
from handlers import daily_bookings_report, show_general_360
from locales import get_text
from database import get_conn

@pytest.fixture
def context():
    app = Application.builder().token("7760558992:AAG8uSLEpHQQDA4TpNJSeVmy2crjQNxV7Bo").build()
    ctx = ContextTypes.DEFAULT_TYPE(application=app)
    ctx._user_data = {}  # Инициализация user_data
    return ctx

@pytest.mark.asyncio
async def test_daily_bookings_report(context):
    update = Update(
        update_id=1,
        message=Message(
            message_id=1,
            chat=Chat(id=123, type="private"),
            from_user=User(id=7085299909, first_name="Test", is_bot=False),
            text="/daily_bookings_report",
            date=datetime.now()
        )
    )
    context._user_data.update({'language': 'ru', 'restaurant_id': 'default'})
    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute("INSERT OR REPLACE INTO bookings (user_id, hall, date, time, name, phone, guests, restaurant_id) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                   ("7085299909", "Main Hall", datetime.now().strftime('%Y-%m-%d'), "18:00", "Test User", "1234567890", "4", "default"))
    conn.commit()
    conn.close()
    with patch('telegram.Message.reply_text', new=AsyncMock()) as mocked_reply_text:
        await daily_bookings_report(update, context)
        assert mocked_reply_text.call_count == 1
        assert "Отчёт за" in mocked_reply_text.call_args[0][0]

@pytest.mark.asyncio
async def test_show_general_360(context):
    update = Update(
        update_id=1,
        message=Message(
            message_id=1,
            chat=Chat(id=123, type="private"),
            from_user=User(id=7085299909, first_name="Test", is_bot=False),
            text="/show_general_360",
            date=datetime.now()
        )
    )
    context._user_data.update({'language': 'ru', 'restaurant_id': 'test_premium'})
    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute("INSERT OR REPLACE INTO restaurants (id, name, tariff, channel_id) VALUES (?, ?, ?, ?)",
                   ("test_premium", "Test Premium", "premium", "-4729492384"))
    conn.commit()
    conn.close()
    with patch('telegram.Message.reply_text', new=AsyncMock()) as mocked_reply_text:
        await show_general_360(update, context)
        assert mocked_reply_text.call_count == 1
        assert "360-тур для premium" in mocked_reply_text.call_args[0][0]

@pytest.mark.asyncio
async def test_reminders(context):
    context._user_data.update({'language': 'ru'})
    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute("INSERT OR REPLACE INTO users (id, language, privacy_accepted) VALUES (?, ?, ?)",
                   ("7085299909", "ru", 1))
    cursor.execute("INSERT OR REPLACE INTO restaurants (id, name, channel_id) VALUES (?, ?, ?)",
                   ("default", "Default Restaurant", "-4729492384"))
    cursor.execute("INSERT OR REPLACE INTO bookings (user_id, hall, date, time, name, phone, guests, restaurant_id) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                   ("7085299909", "Main Hall", datetime.now().strftime('%Y-%m-%d'), "18:00", "Test User", "1234567890", "4", "default"))
    conn.commit()
    conn.close()
    with patch('telegram.Bot.send_message', new=AsyncMock()) as mocked_send_message:
        await test_reminders(context)
        assert mocked_send_message.call_count >= 1
