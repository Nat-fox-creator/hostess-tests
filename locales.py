import logging
# -*- coding: utf-8 -*-

LANGUAGES = {
    'ru': {
        # Основные команды
        'birthday_greeting': 'С днём рождения, {name}! 🎉 Проведите этот день с нами!',
        'bonus_prompt': 'Для участия в программе лояльности введите дату рождения',
        'bonus_thanks': 'Спасибо! Ждем вас снова!',
        'privacy_policy_text': 'Пожалуйста, подтвердите согласие с нашей политикой конфиденциальности:\n[Читать здесь](https://drive.google.com/file/d/1rJEzQuIG5kIxLLtyBXHIoawfBwHcpgQN/view?usp=drivesdk)',
        'accept': 'Принять',
        'welcome': "Добро пожаловать в наш ресторан! Меня зовут Натали, и я ваш хостесс. Выберите, что вас интересует!",
        'choose_language': 'Выберите язык:',
        'language_selected': 'Язык выбран!',
        'language_error': 'Пожалуйста, выберите язык из предложенных.',

        # Меню
        'main_menu': 'Главное меню',
        'book_table': 'Забронировать стол',
        'menu': 'Меню',
        'about_us': 'О нас',
        'tour_360': 'Тур 360°',
        'menu_categories': 'Выберите категорию:',
        'starters': 'Закуски',
        'main_courses': 'Основное меню',
        'drinks': 'Напитки',

        # Бронирование
        'select_hall': 'Выберите зал',
        'hall_selected': 'Вы выбрали: {hall}',
        'select_hall_360': 'Выберите зал для виртуального тура:',
        'select_date': 'Выберите дату:',
        'select_table': 'Выберите столик:',
        'main_menu': 'Главное меню',
        'prev_month': '◀️',
        'next_month': '▶️',
        'days_of_week': ["Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Вс"],
        'months': [
            'Январь', 'Февраль', 'Март', 'Апрель', 'Май', 'Июнь',
            'Июль', 'Август', 'Сентябрь', 'Октябрь', 'Ноябрь', 'Декабрь'
        ],
        'select_time': 'Выберите время:',
        'enter_name': 'Введите ваше имя:',
        'enter_phone': "Введите ваш номер телефона или нажмите 'Пропустить':",
        'enter_guests': 'Введите количество гостей:',
        'enter_preferences': 'Введите пожелания или нажмите "Пропустить":',
        'window_table': 'Столик у окна',
        'center_table': 'Столик в центре',
        'booking_details': (
            "Ваше бронирование:\n\n"
            "Зал: {hall}\n"
            "Дата: {date}\n"
            "Время: {time}\n"
            "Столик: {table_name}\n"
            "Имя: {name}\n"
            "Телефон: {phone}\n"
            "Гости: {guests}\n"
            "Пожелания: {preferences}"
        ),
        'booking_confirmation_title': 'Ваше бронирование:\n\n',
        'booking_confirmation_hall': 'Зал: {hall}\n',
        'booking_confirmation_date': 'Дата: {date}\n',
        'booking_confirmation_time': 'Время: {time}\n',
        'booking_confirmation_table': 'Столик: {table_name}\n',
        'booking_confirmation_name': 'Имя: {name}\n',
        'booking_confirmation_phone': 'Телефон: {phone}\n',
        'booking_confirmation_guests': 'Гости: {guests}\n',
        'booking_confirmation_preferences': 'Пожелания: {preferences}\n',

        'share_button': 'Поделиться',
        'main_menu': 'Главное меню',
        'booking_details_title': ' *Детали бронирования:*\n\n',
        'booking_details_hall': '• *Зал:* {hall}\n',
        'booking_details_date': '• *Дата:* {date}\n',
        'booking_details_time': '• *Время:* {time}\n',
        'booking_details_table': '• *Столик:* {table_name}\n',
        'booking_details_name': '• *Имя:* {name}\n',
        'booking_details_phone': '• *Телефон:* `{phone}`\n',
        'booking_details_guests': '• *Гости:* {guests}\n',
        'booking_details_preferences': '• *Пожелания:* {preferences}\n',

        'no_phone': "Нет телефона",
        'no_preferences': 'Нет пожеланий',
        'skip': 'Пропустить',
        'confirm_booking': 'Подтвердить',
        'cancel_booking': 'Отмена',
        'booking_confirmed': '✅ Бронирование подтверждено!',
        'share_prompt': 'Хотите поделиться с друзьями?',
        'share_button': 'Поделиться',
        'share_message': 'Привет! Я забронировал столик на имя {name} на {date} в {time}.',
        'reminder_confirmed': 'Бронирование подтверждено',
        'reminder_cancelled': 'Бронирование отменено',
        'bonus_decline': 'Не сейчас',
        'timeout_message': 'Время ожидания истекло. Начнем заново?',

        'popular_tables': 'Популярные столы за {date}:',
        'peak_hours': 'Часы пика за {date}:',
        'daily_report': 'Отчёт за {date}: {bookings} бронирований',

        # Залы
        'hall_1': 'Зал 1',
        'hall_2': 'Зал 2',
        'karaoke_hall': 'Караоке зал',
        'hookah_lounge': 'Кальянная',

        # О нас
        'restaurant_info': 'Краткая информация',
        'leave_feedback': 'Оставить отзыв',
        'contact_restaurant': 'Связаться с рестораном',
        'privacy_policy': 'Политика конфиденциальности',
        'view_privacy_policy': 'Ознакомиться с политикой конфиденциальности',
        'choose_interest': 'Выберите, что вас интересует:',
        'restaurant_info_text': (
            "Ресторан: уютная атмосфера, кухня мирового уровня. Часы работы: с 10:00 до 23:00.\n"
            "Для заказа банкета: +7 (999) 123-45-67."
        ),
        'write_feedback': 'Напишите ваш отзыв или пожелание:',
        'contact_info': 'Администратор: +7 (999) 123-45-67',
        'privacy_policy_error': 'Извините, не удалось загрузить политику конфиденциальности. Попробуйте позже.',

        # Ошибки
        'date_not_specified': 'Дата не указана',
        'video_error': 'Ошибка отправки видео',
        'photo_error': 'Ошибка отправки фото',
        'data_error': '❌ Ошибка данных. Пожалуйста, начните заново.',
        'system_error': '⚠️ Системная ошибка!'
    },
    'en': {
        # Основные команды
        'birthday_greeting': 'Happy Birthday, {name}! 🎉 Enjoy your special day with us!',
        'bonus_prompt': 'To join our loyalty program, enter your birth date',
        'bonus_thanks': 'Thank you! Come back soon!',
        'privacy_policy_text': 'Please confirm agreement with our privacy policy:\n[Read here](https://drive.google.com/file/d/1rJEzQuIG5kIxLLtyBXHIoawfBwHcpgQN/view?usp=drivesdk)',
        'accept': 'Accept',
        'welcome': "Welcome to our restaurant! My name is Natalie, and I am your hostess. Choose what interests you!",
        'choose_language': 'Choose language:',
        'language_selected': 'Language selected!',
        'language_error': 'Please select a language from the options provided.',

        # Меню
        'main_menu': 'Main Menu',
        'book_table': 'Book a Table',
        'menu': 'Menu',
        'about_us': 'About Us',
        'tour_360': '360° Tour',
        'menu_categories': 'Choose category:',
        'starters': 'Starters',
        'main_courses': 'Main Courses',
        'drinks': 'Drinks',

        # Бронирование
        'select_hall': 'Select a hall',
        'hall_selected': 'You selected: {hall}',
        'select_hall_360': 'Select a hall for the virtual tour:',
        'select_date': 'Select date:',
        'select_table': 'Select a table:',
        'main_menu': 'Main Menu',
        'prev_month': '◀️',
        'next_month': '▶️',
        'days_of_week': ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"],
        'months': [
            'January', 'February', 'March', 'April', 'May', 'June',
            'July', 'August', 'September', 'October', 'November', 'December'
        ],
        'select_time': 'Select time:',
        'enter_name': 'Please enter your name:',
        'enter_phone': "Enter your phone number or click 'Skip':",
        'enter_guests': 'Number of guests:',
        'enter_preferences': 'Enter preferences or click "Skip":',
        'window_table': 'Window Table',
        'center_table': 'Center Table',
        'booking_details': (
            "Your reservation:\n\n"
            "Hall: {hall}\n"
            "Date: {date}\n"
            "Time: {time}\n"
            "Table: {table_name}\n"
            "Name: {name}\n"
            "Phone: {phone}\n"
            "Guests: {guests}\n"
            "Preferences: {preferences}"
        ),

        'booking_confirmation_title': 'Your reservation:\n\n',
        'booking_confirmation_hall': 'Hall: {hall}\n',
        'booking_confirmation_date': 'Date: {date}\n',
        'booking_confirmation_time': 'Time: {time}\n',
        'booking_confirmation_table': 'Table: {table_name}\n',
        'booking_confirmation_name': 'Name: {name}\n',
        'booking_confirmation_phone': 'Phone: {phone}\n',
        'booking_confirmation_guests': 'Guests: {guests}\n',
        'booking_confirmation_preferences': 'Preferences: {preferences}\n',

        'share_button': 'Share',
        'main_menu': 'Main Menu',
        'booking_details_title': ' *Booking details:*\n\n',
        'booking_details_hall': '• *Hall:* {hall}\n',
        'booking_details_date': '• *Date:* {date}\n',
        'booking_details_time': '• *Time:* {time_name}\n',
        'booking_details_table': '• *Table:* {table}\n',
        'booking_details_name': '• *Name:* {name}\n',
        'booking_details_phone': '• *Phone:* `{phone}`\n',
        'booking_details_guests': '• *Guests:* {guests}\n',
        'booking_details_preferences': '• *Preferences:* {preferences}\n',

        'no_phone': "No phone number",
        'no_preferences': 'No preferences',
        'skip': 'Skip',
        'confirm_booking': 'Confirm',
        'cancel_booking': 'Cancel',
        'booking_confirmed': '✅ Booking confirmed!',
        'share_prompt': 'Want to share with friends?',
        'share_button': 'Share',
        'share_message': 'Hi! I booked a table under the name {name} on {date} at {time}.',
        'reminder_confirmed': 'Booking confirmed',
        'reminder_cancelled': 'Booking cancelled',
        'bonus_decline': 'Not now',
        'timeout_message': 'Session timed out. Shall we start over?',

        'popular_tables': 'Popular tables for {date}:',
        'peak_hours': 'Peak hours for {date}:',
        'daily_report': 'Report for {date}: {bookings} bookings',

        # Залы
        'hall_1': 'Hall 1',
        'hall_2': 'Hall 2',
        'karaoke_hall': 'Karaoke Hall',
        'hookah_lounge': 'Hookah Lounge',

        # О нас
        'restaurant_info': 'Restaurant Info',
        'leave_feedback': 'Leave Feedback',
        'contact_restaurant': 'Contact Restaurant',
        'privacy_policy': 'Privacy Policy',
        'view_privacy_policy': 'View Privacy Policy',
        'choose_interest': 'Choose what interests you:',
        'restaurant_info_text': (
            "Restaurant: cozy atmosphere, world-class cuisine. Opening hours: from 10:00 to 23:00.\n"
            "For banquet orders: +7 (999) 123-45-67."
        ),
        'write_feedback': 'Write your feedback or wish:',
        'contact_info': 'Administrator: +7 (999) 123-45-67',
        'privacy_policy_error': 'Sorry, we could not load the privacy policy. Please try again later.',

        # Ошибки
        'date_not_specified': 'Date not specified',
        'video_error': 'Video sending error',
        'photo_error': 'Photo sending error',
        'data_error': '❌ Data error. Please start over.',
        'system_error': '⚠️ System error!'
    },
    'tr': {
        # Основные команды
        'birthday_greeting': 'Doğum günün kutlu olsun, {name}! ~Bu özel günü bizimle geçirin!',
        'bonus_prompt': 'Sadakat programımıza katılmak için doğum tarihinizi girin',
        'bonus_thanks': 'Teşekkürler! Tekrar bekleriz!',
        'privacy_policy_text': 'Lütfen gizlilik politikamızı kabul ettiğinizi onaylayın:\n[Burada oku](https://drive.google.com/file/d/1rJEzQuIG5kIxLLtyBXHIoawfBwHcpgQN/view?usp=drivesdk)',
        'accept': 'Kabul et',
        'welcome': "Restoranımıza hoş geldiniz! Benim adım Natalie, ve ben sizin hostesiniz. İlginizi çeken seçeneği belirleyin!",
        'choose_language': 'Dil seçin:',
        'language_selected': 'Dil seçildi!',
        'language_error': 'Lütfen verilen seçeneklerden birini seçin.',

        # Меню
        'main_menu': 'Ana Menü',
        'book_table': 'Masa Rezervasyonu',
        'menu': 'Menü',
        'about_us': 'Hakkımızda',
        'tour_360': '360° Tur',
        'menu_categories': 'Kategori seçin:',
        'starters': 'Başlangıçlar',
        'main_courses': 'Ana Yemekler',
        'drinks': 'İçecekler',

        # Бронирование
        'select_hall': 'Salon seçin',
        'hall_selected': 'Seçtiğiniz: {hall}',
        'select_hall_360': 'Sanal tur için salon seçin:',
        'select_date': 'Tarih seçin:',
        'select_table': 'Masa seçin:',
        'main_menu': 'Ana Menü',
        'prev_month': '◀️',
        'next_month': '▶️',
        'days_of_week': ["Pzt", "Sal", "Çar", "Per", "Cum", "Cmt", "Paz"],
        'months': [
            'Ocak', 'Şubat', 'Mart', 'Nisan', 'Mayıs', 'Haziran',
            'Temmuz', 'Ağustos', 'Eylül', 'Ekim', 'Kasım', 'Aralık'
        ],
        'select_time': 'Saat seçin:',
        'enter_name': 'Lütfen adınızı girin:',
        'enter_phone': "Telefon numaranızı girin veya 'Atla' düğmesine tıklayın:",
        'enter_guests': 'Konuk sayısı:',
        'enter_preferences': 'Tercihlerinizi girin veya "Atla" yı tıklayın:',
        'window_table': 'Pencere Masası',
        'center_table': 'Orta Masalar',
        'booking_details': (
            "Rezervasyonunuz:\n\n"
            "Salon: {hall}\n"
            "Tarih: {date}\n"
            "Saat: {time}\n"
            "Masa: {table_name}\n"
            "Ad: {name}\n"
            "Telefon: {phone}\n"
            "Konuklar: {guests}\n"
            "Tercihler: {preferences}"
        ),

        'booking_confirmation_title': 'Rezervasyonunuz:\n\n',
        'booking_confirmation_hall': 'Salon: {hall}\n',
        'booking_confirmation_date': 'Tarih: {date}\n',
        'booking_confirmation_time': 'Saat: {time}\n',
        'booking_confirmation_table': 'Masa: {table_name}\n',
        'booking_confirmation_name': 'Ad: {name}\n',
        'booking_confirmation_phone': 'Telefon: {phone}\n',
        'booking_confirmation_guests': 'Konuklar: {guests}\n',
        'booking_confirmation_preferences': 'Tercihler: {preferences}\n',

        'share_button': 'Paylaş',
        'main_menu': 'Ana Menü',
        'booking_details_title': ' *Rezervasyon Detayları:*\n\n',
        'booking_details_hall': '• *Salon:* {hall}\n',
        'booking_details_date': '• *Tarih:* {date}\n',
        'booking_details_time': '• *Saat:* {time}\n',
        'booking_details_table': '• *Masa:* {table_name}\n',
        'booking_details_name': '• *Ad:* {name}\n',
        'booking_details_phone': '• *Telefon:* `{phone}`\n',
        'booking_details_guests': '• *Konuklar:* {guests}\n',
        'booking_details_preferences': '• *Tercihler:* {preferences}\n',

        'no_phone': "Telefon numarası yok",
        'no_preferences': 'Hiçbir tercih',
        'skip': 'Atla',
        'confirm_booking': 'Onayla',
        'cancel_booking': 'İptal Et',
        'booking_confirmed': '✅ Rezervasyon onaylandı!',
        'share_prompt': 'Arkadaşlarınızla paylaşmak ister misiniz?',
        'share_button': 'Paylaş',
        'share_message': 'Merhaba! {date} günü saat {time} da {name} adına bir masa rezerve ettim.',
        'reminder_confirmed': 'Rezervasyon onaylandı',
        'reminder_cancelled': 'Rezervasyon iptal edildi',
        'bonus_decline': 'Şimdi değil',
        'timeout_message': 'Oturum zaman aşımına uğradı. Yeniden başlayalım mı?',

        'popular_tables': '{date} tarihli popüler masalar:',
        'peak_hours': '{date} tarihli yoğun saatler:',
        'daily_report': '{date} raporu: {bookings} rezervasyon',

        # Залы
        'hall_1': 'Salon 1',
        'hall_2': 'Salon 2',
        'karaoke_hall': 'Karaoke Salonu',
        'hookah_lounge': 'Nargile Salonu',

        # О нас
        'restaurant_info': 'Restoran Bilgisi',
        'leave_feedback': 'Görüş Bildir',
        'contact_restaurant': 'Restorana Ulaşın',
        'privacy_policy': 'Gizlilik Politikası',
        'view_privacy_policy': 'Gizlilik Politikasını Görüntüle',
        'choose_interest': 'Ne sizi ilgilendiriyor?:',
        'restaurant_info_text': (
            "Restoran: konforlu atmosfer, dünya standartlarında yemekler. Çalışma saatleri: 10:00 - 23:00.\n"
            "Banket siparişleri için: +7 (999) 123-45-67."
        ),
        'write_feedback': 'Görüşünüzü veya önerinizi yazın:',
        'contact_info': 'Yönetici: +7 (999) 123-45-67',
        'privacy_policy_error': 'Üzgünüz, gizlilik politikası yüklenemedi. Lütfen daha sonra tekrar deneyin.',

        # Ошибки
        'date_not_specified': 'Tarih belirtilmedi',
        'video_error': 'Video gönderme hatası',
        'photo_error': 'Fotoğraf gönderme hatası',
        'data_error': '❌ Veri hatası. Lütfen baştan başlatın.',
        'system_error': '⚠️ Sistem hatası!'
    },
    'de': {
        # Основные команды
        'birthday_greeting': 'Alles Gute zum Geburtstag, {name}! ~Feiern Sie diesen Tag mit uns!',
        'bonus_prompt': 'Geben Sie Ihr Geburtsdatum ein, um am Treueprogramm teilzunehmen',
        'bonus_thanks': 'Danke! Komm bald wieder!',
        'privacy_policy_text': 'Bitte bestätigen Sie Ihre Zustimmung zu unserer Datenschutzrichtlinie:\n[Hier lesen](https://drive.google.com/file/d/1rJEzQuIG5kIxLLtyBXHIoawfBwHcpgQN/view?usp=drivesdk)',
        'accept': 'Akzeptieren',
        'welcome': "Willkommen in unserem Restaurant! Mein Name ist Natalie, und ich bin Ihre Hostess. Wählen Sie aus, was Sie interessiert!",
        'choose_language': 'Sprache auswählen:',
        'language_selected': 'Sprache ausgewählt!',
        'language_error': 'Bitte wählen Sie eine Sprache aus den angegebenen Optionen.',

        # Меню
        'main_menu': 'Hauptmenü',
        'book_table': 'Tisch reservieren',
        'menu': 'Menü',
        'about_us': 'Über uns',
        'tour_360': '360°-Tour',
        'menu_categories': 'Kategorie auswählen:',
        'starters': 'Vorspeisen',
        'main_courses': 'Hauptgerichte',
        'drinks': 'Getränke',

        # Бронирование
        'select_hall': 'Saal auswählen',
        'hall_selected': 'Sie haben ausgewählt: {hall}',
        'select_hall_360': 'Wählen Sie einen Saal für die virtuelle Tour aus:',
        'select_date': 'Datum auswählen:',
        'select_table': 'Tisch auswählen:',
        'main_menu': 'Hauptmenü',
        'prev_month': '◀️',
        'next_month': '▶️',
        'days_of_week': ["Mo", "Di", "Mi", "Do", "Fr", "Sa", "So"],
        'months': [
            'Januar', 'Februar', 'März', 'April', 'Mai', 'Juni',
            'Juli', 'August', 'September', 'Oktober', 'November', 'Dezember'
        ],
        'select_time': 'Uhrzeit auswählen:',
        'enter_name': 'Bitte geben Sie Ihren Namen ein:',
        'enter_phone': "Geben Sie Ihre Telefonnummer ein oder klicken Sie auf 'Überspringen':",
        'enter_guests': 'Anzahl der Gäste:',
        'enter_preferences': 'Geben Sie Ihre Wünsche ein oder klicken Sie auf „Überspringen“:',
        'window_table': 'Fensterplatz',
        'center_table': 'Zentrale Tische',
        'booking_details': (
            "Ihre Reservierung:\n\n"
            "Saal: {hall}\n"
            "Datum: {date}\n"
            "Uhrzeit: {time}\n"
            "Tisch: {table_name}\n"
            "Name: {name}\n"
            "Telefon: {phone}\n"
            "Gäste: {guests}\n"
            "Wünsche: {preferences}"
        ),

        'booking_confirmation_title': 'Ihre Reservierung:\n\n',
        'booking_confirmation_hall': 'Saal: {hall}\n',
        'booking_confirmation_date': 'Datum: {date}\n',
        'booking_confirmation_time': 'Uhrzeit: {time}\n',
        'booking_confirmation_table': 'Tisch: {table_name}\n',
        'booking_confirmation_name': 'Name: {name}\n',
        'booking_confirmation_phone': 'Telefon: {phone}\n',
        'booking_confirmation_guests': 'Gäste: {guests}\n',
        'booking_confirmation_preferences': 'Wünsche: {preferences}\n',

        'share_button': 'Teilen',
        'main_menu': 'Hauptmenü',
        'booking_details_title': ' *Reservierungsdetails:*\n\n',
        'booking_details_hall': '• *Saal:* {hall}\n',
        'booking_details_date': '• *Datum:* {date}\n',
        'booking_details_time': '• *Uhrzeit:* {time}\n',
        'booking_details_table': '• *Tisch:* {table_name}\n',
        'booking_details_name': '• *Name:* {name}\n',
        'booking_details_phone': '• *Telefon:* `{phone}`\n',
        'booking_details_guests': '• *Gäste:* {guests}\n',
        'booking_details_preferences': '• *Wünsche:* {preferences}\n',

        'no_phone': "Keine Telefonnummer",
        'no_preferences': 'Keine Wünsche',
        'skip': 'Überspringen',
        'confirm_booking': 'Bestätigen',
        'cancel_booking': 'Abbrechen',
        'booking_confirmed': '✅ Reservierung bestätigt!',
        'share_prompt': 'Möchten Sie mit Freunden teilen?',
        'share_button': 'Teilen',
        'share_message': 'Hallo! Ich habe einen Tisch unter dem Namen {name} am {date} um {time} Uhr gebucht.',
        'reminder_confirmed': 'Buchung bestätigt',
        'reminder_cancelled': 'Buchung storniert',
        'bonus_decline': 'Nicht jetzt',
        'timeout_message': 'Sitzung abgelaufen. Sollen wir neu starten?',

        'popular_tables': 'Beliebte Tische für den {date}:',
        'peak_hours': 'Hauptverkehrszeiten am {date}:',
        'daily_report': 'Bericht für {date}: {bookings} Buchungen',

        # Залы
        'hall_1': 'Saal 1',
        'hall_2': 'Saal 2',
        'karaoke_hall': 'Karaoke-Saal',
        'hookah_lounge': 'Shisha-Lounge',

        # О нас
        'restaurant_info': 'Restaurantinformationen',
        'leave_feedback': 'Feedback hinterlassen',
        'contact_restaurant': 'Restaurant kontaktieren',
        'privacy_policy': 'Datenschutzrichtlinie',
        'view_privacy_policy': 'Datenschutzrichtlinie anzeigen',
        'choose_interest': 'Wählen Sie Ihr Interesse aus:',
        'restaurant_info_text': (
            "Restaurant: gemütliche Atmosphäre, weltklasse Küche. Öffnungszeiten: von 10:00 bis 23:00.\n"
            "Für Bankettskontakte: +7 (999) 123-45-67."
        ),
        'write_feedback': 'Schreiben Sie Ihr Feedback oder Ihren Wunsch:',
        'contact_info': 'Administrator: +7 (999) 123-45-67',
        'privacy_policy_error': 'Entschuldigung, wir konnten die Datenschutzrichtlinie nicht laden. Bitte versuchen Sie es später erneut.',

        # Fehler
        'date_not_specified': 'Datum nicht angegeben',
        'video_error': 'Video-Sende-Fehler',
        'photo_error': 'Foto-Sende-Fehler',
        'data_error': '❌ Datenfehler. Bitte fangen Sie von vorne an.',
        'system_error': '⚠️ Systemfehler!'
    },
    'ar': {
        # الأوامر الرئيسية
        'birthday_greeting': '!عيد ميلاد سعيد، {name} ~احتفل بهذا اليوم معنا!',
        'bonus_prompt': 'للانضمام إلى برنامج الولاء، أدخل تاريخ ميلادك',
        'bonus_thanks': 'شكرًا! نراك قريبًا!',    
        'privacy_policy_text': 'يرجى تأكيد موافقتك على سياسة الخصوصية الخاصة بنا:\n[اقرأ هنا](https://drive.google.com/file/d/1rJEzQuIG5kIxLLtyBXHIoawfBwHcpgQN/view?usp=drivesdk)',
        'accept': 'قبول',
        'welcome': "مرحبًا بكم في مطعمنا! اسمي ناتالي، وأنا مضيفة لكم. اختر ما يثير اهتمامك!",
        'choose_language': 'اختر اللغة:',
        'language_selected': 'تم اختيار اللغة!',
        'language_error': 'يرجى اختيار لغة من الخيارات المقدمة.',

        # القائمة
        'main_menu': 'القائمة الرئيسية',
        'book_table': 'احجز طاولة',
        'menu': 'القائمة',
        'about_us': 'معلومات عنا',
        'tour_360': 'جولة 360 درجة',
        'menu_categories': 'اختر الفئة:',
        'starters': 'المقبلات',
        'main_courses': 'الأطباق الرئيسية',
        'drinks': 'المشروبات',

        # الحجز
        'select_hall': 'اختر القاعة',
        'hall_selected': 'لقد اخترت: {hall}',
        'select_hall_360': 'اختر القاعة للجولة الافتراضية:',
        'select_date': 'اختر التاريخ:',
        'select_table': 'اختر الطاولة:',
        'main_menu': 'القائمة الرئيسية',
        'prev_month': '◀️',
        'next_month': '▶️',
        'days_of_week': ["الاثنين", "الثلاثاء", "الأربعاء", "الخميس", "الجمعة", "السبت", "الأحد"],
        'months': [
            'يناير', 'فبراير', 'مارس', 'أبريل', 'مايو', 'يونيو',
            'يوليو', 'أغسطس', 'سبتمبر', 'أكتوبر', 'نوفمبر', 'ديسمبر'
        ],
        'select_time': 'اختر الوقت:',
        'enter_name': 'يرجى إدخال اسمك:',
        'enter_phone': "أدخل رقم هاتفك أو اضغط على 'تخطي':",
        'enter_guests': 'عدد الضيوف:',
        'enter_preferences': 'أدخل التفضيلات أو انقر على "تخطي":',
        'window_table': 'طاولة النافذة',
        'center_table': 'طاولات المركز',
        'booking_details': (
            "حجوزتك:\n\n"
            "القاعة: {hall}\n"
            "التاريخ: {date}\n"
            "الوقت: {time}\n"
            "الطاولة: {table_name}\n"
            "الاسم: {name}\n"
            "الهاتف: {phone}\n"
            "عدد الضيوف: {guests}\n"
            "التفضيلات: {preferences}"
        ),

        'booking_confirmation_title': 'حجوزتك:\n\n',
        'booking_confirmation_hall': 'القاعة: {hall}\n',
        'booking_confirmation_date': 'التاريخ: {date}\n',
        'booking_confirmation_time': 'الوقت: {time}\n',
        'booking_confirmation_table': 'الطاولة: {table_name}\n',
        'booking_confirmation_name': 'الاسم: {name}\n',
        'booking_confirmation_phone': 'الهاتف: {phone}\n',
        'booking_confirmation_guests': 'عدد الضيوف: {guests}\n',
        'booking_confirmation_preferences': 'التفضيلات: {preferences}\n',

        'share_button': 'شارك',
        'main_menu': 'القائمة الرئيسية',
        'booking_details_title': ' *تفاصيل الحجز:*\n\n',
        'booking_details_hall': '• *القاعة:* {hall}\n',
        'booking_details_date': '• *التاريخ:* {date}\n',
        'booking_details_time': '• *الوقت:* {time}\n',
        'booking_details_table': '• *الطاولة:* {table_name}\n',
        'booking_details_name': '• *الاسم:* {name}\n',
        'booking_details_phone': '• *الهاتف:* `{phone}`\n',
        'booking_details_guests': '• *عدد الضيوف:* {guests}\n',
        'booking_details_preferences': '• *التفضيلات:* {preferences}\n',

        'no_phone': "لا يوجد رقم هاتف",
        'no_preferences': 'لا توجد تفضيلات',
        'skip': 'تخطي',
        'confirm_booking': 'تأكيد',
        'cancel_booking': 'إلغاء',
        'booking_confirmed': '✅ تم تأكيد الحجز!',
        'share_prompt': 'هل تريد مشاركة مع الأصدقاء؟',
        'share_button': 'شارك',
        'share_message': 'مرحباً! حجزت طاولة باسم {name} في {date} الساعة {time}.',
        'reminder_confirmed': 'تم تأكيد الحجز',
        'reminder_cancelled': 'تم إلغاء الحجز',
        'bonus_decline': 'ليس الآن',
        'timeout_message': 'انتهت الجلسة. هل نبدأ من جديد؟',

        'popular_tables': 'الطاولات الشائعة ليوم {date}:',
        'peak_hours': 'ساعات الذروة ليوم {date}:',
        'daily_report': 'تقرير يوم {date}: {bookings} حجز',

        'hall_1': 'القاعة 1',
        'hall_2': 'القاعة 2',
        'karaoke_hall': 'قاعة كاريوكي',
        'hookah_lounge': 'صالون الشيشة',

        # عنا
        'restaurant_info': 'معلومات عن المطعم',
        'leave_feedback': 'أترك تعليقًا',
        'contact_restaurant': 'تواصل مع المطعم',
        'privacy_policy': 'سياسة الخصوصية',
        'view_privacy_policy': 'عرض سياسة الخصوصية',
        'choose_interest': 'اختر ما يثير اهتمامك:',
        'restaurant_info_text': (
            "المطعم: جو دافئ ومطبخ عالمي. ساعات العمل: من 10:00 إلى 23:00.\n"
            "للطلبات الخاصة بالحفلات: +7 (999) 123-45-67."
        ),
        'write_feedback': 'اكتب تعليقك أو رغبتك:',
        'contact_info': 'المدير: +7 (999) 123-45-67',
        'privacy_policy_error': 'عذرًا، لم نتمكن من تحميل سياسة الخصوصية. يرجى المحاولة لاحقًا.',

        # الأخطاء
        'date_not_specified': 'لم يتم تحديد التاريخ',
        'video_error': 'خطأ في إرسال الفيديو',
        'photo_error': 'خطأ في إرسال الصورة',
        'data_error': '❌ خطأ في البيانات. يرجى البدء من جديد.',
        'system_error': '⚠️ خطأ في النظام!'
    },
    'zh': {
        # Основные команды
        'birthday_greeting': '{name}，生日快乐！~和我们一起庆祝这个特别的日子吧!',
        'bonus_prompt': '要加入我们的忠诚计划，请输入您的出生日期',
        'bonus_thanks': '谢谢！欢迎再次光临！',
        'privacy_policy_text': '请确认您同意我们的隐私政策：\n[点击阅读](https://drive.google.com/file/d/1rJEzQuIG5kIxLLtyBXHIoawfBwHcpgQN/view?usp=drivesdk)',
        'accept': '接受',
        'welcome': '欢迎光临我们的餐厅！我叫娜塔莉，我是您的女招待。选择您感兴趣的内容!',
        'choose_language': '请选择语言：',
        'language_selected': '语言已选择！',
        'language_error': '请从提供的选项中选择语言。',

        # Меню
        'main_menu': '主菜单',
        'book_table': '预订餐桌',
        'menu': '菜单',
        'about_us': '关于我们',
        'tour_360': '360° 虚拟游览',
        'menu_categories': '请选择类别：',
        'starters': '开胃菜',
        'main_courses': '主菜',
        'drinks': '饮品',

        # Бронирование
        'select_hall': '选择大厅',
        'hall_selected': '您选择了：{hall}',
        'select_hall_360': '请选择虚拟游览的厅：',
        'select_date': '请选择日期：',
        'select_table': '请选择餐桌：',
        'main_menu': '主菜单',
        'prev_month': '◀️',
        'next_month': '▶️',
        'days_of_week': ["周一", "周二", "周三", "周四", "周五", "周六", "周日"],
        'months': [
            '一月', '二月', '三月', '四月', '五月', '六月',
            '七月', '八月', '九月', '十月', '十一月', '十二月'
        ],
        'select_time': '请选择时间：',
        'enter_name': '请输入您的姓名：',
        'enter_phone': "请输入您的电话号码或点击'跳过':",
        'enter_guests': '请输入客人数量：',
        'enter_preferences': '请输入您的需求或点击“跳过”：',
        'window_table': '窗边桌',
        'center_table': '中央桌',
        'booking_details': (
            "您的预订信息：\n\n"
            "厅：{hall}\n"
            "日期：{date}\n"
            "时间：{time}\n"
            "餐桌：{table_name}\n"
            "姓名：{name}\n"
            "电话：{phone}\n"
            "客人：{guests}\n"
            "需求：{preferences}"
        ),
        'booking_confirmation_title': '您的预订信息：\n\n',
        'booking_confirmation_hall': '厅：{hall}\n',
        'booking_confirmation_date': '日期：{date}\n',
        'booking_confirmation_time': '时间：{time}\n',
        'booking_confirmation_table': '餐桌：{table_name}\n',
        'booking_confirmation_name': '姓名：{name}\n',
        'booking_confirmation_phone': '电话：{phone}\n',
        'booking_confirmation_guests': '客人：{guests}\n',
        'booking_confirmation_preferences': '需求：{preferences}\n',

        'share_button': '分享',
        'main_menu': '主菜单',
        'booking_details_title': ' *预订详情：*\n\n',
        'booking_details_hall': '• *厅：* {hall}\n',
        'booking_details_date': '• *日期：* {date}\n',
        'booking_details_time': '• *时间：* {time}\n',
        'booking_details_table': '• *餐桌：* {table_name}\n',
        'booking_details_name': '• *姓名：* {name}\n',
        'booking_details_phone': '• *电话：* `{phone}`\n',
        'booking_details_guests': '• *客人：* {guests}\n',
        'booking_details_preferences': '• *需求：* {preferences}\n',

        'no_phone': "无电话号码",
        'no_preferences': '无需求',
        'skip': '跳过',
        'confirm_booking': '确认',
        'cancel_booking': '取消',
        'booking_confirmed': '✅ 预订已确认！',
        'share_prompt': '想与朋友分享吗？',
        'share_button': '分享',
        'share_message': '你好！我预订了{name}的餐桌，时间是{date}的{time}。',
        'reminder_confirmed': '预订已确认',
        'reminder_cancelled': '预订已取消',
        'bonus_decline': '现在不要',
        'timeout_message': '会话超时。我们重新开始吗？',

        'popular_tables': '{date}的受欢迎餐桌:',
        'peak_hours': '{date}的高峰时段:',
        'daily_report': '{date}报告: {bookings}个预订',

        # Залы
        'hall_1': '厅 1',
        'hall_2': '厅 2',
        'karaoke_hall': '卡拉OK厅',
        'hookah_lounge': '水烟厅',

        # О нас
        'restaurant_info': '餐厅简介',
        'leave_feedback': '留下反馈',
        'contact_restaurant': '联系餐厅',
        'privacy_policy': '隐私政策',
        'view_privacy_policy': '查看隐私政策',
        'choose_interest': '请选择您感兴趣的内容：',
        'restaurant_info_text': (
            "餐厅：舒适的氛围，世界级的美食。营业时间：10:00 至 23:00。\n"
            "预订宴会：+7 (999) 123-45-67。"
        ),
        'write_feedback': '请写下您的反馈或建议：',
        'contact_info': '管理员：+7 (999) 123-45-67',
        'privacy_policy_error': '抱歉，无法加载隐私政策。请稍后再试。',

        # Ошибки
        'date_not_specified': '日期未指定',
        'video_error': '视频发送错误',
        'photo_error': '照片发送错误',
        'data_error': '❌ 数据错误。请重新开始。',
        'system_error': '⚠️ 系统错误！'
    }
}

def get_text(key, lang='ru', **kwargs):
    """Локализация с поддержкой форматирования"""
    # Получаем словарь для выбранного языка, если он существует, иначе используем русский
    language_dict = LANGUAGES.get(lang, LANGUAGES['ru'])
    # Получаем шаблон текста по ключу, если он существует, иначе возвращаем сам ключ
    template = language_dict.get(key, key)
    # Логирование для отладки
    logging.debug(f"Локализация: ключ={key}, язык={lang}, результат={template}")
    # Форматируем текст, если переданы аргументы
    return template.format(**kwargs) if kwargs else template

# Создаем алиас для обратной совместимости
_ = get_text
