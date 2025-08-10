# -*- coding: utf-8 -*-
import logging
from telegram import Update
from telegram.ext import CallbackContext
from telegram.ext import ContextTypes, CommandHandler
from database import get_all_bookings, get_daily_report, get_popular_tables, get_peak_hours
from locales import get_text
from database import get_conn
from datetime import datetime

# ID администратора или группы для проверки доступа (можно настроить)
ADMIN_CHAT_ID = "-4729492384"

async def set_channel(update: Update, context: CallbackContext):
    if not context.args:
        await update.message.reply_text("Укажите ID канала, например: /set_channel -1001234567890")
        return
    
    channel_id = context.args[0]
    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute("INSERT OR REPLACE INTO restaurants (id, channel_id) VALUES (1, ?)", (channel_id,))
    conn.commit()
    conn.close()
    
    await update.message.reply_text(f"Канал {channel_id} установлен для уведомлений.")

async def set_birthday_message(update: Update, context: CallbackContext):
    if not context.args:
        await update.message.reply_text("Укажите сообщение, например: /set_birthday_message С днём рождения!")
        return
    
    message = " ".join(context.args)
    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute("UPDATE restaurants SET birthday_message = ? WHERE id = 1", (message,))
    conn.commit()
    conn.close()
    
    await update.message.reply_text(f"Сообщение для бонусов установлено: {message}")

async def show_bookings(update: Update, context: CallbackContext):
    """Показывает все бронирования администратору."""
    chat_id = update.effective_chat.id
    if str(chat_id) != ADMIN_CHAT_ID:
        await update.message.reply_text("У вас нет доступа к этой команде.")
        return

    bookings = get_all_bookings()  # Получаем все бронирования из базы
    if not bookings:
        await update.message.reply_text("Нет активных бронирований.")
        return

    response = "Список бронирований:\n\n"
    for booking in bookings:
        response += (
            f"ID: {booking['id']}\n"
            f"Зал: {booking['hall']}\n"
            f"Дата: {booking['date']}\n"
            f"Время: {booking['time']}\n"
            f"Имя: {booking['name']}\n"
            f"Телефон: {booking['phone']}\n"
            f"Гостей: {booking['guests']}\n"
            f"Пожелания: {booking['preferences']}\n"
            "--------------------\n"
        )
    await update.message.reply_text(response)

async def daily_bookings_report(update: Update, context: ContextTypes):
    user_lang = context.user_data.get('language', 'ru')
    today = datetime.now().strftime('%d.%m.%Y')
    try:
        conn = get_conn()
        bookings = get_daily_report(today)
        report_text = get_text('daily_report', lang=user_lang).format(date=today, bookings=bookings)
        if update:  # Для ручного вызова
            await update.message.reply_text(report_text)
        cursor = conn.cursor()
        cursor.execute("SELECT channel_id FROM restaurants WHERE id = ?", ('default',))
        channel_id = cursor.fetchone()
        if channel_id:
            await context.bot.send_message(
                chat_id=channel_id[0],
                text=report_text
            )
            logging.info(f"Отчёт за {today} отправлен в канал {channel_id[0]}")
        else:
            logging.warning(f"Канал не найден для restaurant_id=default")
    except Exception as e:
        logging.error(f"Ошибка при создании отчёта: {e}")
        if update:
            await update.message.reply_text(get_text('system_error', lang=user_lang))
    finally:
        conn.close()

def register_handlers(app):
    app.add_handler(CommandHandler("daily_bookings_report", daily_bookings_report))
    app.add_handler(CommandHandler("show_bookings", show_bookings))
    app.add_handler(CommandHandler("set_channel", set_channel))
    app.add_handler(CommandHandler("set_birthday_message", set_birthday_message))

async def premium_analytics(update: Update, context: ContextTypes):
    user_lang = context.user_data.get('language', 'ru')
    today = datetime.now().strftime('%d.%m.%Y')
    tariff = get_restaurant_tariff(context.user_data.get('restaurant_id', 'default'))
    if tariff != 'premium':
        await update.message.reply_text(get_text('feature_unavailable', lang=user_lang))
        return
    tables = get_popular_tables(today)
    hours = get_peak_hours(today)
    text = get_text('popular_tables', lang=user_lang).format(date=today) + "\n"
    text += "\n".join([f"{t[0]}: {t[1]} бронирований" for t in tables])
    text += "\n" + get_text('peak_hours', lang=user_lang).format(date=today) + "\n"
    text += "\n".join([f"{h[0]}:00: {h[1]} бронирований" for h in hours])
    await update.message.reply_text(text)

# Закомментированная часть для презентации (чтобы не мешала)
"""
async def show_presentation(update: Update, context: CallbackContext):
    await update.message.reply_text("Добро пожаловать в презентацию бота!")
    # Здесь будет код для видео или текста презентации
"""
