# -*- coding: utf-8 -*-
from telegram import InlineKeyboardMarkup, InlineKeyboardButton, WebAppInfo, ReplyKeyboardMarkup
from locales import get_text
from datetime import datetime, timedelta

def get_lang(context):
    return context.user_data.get('language', 'ru')

VIDEO_PATH = r"C:/Users/PС/Downloads/Telegram Desktop/Sophia.4x4.mp4"
 
PHOTO_360_LINKS = {
    "1": "https://kuula.co/share/collection/7bkZY?logo=1&info=1&fs=1&vr=0&sd=1&thumbs=1",
    "2": "https://kuula.co/share/hl3R2?logo=1&info=1&fs=1&vr=0&sd=1&thumbs=1",
    "karaoke": "https://kuula.co/share/hl3Rj?logo=1&info=1&fs=1&vr=0&sd=1&thumbs=1",
    "hookah": "https://kuula.co/share/hl3RV?logo=1&info=1&fs=1&vr=0&sd=1&thumbs=1"
}

TABLE_360_LINKS = {
    "У окна": "https://kuula.co/share/hl3R2?logo=1&info=1&fs=1&vr=0&sd=1&thumbs=1",
    "В центре": "https://kuula.co/share/hl3R2?logo=1&info=1&fs=1&vr=0&sd=1&thumbs=1"
}


#FILE_ID для изображений меню (нужно получить через JSONDumpBot)
STARTERS_ID = "AgACAgIAAxkBAAKAwGe6eDYL0YeLur161CJzR1rxV0ODAAJx8DEbvJTQSaYilIFdfl2dAQADAgADeQADNgQ"
MAIN_COURSE_ID = "AgACAgIAAxkBAAKAwme6eDtibFH7NIWUUj9DbfEDCMtvAALg6TEb0nHZSbt4B8IMfC9OAQADAgADeQADNgQ"
DRINKS_ID = "AgACAgIAAxkBAAKAxme6eQiVDh0zswc3YojLsyN2ewZ4AAJy8DEbvJTQSbhNLC5yZI_sAQADAgADeQADNgQ"
 
def generate_hall_buttons(lang='ru'):
    return InlineKeyboardMarkup([
        [InlineKeyboardButton(get_text("hall_1", lang), callback_data="hall_1"),
         InlineKeyboardButton(get_text("tour_360", lang), web_app=WebAppInfo(url=PHOTO_360_LINKS["1"]))],
        [InlineKeyboardButton(get_text("hall_2", lang), callback_data="hall_2"),
         InlineKeyboardButton(get_text("tour_360", lang), web_app=WebAppInfo(url=PHOTO_360_LINKS["2"]))],
        [InlineKeyboardButton(get_text("karaoke_hall", lang), callback_data="hall_karaoke"),
         InlineKeyboardButton(get_text("tour_360", lang), web_app=WebAppInfo(url=PHOTO_360_LINKS["karaoke"]))],
        [InlineKeyboardButton(get_text("hookah_lounge", lang), callback_data="hall_hookah"),
         InlineKeyboardButton(get_text("tour_360", lang), web_app=WebAppInfo(url=PHOTO_360_LINKS["hookah"]))],
    ])
 
def generate_360_hall_buttons(lang='ru'):
    return InlineKeyboardMarkup([
        [InlineKeyboardButton(get_text("hall_1", lang), web_app=WebAppInfo(url=PHOTO_360_LINKS["1"])),
         InlineKeyboardButton(get_text("hall_2", lang), web_app=WebAppInfo(url=PHOTO_360_LINKS["2"]))],
        [InlineKeyboardButton(get_text("karaoke_hall", lang), web_app=WebAppInfo(url=PHOTO_360_LINKS["karaoke"])),
         InlineKeyboardButton(get_text("hookah_lounge", lang), web_app=WebAppInfo(url=PHOTO_360_LINKS["hookah"]))],
        [InlineKeyboardButton(get_text("main_menu", lang), callback_data="go_main")]
    ])

def convert_to_videonote(input_path: str) -> str:
    """
    Конвертирует видео в формат для Telegram VideoNote.
    Сохраняет результат в папку converted_videos.
    """
    try:
        if not os.path.exists(input_path):
            logging.error(f"Файл не найден: {input_path}")
            return None

        # Создаем папку для сохранения сконвертированных видео, если её нет
        os.makedirs("converted_videos", exist_ok=True)

        # Путь для выходного файла
#        output_path = os.path.join("converted_videos", f"video_note_{os.path.basename(input_path)}")

        # Команда FFmpeg для конвертации
        # Fix the filter syntax - use separate filters with commas
        cmd = [
            'ffmpeg',
            '-i', input_path,
            '-vf', 'scale=384:384,format=yuv420p',  # Fixed filter syntax
            '-c:v', 'libx264',  # Force H.264 codec
            '-preset', 'medium',  # Balance between speed and quality
            '-t', '60',  # Limit to 60 seconds (Telegram requirement)
            '-an',  # Remove audio
            '-y',  # Overwrite without asking
            output_path
        ]

        # Запуск FFmpeg
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            logging.error(f"Ошибка FFmpeg: {result.stderr}")
            return None

        # Проверяем размер видео
        if not os.path.exists(output_path):
            logging.error("Конвертированное видео не найдено")
            return None

        return output_path

    except Exception as e:
        logging.error(f"Ошибка конвертации: {str(e)}")
        return None
 
def generate_calendar(year, month, lang='ru'):
    keyboard = []
    row = [
        InlineKeyboardButton(get_text("prev_month", lang), callback_data=f"PREV-{year}-{month}"),
        InlineKeyboardButton(f"{get_text('months', lang)[month - 1]} {year}", callback_data="IGNORE"),
        InlineKeyboardButton(get_text("next_month", lang), callback_data=f"NEXT-{year}-{month}")
    ]
    keyboard.append(row)
    days = get_text("days_of_week", lang)
    keyboard.append([InlineKeyboardButton(day, callback_data="IGNORE") for day in days])
    current_date = datetime(year, month, 1)
    first_weekday = current_date.weekday()
    if first_weekday != 0:
        keyboard.append([InlineKeyboardButton(" ", callback_data="IGNORE")] * first_weekday)
    row = []
    while current_date.month == month:
        row.append(InlineKeyboardButton(str(current_date.day), callback_data=f"DAY-{current_date.day}-{month}-{year}"))
        if len(row) == 7:
            keyboard.append(row)
            row = []
        current_date += timedelta(days=1)
    if row:
        keyboard.append(row)
    return InlineKeyboardMarkup(keyboard)
 
def generate_time_keyboard():
    keyboard = []
    for hour in range(9, 23):
        row = [
            InlineKeyboardButton(f"{hour}:00", callback_data=f"TIME-{hour}:00"),
            InlineKeyboardButton(f"{hour}:30", callback_data=f"TIME-{hour}:30")
        ]
        keyboard.append(row)
    return InlineKeyboardMarkup(keyboard)

def confirmation_keyboard(lang='ru'):
    return InlineKeyboardMarkup([
        [InlineKeyboardButton(get_text("confirm_booking", lang), callback_data="confirm"),
         InlineKeyboardButton(get_text("cancel_booking", lang), callback_data="go_main")]
    ])


def generate_skip_keyboard(lang='ru'):
    return ReplyKeyboardMarkup(
        [[get_text(key='skip', lang=lang)]],  # Локализованный текст "Пропустить"
        resize_keyboard=True,
        one_time_keyboard=True
    )

def generate_main_menu_button(lang='ru'):
    """Генерирует клавиатуру с кнопкой 'Главное меню' на указанном языке."""
    return ReplyKeyboardMarkup(
        [[get_text("main_menu", lang)]],
        resize_keyboard=True,
        one_time_keyboard=True
    )
