# -*- coding: utf-8 -*-
TARIFFS = {
    "basic": {
        "price": 2500,
        "languages": ["ru"],
        "features": ["booking", "basic_analytics"],
        "general_360": False,  # Общий тур 360
        "tables_360": False,  # Фото 360 столов
        "notifications": False,
        "custom_welcome": False,  # Кастомизация приветствия
        "custom_info": False,  # Кастомизация "О нас" и инфо
        "custom_menu": False,  # Кастомизация меню
        "custom_photo": False,  # Фото ресторана
        "extra_services": []  # Доп. услуги
    },
    "advanced": {
        "price": 5000,
        "languages": ["ru", "en"],
        "features": ["booking", "basic_analytics", "notifications"],
        "general_360": True,  # Общий тур 360 в начале
        "tables_360": False,  # Без фото столов
        "notifications": True,
        "custom_welcome": True,
        "custom_info": True,
        "custom_menu": False,
        "custom_photo": False,
        "extra_services": ["email_notifications"]  # Пример доп. услуги
    },
    "premium": {
        "price": 25000,
        "languages": ["ru", "en", "tr", "de", "ar", "zh"],
        "features": ["booking", "basic_analytics", "notifications", "tables_360"],
        "general_360": True,  # Общий тур 360
        "tables_360": True,  # Фото 360 столов
        "notifications": True, 
        "custom_welcome": True,
        "custom_info": True,
        "custom_menu": True,
        "custom_photo": True,  # Фото ресторана
        "extra_services": ["email_notifications", "advanced_analytics"]  # Пример доп. услуг
    }
}

def get_tariff_features(restaurant_id):
    from database import get_restaurant_tariff
    tariff = get_restaurant_tariff(restaurant_id)
    return TARIFFS.get(tariff, TARIFFS["basic"])
