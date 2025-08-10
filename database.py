import sqlite3
import logging
import os

def get_conn():
    """Возвращает соединение с базой данных."""
    db_name = "bookings_test.db"  # Всегда используем тестовую базу
    logging.info(f"Подключение к базе {db_name} успешно")
    conn = sqlite3.connect(db_name)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Инициализация базы данных."""
    try:
        conn = get_conn()
        cursor = conn.cursor()
        # Таблица пользователей
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id TEXT PRIMARY KEY,
                no_notifications INTEGER DEFAULT 0,
                privacy_accepted INTEGER DEFAULT 0,
                language TEXT DEFAULT 'ru',
                bonus_opt_in INTEGER,
                birth_date TEXT,
                booking_count INTEGER DEFAULT 0
            )
        ''')
        # Таблица клиентов (для бонусов)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS clients (
                user_id TEXT PRIMARY KEY,
                bonus_opt_in INTEGER,
                birth_date TEXT
            )
        ''')
        # Таблица бронирований
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS bookings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT,
                restaurant_id TEXT,
                hall TEXT NOT NULL,
                date TEXT NOT NULL,
                time TEXT NOT NULL,
                name TEXT NOT NULL,
                phone TEXT NOT NULL,
                guests TEXT NOT NULL,
                preferences TEXT,
                table_name TEXT
            )
        ''')
        # Таблица ресторанов
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS restaurants (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                tariff TEXT NOT NULL DEFAULT 'basic',
                referral_code TEXT,
                photo_360_url TEXT,
                avatar_url TEXT,
                channel_id TEXT,
                birthday_message TEXT,
                birthday_channel_id TEXT,
                loyalty_channel_id TEXT
            )
        ''')
        # Добавляем тестовый ресторан
        cursor.execute('''
            INSERT OR IGNORE INTO restaurants (id, name, channel_id)
            VALUES (?, ?, ?)
        ''', ('default', 'Default Restaurant', '-4729492384'))
        # Таблица меню
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS menus (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                restaurant_id TEXT,
                item_name TEXT NOT NULL,
                lang TEXT NOT NULL,
                translation TEXT NOT NULL
            )
        ''')
        conn.commit()
    except Exception as e:
        logging.error(f"Ошибка при инициализации базы: {str(e)}")
        raise  # Для отладки
    finally:
        conn.close()

def get_all_bookings(restaurant_id=None):
    """Получение всех бронирований из базы данных."""
    try:
        conn = get_conn()
        cursor = conn.cursor()
        if restaurant_id:
            cursor.execute("SELECT * FROM bookings WHERE restaurant_id = ?", (restaurant_id,))
        else:
            cursor.execute("SELECT * FROM bookings")
        rows = cursor.fetchall()
        bookings = [
            {"id": r[0], "user_id": r[1], "restaurant_id": r[2], "hall": r[3], "date": r[4],
             "time": r[5], "name": r[6], "phone": r[7], "guests": r[8], "preferences": r[9], "table": r[10]}
            for r in rows
        ]
        return bookings
    except Exception as e:
        logging.error(f"Ошибка при получении бронирований: {e}")
        return []
    finally:
        conn.close()

def get_restaurant_tariff(restaurant_id):
    """Получение тарифа ресторана."""
    try:
        conn = get_conn()
        cursor = conn.cursor()
        cursor.execute("SELECT tariff FROM restaurants WHERE id = ?", (restaurant_id,))
        result = cursor.fetchone()
        return result[0] if result else "basic"
    except Exception as e:
        logging.error(f"Ошибка при получении тарифа: {e}")
        return "basic"
    finally:
        conn.close()

def save_restaurant(restaurant_data):
    """Сохранение данных ресторана."""
    try:
        conn = get_conn()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT OR REPLACE INTO restaurants (id, name, tariff, referral_code, photo_360_url, avatar_url, channel_id, birthday_message)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (restaurant_data['id'],
            restaurant_data['name'],
            restaurant_data.get('tariff', 'basic'),
            restaurant_data.get('referral_code'),
            restaurant_data.get('photo_360_url'),
            restaurant_data.get('avatar_url'),
            restaurant_data.get('channel_id'),
            restaurant_data.get('birthday_message')
        ))
        conn.commit()
    except Exception as e:
        logging.error(f"Ошибка при сохранении ресторана: {str(e)}")
    finally:
        conn.close()

def get_booking_count(user_id):
    """Получает количество бронирований пользователя."""
    try:
        conn = get_conn()
        cursor = conn.cursor()
        cursor.execute("SELECT booking_count FROM users WHERE id = ?", (user_id,))
        result = cursor.fetchone()
        return result[0] if result else 0
    except Exception as e:
        logging.error(f"Ошибка при получении booking_count: {e}")
        return 0
    finally:
        conn.close()

def init_test_data():
    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute("INSERT OR REPLACE INTO users (id, language, privacy_accepted) VALUES (?, ?, ?)", 
                   (7085299909, 'ru', 1))
    cursor.execute("INSERT OR REPLACE INTO clients (user_id, bonus_opt_in) VALUES (?, ?)", 
                   (7085299909, None))
    conn.commit()
    conn.close()

def get_daily_report(date, restaurant_id='default'):
    try:
        conn = get_conn()
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM bookings WHERE date = ? AND restaurant_id = ?", (date, restaurant_id))
        result = cursor.fetchone()
        return result[0] if result[0] is not None else 0
    except Exception as e:
        logging.error(f"Ошибка при подсчёте бронирований: {e}")
        return 0
    finally:
        conn.close()

def get_popular_tables(date, restaurant_id='default'):
    try:
        conn = get_conn()
        cursor = conn.cursor()
        cursor.execute("SELECT table_name, COUNT(*) as count FROM bookings WHERE date = ? AND restaurant_id = ? GROUP BY table_name ORDER BY count DESC", (date, restaurant_id))
        return cursor.fetchall()
    except Exception as e:
        logging.error(f"Ошибка при подсчёте столов: {e}")
        return []
    finally:
        conn.close()

def get_peak_hours(date, restaurant_id='default'):
    try:
        conn = get_conn()
        cursor = conn.cursor()
        cursor.execute("SELECT strftime('%H', time) as hour, COUNT(*) as count FROM bookings WHERE date = ? AND restaurant_id = ? GROUP BY hour ORDER BY count DESC LIMIT 3", (date, restaurant_id))
        return cursor.fetchall()
    except Exception as e:
        logging.error(f"Ошибка при подсчёте часов: {e}")
        return []
    finally:
        conn.close()

if __name__ == "__main__":
    init_db()
