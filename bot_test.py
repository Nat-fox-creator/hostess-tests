import pytest
import sqlite3
import logging
logging.basicConfig(level=logging.DEBUG, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
from datetime import datetime
from telegram import Update, Message, Chat, User, CallbackQuery, Bot
from telegram.ext import Application, ContextTypes
from unittest.mock import AsyncMock, patch
from handlers import start, handle_bonus_response, handle_privacy, handle_reminder_response, send_birthday_greetings, ask_bonus
from admin import show_bookings, set_birthday_message
from locales import get_text
from database import get_conn

@pytest.fixture
def context():
    app = Application.builder().token("7760558992:AAG8uSLEpHQQDA4TpNJSeVmy2crjQNxV7Bo").build()    
    ctx = ContextTypes.DEFAULT_TYPE(application=app)
    ctx._user_data = {}  # Инициализация user_data
    return ctx

@pytest.mark.asyncio
async def test_start(context):
    update = Update(
        update_id=1,
        message=Message(
            message_id=1,
            chat=Chat(id=123, type="private"),
            from_user=User(id=7085299909, first_name="Test", is_bot=False),
            text="/start",
            date=datetime.now()
        )
    )
    context._user_data.update({"language": "ru"})
    with patch('telegram.Message.reply_text', new=AsyncMock()) as mocked_reply_text:
        await start(update, context)
        assert mocked_reply_text.call_count == 1
        assert get_text('welcome', 'ru') in mocked_reply_text.call_args[0][0]

@pytest.mark.asyncio
async def test_bookings(context):
    update = Update(
        update_id=1,
        message=Message(
            message_id=1,
            chat=Chat(id=123, type="private"),
            from_user=User(id=7085299909, first_name="Test", is_bot=False),
            text="/bookings",
            date=datetime.now()
        )
    )
    context._user_data.update({'language': 'ru', 'restaurant_id': 'default'})
    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute("INSERT OR REPLACE INTO users (id, language, privacy_accepted) VALUES (?, ?, ?)",
                   ("7085299909", "ru", 1))
    cursor.execute("INSERT OR REPLACE INTO bookings (user_id, hall, date, time, name, phone, guests, restaurant_id) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                   ("7085299909", "Main Hall", "2025-06-26", "18:00", "Test User", "1234567890", "4", "default"))
    conn.commit()
    conn.close()
    with patch('telegram.Message.reply_text', new=AsyncMock()) as mocked_reply_text:
        await show_bookings(update, context)
        assert mocked_reply_text.call_count >= 1
        assert "Main Hall" in mocked_reply_text.call_args[0][0]

@pytest.mark.asyncio
async def test_ask_bonus(context):
    user_id = "7085299909"
    update = Update(
        update_id=1,
        message=Message(
            message_id=1,
            chat=Chat(id=int(user_id), type="private"),
            from_user=User(id=int(user_id), first_name="Test", is_bot=False),
            text="/bonus",
            date=datetime.now()
        )
    )
    context._user_data.update({'language': 'ru'})
    with patch('telegram.Message.reply_text', new=AsyncMock()) as mocked_reply_text:
        await ask_bonus(update, context)
        assert mocked_reply_text.call_count == 1
        assert get_text('bonus_prompt', user_lang) in mocked_reply_text.call_args[0][0]

@pytest.mark.asyncio
async def test_handle_bonus_response_decline(context):
    user_id = "7085299909"
    user_lang = "ru"
    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute("INSERT OR REPLACE INTO users (id, language, privacy_accepted) VALUES (?, ?, ?)",
                   (user_id, user_lang, 1))
    cursor.execute("INSERT OR REPLACE INTO restaurants (id, name, channel_id) VALUES (?, ?, ?)",
                   ('default', 'Default Restaurant', '-4729492384'))
    conn.commit()
    conn.close()
    update = Update(
        update_id=1,
        message=Message(
            message_id=1,
            chat=Chat(id=int(user_id), type="private"),
            from_user=User(id=int(user_id), first_name="Test", is_bot=False),
            text=get_text('bonus_decline', lang=user_lang),
            date=datetime.now()
        )
    )
    context._user_data.update({"language": user_lang})
    with patch('telegram.Message.reply_text', new=AsyncMock()) as mocked_reply_text:
        with patch('telegram.Bot.send_message', new=AsyncMock()) as mocked_send_message:
            await handle_bonus_response(update, context)
            assert mocked_reply_text.call_count == 1
            assert mocked_send_message.call_count == 1

@pytest.mark.asyncio
async def test_handle_bonus_response_accept(context):
    user_id = "7085299909"
    user_lang = "ru"
    birth_date = "26.06.1990"
    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute("INSERT OR REPLACE INTO users (id, language, privacy_accepted) VALUES (?, ?, ?)",
                   (user_id, user_lang, 1))
    cursor.execute("INSERT OR REPLACE INTO restaurants (id, name, channel_id) VALUES (?, ?, ?)",
                   ('default', 'Default Restaurant', '-4729492384'))
    conn.commit()
    conn.close()
    update = Update(
        update_id=1,
        message=Message(
            message_id=1,
            chat=Chat(id=int(user_id), type="private"),
            from_user=User(id=int(user_id), first_name="Test", is_bot=False),
            text=birth_date,
            date=datetime.now()
        )
    )
    context._user_data.update({"language": user_lang})
    with patch('telegram.Message.reply_text', new=AsyncMock()) as mocked_reply_text:
        with patch('telegram.Bot.send_message', new=AsyncMock()) as mocked_send_message:
            await handle_bonus_response(update, context)
            assert mocked_reply_text.call_count == 1
            assert mocked_send_message.call_count >= 1

@pytest.mark.asyncio
async def test_set_birthday_message(context):
    update = Update(
        update_id=1,
        message=Message(
            message_id=1,
            chat=Chat(id=123, type="private"),
            from_user=User(id=7085299909, first_name="Test", is_bot=False),
            text="/set_birthday_message Happy Birthday!",
            date=datetime.now()
        )
    )
    context._user_data.update({"language": "ru"})
    with patch('telegram.Message.reply_text', new=AsyncMock()) as mocked_reply_text:
        await set_birthday_message(update, context)
        assert mocked_reply_text.call_count == 1

@pytest.mark.asyncio
async def test_handle_reminder_response(context):
    update = Update(
        update_id=1,
        callback_query=CallbackQuery(
            id="1",
            from_user=User(id=7085299909, first_name="Test", is_bot=False),
            chat_instance="123",
            data="confirm_reminder_123",
            message=Message(
                message_id=2,
                chat=Chat(id=123, type="private"),
                date=datetime.now(),
                _bot=Bot(token="7760558992:AAG8uSLEpHQQDA4TpNJSeVmy2crjQNxV7Bo")
            )
        )
    )
    context._user_data.update({'language': 'ru'})
    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute("INSERT OR REPLACE INTO bookings (id, user_id, hall, date, time, name, phone, guests, restaurant_id) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                   (123, "7085299909", "Main Hall", "2025-06-26", "18:00", "Test User", "1234567890", "4", "default"))
    conn.commit()
    conn.close()
    with patch('telegram.CallbackQuery.answer', new=AsyncMock()) as mocked_answer:
        with patch('telegram.Message.edit_text', new=AsyncMock()) as mocked_edit_text:
            await handle_reminder_response(update, context)
            assert mocked_edit_text.call_count == 1

@pytest.mark.asyncio
async def test_send_birthday_greetings(context):
    context._user_data.update({'language': 'ru'})
    conn = get_conn()
    cursor = conn.cursor()
    today = datetime.now().strftime('%d.%m')
    cursor.execute("INSERT OR REPLACE INTO clients (user_id, birth_date, bonus_opt_in) VALUES (?, ?, ?)",
                   ("7085299909", f"{today}.1990", 1))
    cursor.execute("INSERT OR REPLACE INTO users (id, language, privacy_accepted) VALUES (?, ?, ?)",
                   ("7085299909", "ru", 1))
    cursor.execute("INSERT OR REPLACE INTO settings (key, value) VALUES (?, ?)",
                   ("birthday_message", "Happy Birthday!"))
    conn.commit()
    conn.close()
    with patch('telegram.Bot.send_message', new=AsyncMock()) as mocked_send_message:
        await send_birthday_greetings(context)
        assert mocked_send_message.call_count == 1
        assert mocked_send_message.call_args[1]['chat_id'] == "7085299909"
        assert mocked_send_message.call_args[1]['text'] == "Happy Birthday! User"              

@pytest.mark.asyncio
async def test_privacy_yes(context):
    user_id = "7085299909"
    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute("INSERT OR REPLACE INTO users (id, language, privacy_accepted) VALUES (?, ?, ?)",
                   (user_id, 'ru', 0))
    cursor.execute("INSERT OR REPLACE INTO restaurants (id, name, channel_id) VALUES (?, ?, ?)",
                   ('default', 'Default Restaurant', '-4729492384'))
    conn.commit()
    conn.close()
    update = Update(
        update_id=1,
        callback_query=CallbackQuery(
            id="1",
            from_user=User(id=int(user_id), first_name="Test", is_bot=False),
            chat_instance="123",
            data="privacy_yes",
            message=Message(
                message_id=2,
                chat=Chat(id=int(user_id), type="private"),
                date=datetime.now(),
                _bot=Bot(token="7760558992:AAG8uSLEpHQQDA4TpNJSeVmy2crjQNxV7Bo")
            )
        )
    )
    context._user_data.update({'language': 'ru'})
    with patch('telegram.CallbackQuery.answer', new=AsyncMock()) as mocked_answer:
        with patch('telegram.Message.reply_text', new=AsyncMock()) as mocked_reply_text:
            await handle_privacy(update, context)
            assert mocked_reply_text.call_count == 1
