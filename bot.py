# -*- coding: utf-8 -*-
import logging
logging.basicConfig(level=logging.DEBUG, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
import os
print("Начало выполнения bot.py")
logging.info("Логи настроены")
from datetime import time as datetime_time
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, CallbackQueryHandler, ConversationHandler, filters, CallbackContext, filters, JobQueue
from handlers import (start, set_language, handle_privacy, send_main_menu, show_menu, send_menu_section, about_us, restaurant_info, feedback, 
                     contact_hostess, privacy_policy, ask_hall, handle_hall_selection, handle_calendar_callback, 
                     handle_time_selection, ask_name, ask_phone, handle_phone, handle_skip, ask_guests, ask_preferences, handle_preferences,
                     ask_table, handle_table_selection, handle_final_choice, go_to_main, show_general_360, 
                     error_handler, handle_month_navigation, back_to_tables, back_to_halls, show_booking_confirmation,
                     send_reminders, handle_reminder_response, handle_bonus_response, ask_bonus, send_birthday_greetings)
from locales import LANGUAGES, get_text, _
from database import get_conn
from states import SELECT_HALL, DATE, TIME, NAME, PHONE, GUESTS, PREFERENCES, TABLE_SELECTION, CONFIRMATION, SHARE, SET_LANGUAGE, PRIVACY, BONUS
from admin import show_bookings, set_channel, premium_analytics, daily_bookings_report
from tariffs import get_tariff_features

TOKEN = "7760558992:AAG8uSLEpHQQDA4TpNJSeVmy2crjQNxV7Bo"

async def error_handler(update, context):
    logging.error(f"Произошла ошибка: {context.error}")

async def timeout_handler(update: Update, context: CallbackContext):
    user_lang = context.user_data.get('language', 'ru')
    context.user_data.clear()
    context.user_data['language'] = user_lang
    await update.effective_message.reply_text(
        get_text('timeout_message', lang=user_lang),
        reply_markup=ReplyKeyboardMarkup([[get_text('main_menu', lang=user_lang)]], resize_keyboard=True)
    )
    return ConversationHandler.END

# Language Handler
language_handler = ConversationHandler(
    entry_points=[CommandHandler('start', start)],
    states={
        'SET_LANGUAGE': [
            CallbackQueryHandler(set_language, pattern="^(ru|en|tr|de|ar|zh)$")
        ],
        'PRIVACY': [
            CallbackQueryHandler(handle_privacy, pattern='^privacy_yes$')
        ]
    },
    fallbacks=[CommandHandler('start', start)],
    allow_reentry=True,
    conversation_timeout=1800  # 30 минут
)

# Booking Handler
booking_handler = ConversationHandler(
    entry_points=[
        MessageHandler(
            filters.Text([get_text(key='book_table', lang=lang) for lang in LANGUAGES]),
            ask_hall
        )
    ],
    states={
        SELECT_HALL: [
            CallbackQueryHandler(handle_hall_selection, pattern="^(hall_|photo_)"),
            CallbackQueryHandler(back_to_halls, pattern="^back_to_halls$"),
            CallbackQueryHandler(go_to_main, pattern="^go_main$")
        ],
        DATE: [
            CallbackQueryHandler(handle_calendar_callback, pattern="^DAY-"),
            CallbackQueryHandler(handle_month_navigation, pattern="^(NEXT-|PREV-)"),
            CallbackQueryHandler(go_to_main, pattern="^go_main$")
        ],
        TIME: [
            CallbackQueryHandler(handle_time_selection, pattern="^TIME-"),
            CallbackQueryHandler(go_to_main, pattern="^go_main$")
        ],
        NAME: [
            MessageHandler(
                filters.TEXT & ~filters.COMMAND & ~filters.Text([_(key='main_menu', lang=lang) for lang in LANGUAGES]),
                ask_name
            ),
            CallbackQueryHandler(go_to_main, pattern="^go_main$")
        ],
        PHONE: [
            MessageHandler(
                filters.Text([get_text('skip', lang=lang) for lang in LANGUAGES]),
                handle_skip
            ),
            MessageHandler(
                filters.TEXT & ~filters.COMMAND & ~filters.Text([get_text('skip', lang=lang) for lang in LANGUAGES]),
                handle_phone
            ),
            CallbackQueryHandler(go_to_main, pattern="^go_main$")
        ],
        GUESTS: [
            MessageHandler(
                filters.TEXT & ~filters.COMMAND & ~filters.Text([_(key='main_menu', lang=lang) for lang in LANGUAGES]),
                ask_guests
            ),
            CallbackQueryHandler(go_to_main, pattern="^go_main$")
        ],
        PREFERENCES: [
            MessageHandler(
                filters.Text([get_text('skip', lang=lang) for lang in LANGUAGES]),
                handle_skip
            ),
            MessageHandler(
                filters.TEXT & ~filters.COMMAND & ~filters.Text([get_text('skip', lang=lang) for lang in LANGUAGES]),
                handle_preferences
            ),
            CallbackQueryHandler(go_to_main, pattern="^go_main$")
        ],
        TABLE_SELECTION: [
            CallbackQueryHandler(handle_table_selection),
            CallbackQueryHandler(go_to_main, pattern="^go_main$")
        ],
        CONFIRMATION: [
            CallbackQueryHandler(handle_final_choice, pattern="^confirm$"),
            CallbackQueryHandler(back_to_tables, pattern="^back_to_tables$"),
            CallbackQueryHandler(go_to_main, pattern="^go_main$")
        ],
        SHARE: [
            CallbackQueryHandler(handle_final_choice, pattern="^go_main$"),

        ]
    },
    fallbacks=[CommandHandler("start", start)],
    allow_reentry=True,
    conversation_timeout=1800 # 30 минут
)

if __name__ == "__main__":
    from database import init_db
    init_db()
    print("Инициализация приложения")
    # Явно инициализируем JobQueue
    application = ApplicationBuilder().token(TOKEN).job_queue(JobQueue()).build()
    logging.info("Приложение создано")

    # Проверяем, что job_queue доступен
    if application.job_queue is None:
        logging.error("JobQueue не инициализирован!")
        raise RuntimeError("JobQueue не доступен")

    # Добавляем обработчик ошибок (если error_handler определен)
    try:
        application.add_error_handler(error_handler)
    except NameError:
        logging.warning("error_handler не определен, пропускаем")

    # Главное меню и общие команды
    application.add_handler(CommandHandler("start", start))
    application.add_handler(MessageHandler(filters.Text([get_text(key='main_menu', lang=lang) for lang in LANGUAGES]), start))
    application.add_handler(MessageHandler(filters.Text([get_text(key='about_us', lang=lang) for lang in LANGUAGES]), about_us))
    application.add_handler(MessageHandler(filters.Text([get_text(key='menu', lang=lang) for lang in LANGUAGES]), show_menu))
    application.add_handler(CallbackQueryHandler(go_to_main, pattern="^go_main$"))

    # Разделы меню
    application.add_handler(MessageHandler(filters.Text([get_text(key='starters', lang=lang) for lang in LANGUAGES] + ['Закуски']), send_menu_section))
    application.add_handler(MessageHandler(filters.Text([get_text(key='main_courses', lang=lang) for lang in LANGUAGES] + ['Основное меню']), send_menu_section))
    application.add_handler(MessageHandler(filters.Text([get_text(key='drinks', lang=lang) for lang in LANGUAGES] + ['Напитки']), send_menu_section))

    # Перевод
    application.add_handler(CallbackQueryHandler(set_language, pattern="^(ru|en|tr|de|ar|zh)$"))
    application.add_handler(CallbackQueryHandler(handle_privacy, pattern='^privacy_yes$'))

    #Админская команда
    application.add_handler(CommandHandler("bookings", show_bookings))
    application.add_handler(language_handler)
    application.add_handler(booking_handler)
    application.add_handler(CommandHandler('bonus', ask_bonus))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_bonus_response))    
    application.add_handler(CommandHandler("premium_analytics", premium_analytics))

    # Информация и контактные данные
    application.add_handler(MessageHandler(filters.Text([get_text(key='restaurant_info', lang=lang) for lang in LANGUAGES]), restaurant_info))
    application.add_handler(MessageHandler(filters.Text([get_text(key='leave_feedback', lang=lang) for lang in LANGUAGES]), feedback))
    application.add_handler(MessageHandler(filters.Text([get_text(key='contact_restaurant', lang=lang) for lang in LANGUAGES]), contact_hostess))
    application.add_handler(MessageHandler(filters.Text([get_text(key='privacy_policy', lang=lang) for lang in LANGUAGES]), privacy_policy))
    application.add_handler(CallbackQueryHandler(handle_reminder_response, pattern='^(confirm_reminder_|cancel_reminder_)'))
    application.add_handler(CommandHandler("set_channel", set_channel))

    # Фото 360 (Виртуальный тур)
    application.add_handler(MessageHandler(filters.Text([get_text(key='tour_360', lang=lang) for lang in LANGUAGES]), show_general_360))

    # Главное меню и дополнительные команды
    application.add_handler(MessageHandler(
        filters.Text([_(lang, 'main_menu') for lang in LANGUAGES]),
        start
    ))
    for lang in LANGUAGES.values():
        application.add_handler(MessageHandler(
            filters.Text(lang['about_us']),
            about_us
        ))
        application.add_handler(MessageHandler(
            filters.Text(lang['menu']),
            show_menu
        ))

    # Обработчик для программы лояльности
    bonus_handler = ConversationHandler(
        entry_points=[CommandHandler('bonus', ask_bonus)],
        states={
            BONUS: [MessageHandler(filters.TEXT & ~filters.COMMAND, handle_bonus_response)]
        },
        fallbacks=[CommandHandler('start', start)],
        allow_reentry=True,
        conversation_timeout=1800
    )

    application.job_queue.run_repeating(send_reminders, interval=3600, first=10)
    application.job_queue.run_daily(
        send_birthday_greetings,
        time=datetime_time(hour=9, minute=0)
    )

    application.add_handler(bonus_handler)
    logging.info("Задачи настроены")

    application.job_queue.run_daily(
        daily_bookings_report,
        time=datetime_time(hour=0, minute=0),
        data={'restaurant_id': 'default', 'language': 'ru'}
    )

    # Запуск бота
    application.run_polling()
