# -*- coding: utf-8 -*-
import logging
import json
import sqlite3
import logging
logging.basicConfig(level=logging.DEBUG, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
from telegram import Update, InlineKeyboardMarkup, InlineKeyboardButton, WebAppInfo, ReplyKeyboardMarkup, ReplyKeyboardRemove, Bot
from telegram.ext import CallbackContext, ConversationHandler, ContextTypes
from utils import (generate_calendar, generate_time_keyboard, generate_main_menu_button, generate_360_hall_buttons, 
                  generate_hall_buttons, confirmation_keyboard, generate_skip_keyboard, get_lang, convert_to_videonote,
                  VIDEO_PATH, PHOTO_360_LINKS, TABLE_360_LINKS, STARTERS_ID, MAIN_COURSE_ID, DRINKS_ID)
from locales import get_text, LANGUAGES, _
from tariffs import get_tariff_features
from telegram.helpers import escape_markdown
from datetime import datetime, timedelta
from database import get_conn, get_booking_count
from states import SELECT_HALL, DATE, TIME, NAME, PHONE, GUESTS, PREFERENCES, TABLE_SELECTION, CONFIRMATION, SHARE, BONUS

TARIFFS = {
    'basic': {'general_360': False},
    'premium': {'general_360': True}
}

def get_restaurant_tariff(restaurant_id):
    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute("SELECT tariff FROM restaurants WHERE id = ?", (restaurant_id,))
    result = cursor.fetchone()
    conn.close()
    return result[0] if result else 'basic'

# Объединённая функция для обработки выбора языка
async def set_language(update: Update, context: CallbackContext):
    chosen_language = None
    if update.callback_query:
        query = update.callback_query
        await query.answer()
        chosen_language = query.data.strip()
    elif update.message:
        chosen_language = update.message.text.strip()

    if chosen_language in ['ru', 'en', 'tr', 'de', 'ar', 'zh']:
        context.user_data['language'] = chosen_language
        user_id = str(update.effective_user.id)
        conn = get_conn()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT OR REPLACE INTO users (id, language, privacy_accepted, no_notifications)
            VALUES (?, ?, ?, ?)
        ''', (user_id, chosen_language, 0, 0))
        conn.commit()
        conn.close()
        return await start(update, context)
    else:
        await update.message.reply_text("Выберите язык / Choose a language")
        return 'SET_LANGUAGE'

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = str(update.effective_user.id)
    logging.debug(f"start: user_id={user_id}, user_data={context.user_data}")
    context.user_data.clear()  # Очистка user_data
    context.user_data.update({'language': 'ru'})  # Установка языка по умолчанию
    language_keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton("Русский", callback_data="ru"),
         InlineKeyboardButton("English", callback_data="en")],
        [InlineKeyboardButton("Türkçe", callback_data="tr"),
         InlineKeyboardButton("Deutsch", callback_data="de")],
        [InlineKeyboardButton("العربية", callback_data="ar"),
         InlineKeyboardButton("中文", callback_data="zh")]
    ])
    await update.effective_message.reply_text(
        "Выберите язык / Choose a language / Dil seçin / Wählen Sie eine Sprache / اختر اللغة / 选择语言",
        reply_markup=language_keyboard
    )
    return 'SET_LANGUAGE'

    user_lang = context.user_data.get('language', 'ru')
    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute("SELECT privacy_accepted FROM users WHERE id = ?", (user_id,))
    result = cursor.fetchone()
    privacy_accepted = result[0] if result else 0
    conn.close()

    if not privacy_accepted:
        keyboard = [[InlineKeyboardButton(get_text('accept', lang=user_lang), callback_data="privacy_yes")]]
        await update.effective_message.reply_text(
            get_text('privacy_policy_text', lang=user_lang),
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode='Markdown'
        )
        return 'PRIVACY'

    context.user_data.update({'restaurant_id': 'default'})  # Установка restaurant_id по умолчанию
    await send_main_menu(update, context)
    return ConversationHandler.END

async def send_reminders(context: CallbackContext):
    logging.debug("Запуск send_reminders")
    conn = get_conn()
    cursor = conn.cursor()
    
    try:
        current_date = datetime.now().strftime('%d.%m.%Y')
        current_time = datetime.now().strftime('%H:%M')
        cursor.execute("""
            SELECT user_id, hall, date, time, name, phone, guests, table_name
            FROM bookings
            WHERE date = ? AND time > ?
        """, (current_date, current_time))
        bookings = cursor.fetchall()
        
        for booking in bookings:
            user_id, hall, date, time, name, phone, guests, table_name = booking
            cursor.execute("SELECT language, no_notifications FROM users WHERE id = ?", (user_id,))
            user_data = cursor.fetchone()
            user_lang = user_data[0] if user_data else 'ru'
            no_notifications = user_data[1] if user_data else 0
            
            if no_notifications:
                logging.debug(f"Уведомления отключены для user_id={user_id}")
                continue
                
            reminder_text = get_text('booking_details', lang=user_lang).format(
                hall=hall, date=date, time=time, table_name=table_name,
                name=name, phone=phone, guests=guests, preferences=""
            )
            keyboard = [
                [
                    InlineKeyboardButton(get_text('confirm_booking', lang=user_lang), callback_data=f'confirm_reminder_{user_id}'),
                    InlineKeyboardButton(get_text('cancel_booking', lang=user_lang), callback_data=f'cancel_reminder_{user_id}')
                ]
            ]
            try:
                await context.bot.send_message(
                    chat_id=user_id,
                    text=reminder_text,
                    reply_markup=InlineKeyboardMarkup(keyboard)
                )
                logging.info(f"Напоминание отправлено: user_id={user_id}, lang={user_lang}, date={date}, time={time}")
            except Exception as e:
                logging.error(f"Ошибка отправки напоминания user_id={user_id}: {str(e)}")
                
    except Exception as e:
        logging.error(f"Ошибка в send_reminders: {str(e)}")
    finally:
        conn.close()

async def handle_reminder_response(update: Update, context: CallbackContext):
    query = update.callback_query
    await query.answer()
    user_id = str(query.from_user.id)
    context.user_data.clear()
    context.user_data.update({'language': 'ru'})
    logging.debug(f"Обработка ответа на напоминание: user_id={user_id}, data={query.data}")
    conn = get_conn()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT language, booking_count FROM users WHERE id = ?", (user_id,))
        result = cursor.fetchone()
        user_lang, booking_count = result if result else ('en', 0)
        cursor.execute("SELECT bonus_opt_in FROM clients WHERE user_id = ?", (user_id,))
        result = cursor.fetchone()
        bonus_opt_in = result[0] if result else None
        if query.data.startswith('confirm_reminder_'):
            await query.message.edit_text(get_text('reminder_confirmed', lang=user_lang), reply_markup=None)
            logging.info(f"Бронь подтверждена: user_id={user_id}")
            cursor.execute("SELECT channel_id FROM restaurants WHERE id = ?", ('default',))
            result = cursor.fetchone()
            channel_id = result[0] if result else '-4729492384'
            await context.bot.send_message(
                chat_id=channel_id,
                text=f"Пользователь {user_id} подтвердил бронирование: {query.data.split('_')[-2]} {query.data.split('_')[-1]}"
            )
            logging.info(f"Уведомление админа отправлено: channel_id={channel_id}")
            if booking_count == 2 and bonus_opt_in is None:
                await context.bot.send_message(
                    chat_id=user_id,
                    text=get_text('bonus_prompt', lang=user_lang)
                )
                logging.info(f"Сообщение о бонусах отправлено: user_id={user_id}")
        elif query.data.startswith('cancel_reminder_'):
            cursor.execute("SELECT date, time FROM bookings WHERE user_id = ? LIMIT 1", (user_id,))
            booking = cursor.fetchone()
            if booking:
                date, time = booking
                cursor.execute("DELETE FROM bookings WHERE user_id = ? AND date = ? AND time = ?", (user_id, date, time))
                conn.commit()
                await query.message.edit_text(get_text('reminder_cancelled', lang=user_lang), reply_markup=None)
                logging.info(f"Бронь отменена: user_id={user_id}, date={date}, time={time}")
                cursor.execute("SELECT channel_id FROM restaurants WHERE id = ?", ('default',))
                result = cursor.fetchone()
                channel_id = result[0] if result else '-4729492384'
                await context.bot.send_message(
                    chat_id=channel_id,
                    text=f"Пользователь {user_id} отменил бронирование: {date} {time}"
                )
                logging.info(f"Уведомление админа отправлено: channel_id={channel_id}")
            else:
                await query.message.edit_text(get_text('data_error', lang=user_lang), reply_markup=None)
                logging.warning(f"Бронь не найдена для отмены: user_id={user_id}")
    except Exception as e:
        logging.error(f"Ошибка в handle_reminder_response: user_id={user_id}, error={str(e)}")
        await query.message.edit_text(get_text('system_error', lang=user_lang), reply_markup=None)
    finally:
        conn.close()

async def handle_privacy(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = str(query.from_user.id)
    context.user_data.clear()
    context.user_data.update({'language': 'ru'})
    lang = context.user_data.get('language', 'ru')
    if query.data == 'privacy_yes':
        conn = get_conn()
        cursor = conn.cursor()
        cursor.execute("UPDATE users SET privacy_accepted = 1 WHERE id = ?", (user_id,))
        conn.commit()
        conn.close()
        context.user_data.update({'restaurant_id': 'default'})
        await query.message.reply_text(get_text('privacy_accepted', lang=lang))
        await send_main_menu(update, context)
        return ConversationHandler.END
    return 'PRIVACY'

async def ask_bonus(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.clear()
    context.user_data.update({'language': 'ru'})
    user_lang = context.user_data.get('language', 'ru')
    await update.message.reply_text(get_text('bonus_prompt', lang=user_lang))
    return BONUS

async def handle_bonus_response(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = str(update.effective_user.id)
    context.user_data.clear()
    context.user_data.update({'language': 'ru'})
    user_lang = context.user_data.get('language', 'ru')
    text = update.message.text
    if text == get_text('bonus_decline', lang=user_lang):
        await update.message.reply_text(get_text('bonus_declined', lang=user_lang))
        conn = get_conn()
        cursor = conn.cursor()
        cursor.execute("UPDATE users SET bonus_opt_in = 0 WHERE id = ?", (user_id,))
        conn.commit()
        conn.close()
        return ConversationHandler.END
    else:
        try:
            birth_date = datetime.strptime(text, '%d.%m.%Y').strftime('%d.%m.%Y')
            conn = get_conn()
            cursor = conn.cursor()
            cursor.execute("UPDATE users SET birth_date = ?, bonus_opt_in = 1 WHERE id = ?", (birth_date, user_id))
            conn.commit()
            conn.close()
            await update.message.reply_text(get_text('bonus_accepted', lang=user_lang))
            await context.bot.send_message(chat_id='-4729492384', text=f"User {user_id} set birth date: {birth_date}")
            return ConversationHandler.END
        except ValueError:
            await update.message.reply_text(get_text('invalid_date', lang=user_lang))
            return BONUS

async def send_birthday_greetings(context: ContextTypes.DEFAULT_TYPE):
    logging.debug("Запуск send_birthday_greetings")
    conn = get_conn()
    cursor = conn.cursor()
    try:
        current_date = datetime.now().strftime('%d.%m')
        cursor.execute("""
            SELECT c.user_id, c.birth_date, u.language
            FROM clients c
            JOIN users u ON c.user_id = u.id
        """)
        for client in cursor.fetchall():
            user_id, birth_date, user_lang = client
            try:
                birth_day_month = birth_date.split('.')[:2]
                if len(birth_day_month) == 2 and '.'.join(birth_day_month) == current_date:
                    cursor.execute("SELECT value FROM settings WHERE key = 'birthday_message'")
                    birthday_message = cursor.fetchone()
                    message = birthday_message[0] if birthday_message else "Happy Birthday!"
                    await context.bot.send_message(
                        chat_id=user_id,
                        text=f"{message} User",
                        reply_markup=ReplyKeyboardMarkup(
                            [[get_text('main_menu', lang=user_lang)]],
                            resize_keyboard=True
                        )
                    )
                    logging.info(f"Поздравление отправлено: user_id={user_id}, lang={user_lang}")
            except:
                continue
    except Exception as e:
        logging.error(f"Ошибка в send_birthday_greetings: {str(e)}")
    finally:
        conn.close()

async def daily_bookings_report(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.clear()
    context.user_data.update({'language': 'ru', 'restaurant_id': 'default'})
    user_lang = context.user_data.get('language', 'ru')
    context.user_data.update({'restaurant_id': 'default'})  # Установка restaurant_id по умолчанию
    conn = get_conn()
    cursor = conn.cursor()
    today = datetime.now().strftime('%Y-%m-%d')
    cursor.execute("SELECT hall, time, name, guests FROM bookings WHERE date = ? AND restaurant_id = ?",
                   (today, context.user_data['restaurant_id']))
    bookings = cursor.fetchall()
    if not bookings:
        await update.message.reply_text(get_text('no_bookings', lang=user_lang))
        return
    report = f"Отчёт за {today}:\n"
    for booking in bookings:
        report += f"{booking[0]} в {booking[1]}, {booking[2]}, {booking[3]} гостей\n"
    await update.message.reply_text(report)
    conn.close()

async def show_general_360(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.clear()
    context.user_data.update({'restaurant_id': 'test_premium', 'language': 'ru'})  # Установка значений по умолчанию
    tariff = get_restaurant_tariff(context.user_data['restaurant_id'])
    if not TARIFFS[tariff]['general_360']:
        await update.message.reply_text(get_text('feature_unavailable', lang=context.user_data['language']))
        return
    await update.message.reply_text("360-тур для premium")

async def premium_analytics(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.clear()
    context.user_data.update({'language': 'ru', 'restaurant_id': 'test_premium'})
    user_lang = context.user_data.get('language', 'ru')
    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM bookings WHERE restaurant_id = 'test_premium'")
    count = cursor.fetchone()[0]
    await update.message.reply_text(f"Аналитика: {count} бронирований для test_premium")
    conn.close()

async def error_handler(update: Update, context: CallbackContext):
    logging.error(f"Произошла ошибка: {context.error}")
    user_lang = 'ru'  # Язык по умолчанию
    if update and hasattr(context, 'user_data') and context.user_data is not None:
        user_lang = context.user_data.get('language', 'ru')
    if update:
        await update.effective_message.reply_text(get_text('system_error', lang=user_lang))

async def test_reminders(context: ContextTypes.DEFAULT_TYPE):
    context.user_data.clear()
    context.user_data.update({'language': 'ru'})
    user_lang = context.user_data.get('language', 'ru')
    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute("SELECT user_id, hall, time, name, guests FROM bookings WHERE date = ? AND restaurant_id = ?",
                   (datetime.now().strftime('%Y-%m-%d'), 'default'))
    bookings = cursor.fetchall()
    conn.close()
    if not bookings:
        return
    for booking in bookings:
        await context.bot.send_message(
            chat_id=booking['user_id'],
            text=f"Напоминание: {booking['hall']} в {booking['time']}, {booking['name']}, {booking['guests']} гостей"
        )

async def send_main_menu(update: Update, context: CallbackContext):
    user_lang = context.user_data.get('language', 'ru')
    welcome_message = get_text('welcome', lang=user_lang)
    logging.debug(f"send_main_menu: Начало отправки меню для user_id={update.effective_user.id}, lang={user_lang}")

#    try:
#        # Путь к исходному видео
#        input_video_path = VIDEO_PATH

        # Конвертация видео
#        converted_video_path = convert_to_videonote(input_video_path)
#        if not converted_video_path:
#            logging.error("Не удалось сконвертировать видео")
#            return

        # Отправка как VideoNote (кружок)
#        with open(converted_video_path, 'rb') as video_file:
            # Using the context.bot.send_video_note method
#            await context.bot.send_video_note(
#                chat_id=update.effective_chat.id,
#                video_note=video_file
#        )
#    except Exception as e:
#        logging.error(f"Ошибка отправки видео: {e}")

    main_menu = ReplyKeyboardMarkup(
        [
            [InlineKeyboardButton(get_text('book_table', lang=user_lang), callback_data="book_hall_hall1")],
            [get_text('menu', lang=user_lang), get_text('tour_360', lang=user_lang)],
            [get_text('about_us', lang=user_lang), get_text('main_menu', lang=user_lang)]
        ],
        resize_keyboard=True,
        one_time_keyboard=False
    )
    await context.bot.send_message(
        chat_id=update.effective_chat.id,
        text=get_text('help', lang=user_lang),
        reply_markup=main_menu
    )
    logging.debug(f"send_main_menu: Меню успешно отправлено для user_id={update.effective_user.id}")

# Функция отображения главного меню
async def show_menu(update: Update, context: CallbackContext):
    """Отправляет категории меню с возможностью выбора."""
    user_language = context.user_data.get('language', 'ru')  # Получение текущего языка пользователя

    keyboard = ReplyKeyboardMarkup([
        [LANGUAGES[user_language]['starters'], LANGUAGES[user_language]['main_courses']],
        [LANGUAGES[user_language]['drinks']],
        [LANGUAGES[user_language]['main_menu']]
    ], resize_keyboard=True)

    await update.message.reply_text(LANGUAGES[user_language]['menu_categories'], reply_markup=keyboard)

# Функция для показа конкретного раздела меню
async def send_menu_section(update: Update, context: CallbackContext):
    """Отправляет изображение меню по выбранной категории с учётом выбранного языка."""
    user_language = context.user_data.get('language', 'ru')  # Получаем текущий язык пользователя
    text = update.message.text  # Определяем, какую кнопку нажал пользователь

    # Определяем ID файла на основе выбранного языка
    if text in [LANGUAGES[user_language]['starters'], 'Закуски']:
        photo_id = STARTERS_ID
    elif text in [LANGUAGES[user_language]['main_courses'], 'Основное меню']:
        photo_id = MAIN_COURSE_ID
    elif text in [LANGUAGES[user_language]['drinks'], 'Напитки']:
        photo_id = DRINKS_ID
    else:
        return  # Если кнопка не связана с меню, игнорируем

    # Отправляем фото и клавиатуру с кнопкой "Меню"
    menu_button = ReplyKeyboardMarkup([[LANGUAGES[user_language]['menu']]], resize_keyboard=True)
    await update.message.reply_photo(photo=photo_id, reply_markup=menu_button)

# Раздел "О нас"
async def about_us(update: Update, context: CallbackContext):
    user_language = get_lang(context)
    message_text = update.message.text.strip().lower()  # Удаляем лишние пробелы и приводим к нижнему регистру

    if message_text not in [get_text(key='about_us', lang=user_language).lower()]:
        return  # Игнорируем неверный текст

    about_menu = ReplyKeyboardMarkup(
        [
            [get_text(key='restaurant_info', lang=user_language)],
            [get_text(key='leave_feedback', lang=user_language)],
            [get_text(key='contact_restaurant', lang=user_language)],
            [get_text(key='view_privacy_policy', lang=user_language)],
            [get_text(key='main_menu', lang=user_language)]
        ],
        resize_keyboard=True
    )
    await update.message.reply_text(
        get_text(key='choose_interest', lang=user_language),
        reply_markup=about_menu
    )

# Краткая информация
async def restaurant_info(update: Update, context: CallbackContext):
    user_language = get_lang(context)
    if update.message.text != get_text(key='restaurant_info', lang=user_language):
        return
    await update.message.reply_text(
        get_text(key='restaurant_info_text', lang=user_language)  # Текст о ресторане
    )

# Оставить отзыв
async def feedback(update: Update, context: CallbackContext):
    user_language = get_lang(context)
    if update.message.text != get_text(key='leave_feedback', lang=user_language):
        return
    await update.message.reply_text(
        get_text(key='write_feedback', lang=user_language)  # Напишите ваш отзыв или пожелание
    )

# Связаться с рестораном
async def contact_hostess(update: Update, context: CallbackContext):
    user_language = get_lang(context)
    if update.message.text != get_text(key='contact_restaurant', lang=user_language):
        return
    await update.message.reply_text(
        get_text(key='contact_info', lang=user_language)  # Администратор: +7 (999) 123-45-67
    )

# Политика конфиденциальности
async def privacy_policy(update: Update, context: CallbackContext):
    user_language = get_lang(context)
    if update.message.text != get_text(key='view_privacy_policy', lang=user_language):  # Новый ключ
        return

    main_menu_button = ReplyKeyboardMarkup(
        [[get_text(key='main_menu', lang=user_language)]],
        resize_keyboard=True
    )

    try:
        # Отправляем текстовое сообщение со ссылкой вместо фото
        await update.message.reply_text(
            get_text(key='privacy_policy_text', lang=user_language),  # Текст со ссылкой на Google Drive
            reply_markup=main_menu_button,
            parse_mode='Markdown'  # Для корректного отображения ссылки
        )
    except Exception as e:
        logging.error(f"Ошибка при отправке сообщения: {e}")
        await update.message.reply_text(
            get_text(key='privacy_policy_error', lang=user_language),
            reply_markup=main_menu_button
        )

# Шаг 1: Выбор зала
async def ask_hall(update: Update, context: CallbackContext):
    # Очистка только данных бронирования, сохраняем язык
    booking_keys = ['hall', 'selected_date', 'selected_time', 'name', 'phone', 'guests', 'preferences', 'table_name']
    for key in booking_keys:
        context.user_data.pop(key, None)

    # Задаем restaurant_id по умолчанию
    context.user_data['restaurant_id'] = 'default'  

    # Получаем текущий язык пользователя
    user_lang = get_lang(context)
    logging.debug(f"Текущий язык: {user_lang}")
    logging.debug(f"Данные пользователя: {context.user_data}")
    logging.debug(f"Начало бронирования. Шаг: SELECT_HALL")

    # Проверка, выбран ли язык
    if 'language' not in context.user_data:
        await update.message.reply_text("Выберите язык / Choose a language")
        return 'SET_LANGUAGE'

    # Отправка сообщения с выбором зала
    await update.message.reply_text(
        get_text(key='select_hall', lang=user_lang),  # Локализованный текст "Выберите зал:"
        reply_markup=generate_hall_buttons(user_lang)  # Локализованные кнопки
    )
    return SELECT_HALL

# Обработка выбора зала и 360° тура
async def handle_hall_selection(update: Update, context: CallbackContext):
    user_lang = get_lang(context)  # Получаем текущий язык пользователя
    logging.debug(f"Язык в handle_hall_selection: {user_lang}")
    logging.debug(f"Данные пользователя: {context.user_data}")
    query = update.callback_query
    await query.answer()

    if query.data == "go_main":
        return await go_to_main(update, context)

    if "_" in query.data:
        action, hall = query.data.split("_", 1)

        if action == "hall":
            # Используем get_text для получения локализованного названия зала
            hall_key = {
                "1": "hall_1",
                "2": "hall_2",
                "karaoke": "karaoke_hall",
                "hookah": "hookah_lounge"
            }.get(hall, hall)  # Если зал не найден, возвращаем hall как есть
            hall_name = get_text(key=hall_key, lang=user_lang)
            context.user_data["hall"] = hall_name

            logging.debug(f"Выбран зал: {hall}, язык: {user_lang}")  # Логирование
            await query.message.delete()

            # Генерация календаря
            keyboard = generate_calendar(datetime.now().year, datetime.now().month, lang=user_lang)

            # Отправка сообщения с указанием chat_id
            chat_id = update.effective_chat.id  # Получаем chat_id
            await context.bot.send_message(
                chat_id=chat_id,  # Добавляем chat_id
                text=get_text(key='hall_selected', lang=user_lang).format(hall=context.user_data['hall']),  # Локализованный текст "Вы выбрали: {hall}"
                reply_markup=keyboard
            )
            return DATE

    await go_to_main(update, context)
    return ConversationHandler.END

# Обработка возврата к выбору зала
async def back_to_halls(update: Update, context: CallbackContext):
    query = update.callback_query
    await query.answer()

    # Удаляем сообщение с 360° туром
    await query.message.delete()

    # Возвращаем пользователя к выбору зала
    await ask_hall(update, context)
    return SELECT_HALL

# Выбор даты
async def handle_calendar_callback(update: Update, context: CallbackContext):
    query = update.callback_query
    await query.answer()  # Подтверждаем получение callback-запроса
    data = query.data
    user_lang = get_lang(context)  # Получаем текущий язык пользователя

    if data.startswith("DAY-"):
        # Обработка выбора конкретного дня
        parts = data.split("-")
        if len(parts) == 4:  # Убедимся, что есть день, месяц и год
            day, month, year = parts[1], parts[2], parts[3]
            selected_date = f"{day}.{month}.{year}"  # Форматирование в DD.MM.YYYY
            context.user_data['selected_date'] = selected_date
        else:
            context.user_data['selected_date'] = get_text(key='date_not_specified', lang=user_lang)  # Локализованный текст "Не указана"

        # Переход к выбору времени
        await query.message.edit_text(
            get_text(key='select_time', lang=user_lang),  # Локализованный текст "Теперь выберите время:"
            reply_markup=generate_time_keyboard()
        )
        return TIME

    elif data.startswith("NEXT-") or data.startswith("PREV-"):
        # Обработка переключения месяцев
        if data.startswith("NEXT-"):
            _, year, month = data.split("-")
            new_year, new_month = int(year), int(month) + 1
            if new_month > 12:
                new_year += 1
                new_month = 1
        elif data.startswith("PREV-"):
            _, year, month = data.split("-")
            new_year, new_month = int(year), int(month) - 1
            if new_month < 1:
                new_year -= 1
                new_month = 12

        # Генерация нового календаря
        keyboard = generate_calendar(new_year, new_month, lang=user_lang)
        await query.message.edit_text(
            get_text(key='select_date', lang=user_lang),  # Локализованный текст "Выберите дату:"
            reply_markup=keyboard
        )
        return DATE

    elif data == "go_main":
        # Возврат в главное меню
        return await go_to_main(update, context)

    # Если данные некорректны, игнорируем запрос
    return ConversationHandler.END

# Обработчик переключение месяцев
async def handle_month_navigation(update: Update, context: CallbackContext):
    query = update.callback_query
    await query.answer()
    data = query.data
    user_lang = get_lang(context)  # Получаем текущий язык пользователя

    if data.startswith("NEXT-"):
        _, year, month = data.split("-")
        new_year, new_month = int(year), int(month) + 1
        if new_month > 12:
            new_year += 1
            new_month = 1
    elif data.startswith("PREV-"):
        _, year, month = data.split("-")
        new_year, new_month = int(year), int(month) - 1
        if new_month < 1:
            new_year -= 1
            new_month = 12
    else:
        return

    # Генерируем новый календарь
    keyboard = generate_calendar(new_year, new_month, lang=user_lang)
    await query.message.edit_text(
        get_text(key='select_date', lang=user_lang),  # Локализованный текст "Выберите дату:"
        reply_markup=keyboard
    )

# Выбор времени
async def handle_time_selection(update: Update, context: CallbackContext):
    query = update.callback_query
    data = query.data
    user_lang = get_lang(context)  # Получаем текущий язык пользователя

    selected_time = data.split("-")[1]
    context.user_data['selected_time'] = selected_time

    # Удаляем предыдущее сообщение
    await query.message.delete()

#    try:
#        # Отправляем видео-кружок
#        input_video_path = VIDEO_PATH
#        converted_video_path = convert_to_videonote(input_video_path)
#
#        if converted_video_path:
#            with open(converted_video_path, 'rb') as video_file:
#                await context.bot.send_video_note(
#                    chat_id=query.message.chat_id,
#                    video_note=video_file
#                )
#    except Exception as e:
#        logging.error(f"Ошибка при отправке видео-кружка: {str(e)}")

    # Отправляем сообщение без кнопки "Главное меню"
    await query.message.chat.send_message(
        get_text(key='enter_name', lang=user_lang)  # Локализованный текст "Введите ваше имя:"
    )
    return NAME

# Шаг NAME: Сохраняем имя и переходим к запросу телефона
async def ask_name(update: Update, context: CallbackContext):
    context.user_data["name"] = update.message.text.strip()  # Сохраняем имя
    logging.debug(f"Пользователь ввел имя: {update.message.text}")
    return await ask_phone(update, context)  # Переходим к запросу телефона

# Шаг PHONE: Запрашиваем телефон
async def ask_phone(update: Update, context: CallbackContext):
    user_lang = get_lang(context)
    context.user_data['current_state'] = 'PHONE'  # Устанавливаем состояние
    logging.info(f"Шаг PHONE для пользователя {update.effective_user.id}, язык: {user_lang}")
    await update.message.reply_text(
        get_text(key='enter_phone', lang=user_lang),  # "Введите ваш номер телефона:"
        reply_markup=generate_skip_keyboard(user_lang)  # Клавиатура с "Пропустить"
    )
    return PHONE

#Обрабатываем телефон
async def handle_phone(update: Update, context: CallbackContext):
    user_lang = get_lang(context)
    phone_text = update.message.text.strip().lower()

    if phone_text == get_text('skip', lang=user_lang).lower():
        return await handle_skip(update, context)  # Перенаправляем на handle_skip

    context.user_data["phone"] = phone_text  # Сохраняем введённый телефон
    logging.info(f"Пользователь ввел телефон: {phone_text}")
    await update.message.reply_text(
        get_text(key='enter_guests', lang=user_lang),  # "Введите количество гостей:"
        reply_markup=generate_main_menu_button(user_lang)
    )
    return GUESTS

# Шаг GUESTS
async def ask_guests(update: Update, context: CallbackContext):
    context.user_data["guests"] = update.message.text.strip()  # Сохраняем гостей
    logging.info(f"Пользователь ввел гостей: {update.message.text}")
    return await ask_preferences(update, context)  # Переходим к пожеланиям

# Шаг PREFERENCES: Запрос пожеланий
async def ask_preferences(update: Update, context: CallbackContext):
    user_lang = get_lang(context)
    context.user_data['current_state'] = 'PREFERENCES'  # Устанавливаем состояние
    logging.info(f"Шаг PREFERENCES для пользователя {update.effective_user.id}, язык: {user_lang}")
    await update.message.reply_text(
        get_text(key='enter_preferences', lang=user_lang),  # "Введите ваши пожелания:"
        reply_markup=generate_skip_keyboard(user_lang)  # Клавиатура с "Пропустить"
    )
    return PREFERENCES

# Обработка текста пожеланий
async def handle_preferences(update: Update, context: CallbackContext):
    user_lang = get_lang(context)
    preferences_text = update.message.text.strip()
    context.user_data["preferences"] = preferences_text  # Сохраняем пожелания
    logging.info(f"Пользователь ввел пожелания: {preferences_text}")
    return await ask_table(update, context)  # Переход к выбору столика

# Кнопка "Пропустить"
async def handle_skip(update: Update, context: CallbackContext):
    user_lang = get_lang(context)
    text = update.message.text.strip().lower()

    if text != get_text('skip', lang=user_lang).lower():
        logging.warning(f"Текст не соответствует 'Пропустить': {text}")
        return ConversationHandler.END

    current_state = context.user_data.get('current_state', 'UNKNOWN')
    logging.info(f"Обработка пропуска в состоянии: {current_state}")

    if current_state == 'PHONE':
        context.user_data["phone"] = get_text('no_phone', lang=user_lang)  # "Нет телефона"
        await update.message.reply_text(
            get_text(key='enter_guests', lang=user_lang),
            reply_markup=generate_main_menu_button(user_lang)
        )
        return GUESTS
    elif current_state == 'PREFERENCES':
        context.user_data["preferences"] = get_text('no_preferences', lang=user_lang)  # "Нет пожеланий"
        context.user_data['current_state'] = 'TABLE_SELECTION'  # Устанавливаем состояние
        logging.info(f"Переход к TABLE_SELECTION для пользователя {update.effective_user.id}")
        return await ask_table(update, context)  # Переход к выбору столика

    logging.error(f"Неизвестное состояние: {current_state}")
    await update.message.reply_text(get_text('system_error', lang=user_lang))
    return ConversationHandler.END

# Модифицируем блок выбора столика
async def ask_table(update: Update, context: CallbackContext):
    logging.debug(f"Данные перед выбором стола: {context.user_data}")
    user_lang = get_lang(context)  # Получаем текущий язык пользователя
    logging.info(f"Вызов ask_table для пользователя {update.effective_user.id}, current_state: {context.user_data.get('current_state')}")

    # Отправляем видео-кружок перед предложением выбора столика
#    try:
#        input_video_path = VIDEO_PATH
#        converted_video_path = convert_to_videonote(input_video_path)
#
#        if converted_video_path:
#            with open(converted_video_path, 'rb') as video_file:
#                await context.bot.send_video_note(
#                    chat_id=update.message.chat_id,
#                   video_note=video_file
#                )
#    except Exception as e:
#       logging.error(f"Ошибка при отправке видео-кружка: {str(e)}")

    keyboard = InlineKeyboardMarkup([
        [
            InlineKeyboardButton(get_text(key='window_table', lang=user_lang), callback_data="table_window"),
            InlineKeyboardButton(get_text(key='360_tour', lang=user_lang), web_app=WebAppInfo(url=TABLE_360_LINKS["У окна"]))
        ],
        [
            InlineKeyboardButton(get_text(key='center_table', lang=user_lang), callback_data="table_center"),
            InlineKeyboardButton(get_text(key='360_tour', lang=user_lang), web_app=WebAppInfo(url=TABLE_360_LINKS["В центре"]))
        ],
        [InlineKeyboardButton(get_text(key='main_menu', lang=user_lang), callback_data="go_main")]
    ])

    await update.message.reply_text(
        get_text(key='select_table', lang=user_lang),  # Локализованный текст "Выберите столик:"
        reply_markup=keyboard
    )
    return TABLE_SELECTION

# Обработка выбора стола
async def handle_table_selection(update: Update, context: CallbackContext):
    query = update.callback_query
    await query.answer()
    user_lang = get_lang(context)

    if query.data == "go_main":
        return await go_to_main(update, context)

    if query.data.startswith("table_"):
        # Если данных нет — выходим
        if 'hall' not in context.user_data:
            logging.error("Отсутствует hall в user_data")
            await query.message.reply_text(get_text(key='data_error', lang=user_lang))
            return await go_to_main(update, context)

        # Получаем ключ столика (например, "center" или "window")
        table_key = query.data.replace("table_", "")  # window или center
        context.user_data["table_name"] = table_key

        logging.debug(f"Выбран стол: {table_key}, данные: {context.user_data}")

        # Показываем подтверждение бронирования
        await show_booking_confirmation(query.message, context)
        return CONFIRMATION

    logging.error(f"Неверные данные выбора стола: {query.data}")
    await query.message.reply_text(get_text(key='data_error', lang=user_lang))
    return await go_to_main(update, context)

async def back_to_tables(update: Update, context: CallbackContext):
    query = update.callback_query
    await query.answer()
    await query.message.delete()
    await ask_table(update, context)  # Повторно вызываем выбор столиков
    return TABLE_SELECTION

async def handle_final_choice(update: Update, context: CallbackContext):
    query = update.callback_query
    await query.answer()
    choice = query.data
    user_lang = context.user_data.get('language', 'ru')
    user_id = str(query.from_user.id)

    if choice == "confirm":
        booking_data = {
            "restaurant_id": context.user_data.get('restaurant_id', 'default'),
            "hall": context.user_data['hall'],
            "date": context.user_data['selected_date'],
            "time": context.user_data['selected_time'],
            "name": context.user_data['name'],
            "phone": context.user_data.get('phone', get_text('no_phone', lang=user_lang)),
            "guests": context.user_data['guests'],
            "preferences": context.user_data.get('preferences', get_text(key='no_preferences', lang=user_lang)),
            "table_name": context.user_data.get('table_name')
        }
        try:
            conn = get_conn()
            cursor = conn.cursor()
            values = (
                user_id, booking_data['restaurant_id'], booking_data['hall'], booking_data['date'],
                booking_data['time'], booking_data['name'], booking_data['phone'],
                booking_data['guests'], booking_data['preferences'], booking_data['table_name']
            )
            cursor.execute('''
                INSERT INTO bookings (user_id, restaurant_id, hall, date, time, name, phone, guests, preferences, table_name)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', values)
            conn.commit()
            logging.info(f"Бронирование сохранено для user_id={user_id}")

            booking_count = get_booking_count(user_id)
            cursor.execute("SELECT bonus_opt_in FROM clients WHERE user_id = ?", (user_id,))
            result = cursor.fetchone()
            bonus_opt_in = result[0] if result else None
            cursor.execute("SELECT COUNT(*) FROM bookings WHERE user_id = ?", (user_id,))
            db_booking_count = cursor.fetchone()[0]
            cursor.execute("SELECT booking_count FROM users WHERE id = ?", (user_id,))
            user_result = cursor.fetchone()
            logging.info(f"Проверка программы лояльности для user_id={user_id}: booking_count={booking_count}, bonus_opt_in={bonus_opt_in}")
            logging.info(f"Фактическое количество бронирований в базе для user_id={user_id}: {db_booking_count}")
            logging.info(f"Запись в таблице users для user_id={user_id}: {user_result}")

            await notify_restaurant(update, context, booking_data)

            # Отправляем видео-кружок перед подтверждением брони
#            try:
#               input_video_path = VIDEO_PATH
#                converted_video_path = convert_to_videonote(input_video_path)
#
#                if converted_video_path:
#                    with open(converted_video_path, 'rb') as video_file:
#                        await context.bot.send_video_note(
#                            chat_id=query.message.chat_id,
#                            video_note=video_file
#                       )
#            except Exception as e:
#                logging.error(f"Ошибка при отправке видео-кружка: {str(e)}")

            share_message = get_text('share_message', lang=user_lang).format(
                name=booking_data['name'], date=booking_data['date'], time=booking_data['time']
            )

            await query.edit_message_text(
                get_text('booking_confirmed', lang=user_lang),
                reply_markup=InlineKeyboardMarkup([
                    [InlineKeyboardButton(get_text('share_button', lang=user_lang), switch_inline_query=share_message)],
                    [InlineKeyboardButton(get_text('main_menu', lang=user_lang), callback_data="go_main")]
                ])
            )
            
            tariff = get_restaurant_tariff(booking_data['restaurant_id'])
            if booking_count == 2 and bonus_opt_in is None and tariff in ['advanced', 'premium']:            
                await context.bot.send_message(
                    chat_id=user_id,
                    text=get_text('bonus_prompt', lang=user_lang),
                    reply_markup=ReplyKeyboardMarkup(
                        [[get_text('bonus_decline', lang=user_lang)]],
                        resize_keyboard=True,
                        one_time_keyboard=True
                    )
                )
                logging.info(f"Предложение программы лояльности для user_id={user_id}")
                return BONUS
                
            return SHARE
            
        except Exception as e:
            logging.error(f"Ошибка при сохранении брони: {str(e)}")
            await query.message.reply_text(get_text('system_error', lang=user_lang))
            return ConversationHandler.END
        finally:
            conn.close()
            
    elif choice == "go_main":
        context.user_data.clear()
        context.user_data['language'] = user_lang
        await send_main_menu(update, context)
        return ConversationHandler.END

async def show_booking_confirmation(message, context):
    user_lang = get_lang(context)
    required_fields = ['hall', 'selected_date', 'selected_time', 'table_name', 'name', 'phone', 'guests']
    missing = [field for field in required_fields if field not in context.user_data]
    if missing:
        logging.error(f"Отсутствуют данные: {', '.join(missing)}")
        await message.reply_text(get_text(key='data_error', lang=user_lang))
        return ConversationHandler.END
    try:
        phone = context.user_data.get('phone', get_text('no_phone', lang=user_lang))
        preferences = context.user_data.get('preferences', get_text(key='no_preferences', lang=user_lang))
        table_key = context.user_data['table_name']  # center или window
        table_name = get_text(key=f'{table_key}_table', lang=user_lang)  # Локализованное название
        booking_info = (
            get_text(key='booking_confirmation_title', lang=user_lang) +
            get_text(key='booking_confirmation_hall', lang=user_lang).format(hall=context.user_data['hall']) +
            get_text(key='booking_confirmation_date', lang=user_lang).format(date=context.user_data['selected_date']) +
            get_text(key='booking_confirmation_time', lang=user_lang).format(time=context.user_data['selected_time']) +
            get_text(key='booking_confirmation_table', lang=user_lang).format(table_name=table_name) +
            get_text(key='booking_confirmation_name', lang=user_lang).format(name=context.user_data['name']) +
            get_text(key='booking_confirmation_phone', lang=user_lang).format(phone=phone) +
            get_text(key='booking_confirmation_guests', lang=user_lang).format(guests=context.user_data['guests']) +
            get_text(key='booking_confirmation_preferences', lang=user_lang).format(preferences=preferences)
        )
        await message.reply_text(
            booking_info,
            reply_markup=confirmation_keyboard(user_lang)
        )
    except KeyError as e:
        logging.error(f"Ошибка данных: {e}\nТекущие данные: {context.user_data}")
        await message.reply_text(get_text(key='data_error', lang=user_lang))
        return ConversationHandler.END
    
    return CONFIRMATION

# Сообщение ресторану
async def notify_restaurant(update: Update, context: ContextTypes.DEFAULT_TYPE, booking_data: dict):
    user_id = str(update.effective_user.id)
    user_lang = context.user_data.get('language', 'ru')
    conn = get_conn()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT channel_id FROM restaurants WHERE id = ?", (booking_data.get('restaurant_id', 'default'),))
        channel_id = cursor.fetchone()
        channel_id = channel_id[0] if channel_id else '-4729492384'
        preferences = booking_data.get('preferences', get_text('no_preferences', lang=user_lang))
        booking_info = (
            f"*Детали бронирования:*\n\n"
            f"• *User ID:* [{user_id}](tg://user?id={user_id})\n"
            f"• *Зал:* {booking_data.get('hall', 'Не указано')}\n"
            f"• *Дата:* {booking_data.get('date', 'Не указано')}\n"
            f"• *Время:* {booking_data.get('time', 'Не указано')}\n"
            f"• *Столик:* {booking_data.get('table_name', 'Не указано')}\n"
            f"• *Имя:* {booking_data.get('name', 'Не указано')}\n"
            f"• *Телефон:* {phone}\n"  # Используем "Нет телефона", если телефон пропущен
            f"• *Гости:* {booking_data.get('guests', 'Не указано')}\n"
            f"• *Пожелания:* {preferences}"
        )
        logging.info(f"Отправка бронирования в channel_id={channel_id}: {booking_info}")
        await context.bot.send_message(
            chat_id=channel_id,
            text=booking_info,
            parse_mode='Markdown'
        )
    except Exception as e:
        logging.error(f"Ошибка отправки уведомления: user_id={user_id}, error={str(e)}")
        await context.bot.send_message(
            chat_id=channel_id,
            text=get_text('system_error', lang=user_lang).format(error=str(e)[:200])
        )
    finally:
        conn.close()

async def go_to_main(update: Update, context: CallbackContext):
    """Обработчик возврата в главное меню"""
    # ✅ Сохраняем выбранный язык
    language = context.user_data.get('language', 'ru')

    # ❌ Удаляем только ненужные данные (например, данные о бронировании)
    context.user_data.clear()

    # ✅ Восстанавливаем язык после очистки
    context.user_data['language'] = language

    # Возвращаемся в главное меню
    await start(update, context)
    return ConversationHandler.END

