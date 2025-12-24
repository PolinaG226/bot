
from telebot import types
import telebot
import os

TOKEN = os.getenv("BOT_TOKEN")
bot = telebot.TeleBot(TOKEN)

@bot.message_handler(commands=['start'])
def start(message):
    bot.send_message(message.chat.id, "Бот работает 🚀")

bot.polling(none_stop=True)

# Базовые пути к папкам
BASE_PATH = 'эор'
CSP_PATH = os.path.join(BASE_PATH, 'КСП')
PRESENTATIONS_PATH = os.path.join(BASE_PATH, 'Презентации')

# Данные о разделах для 9 класса
CLASS_9_SECTIONS = {
    '1': 'Работа с информацией',
    '2': 'Выбираем компьютер',
    '3': 'База данных',
    '4': 'Массив данных',
    '5': 'Создание 2d игры на языке программирования Python'
}

# Темы для каждого раздела
SECTION_TOPICS = {
    '1': [
        'Свойства информации',
        'Совместная работа с документами',
        'Сетевой этикет'
    ],
    '2': [
        'Конфигурация компьютера',
        'Выбор программного обеспечения',
        'Проектная работа "Расчет стоимости компьютера"'
    ],
    '3': [
        'База данных',
        'Создание базы данных в электронных таблицах Excel',
        'Сортировка данных',
        'Фильтрация данных',
        'Фильтрация данных с расширенным фильтром'
    ],
    '4': [
        'Одномерный массив',
        'Ввод и вывод данных в одномерном массиве',
        'Поиск элемента с заданными свойствами',
        'Решение задач на одномерные массивы',
        'Перестановка элементов',
        'Сортировка',
        'Удаление и вставка элементов',
        'Двумерный массив',
        'Основные параметры двумерного массива',
        'Творческо-практическая работа по использованию одномерных и двумерных массивов'
    ],
    '5': [
        'PyGame. Библиотека PyGame',
        'Задний фон и персонажи игры',
        'Выбор персонажей игры',
        'Анимирование персонажей',
        'Управление персонажем с клавиатуры',
        'Программирование условий. Игра футболист'
    ]
}

# Хранение состояний пользователей
user_data = {}


# Команда /start
@bot.message_handler(commands=['start'])
def send_welcome(message):
    markup = types.InlineKeyboardMarkup()
    start_button = types.InlineKeyboardButton("🚀 НАЧАТЬ", callback_data='start_selection')
    markup.add(start_button)

    welcome_text = """👋 Добро пожаловать в CyberStep_Bot!
Я — твой персональный помощник для учителей 👩‍🏫

📚 Здесь ты найдёшь:
🔹 Готовые КТП и КСП по предметам
🔹 Презентации и методические материалы
🔹 Дидактические и раздаточные материалы

🚀 Упростим подготовку к урокам вместе!

Нажмите кнопку НАЧАТЬ для выбора материалов:"""

    bot.send_message(message.chat.id, welcome_text, reply_markup=markup)

    user_data[message.chat.id] = {
        'material_type': None,
        'class': None,
        'section': None,
        'topic': None
    }


# Обработчик inline-кнопок
@bot.callback_query_handler(func=lambda call: True)
def handle_callback(call):
    chat_id = call.message.chat.id

    if chat_id not in user_data:
        user_data[chat_id] = {
            'material_type': None,
            'class': None,
            'section': None,
            'topic': None
        }

    if call.data == 'start_selection':
        show_material_selection(chat_id, call.message.message_id)

    elif call.data in ['КТП', 'КСП', 'Презентации']:
        user_data[chat_id]['material_type'] = call.data
        user_data[chat_id]['class'] = None
        user_data[chat_id]['section'] = None
        user_data[chat_id]['topic'] = None
        show_class_selection(chat_id, call.message.message_id)

    elif call.data == '9 класс':
        user_data[chat_id]['class'] = '9'
        show_section_selection(chat_id, call.message.message_id)

    elif call.data.startswith('section_'):
        section_num = call.data.split('_')[1]
        user_data[chat_id]['section'] = section_num
        show_topic_selection(chat_id, call.message.message_id, section_num)

    elif call.data.startswith('topic_'):
        parts = call.data.split('_')
        if len(parts) >= 3:
            section_num = parts[1]
            topic_index = parts[2]

            topics = SECTION_TOPICS.get(section_num, [])
            if topics and 0 <= int(topic_index) < len(topics):
                topic = topics[int(topic_index)]
                user_data[chat_id]['topic'] = topic
                send_material(chat_id, call.message.message_id)

    elif call.data == 'back_to_materials':
        show_material_selection(chat_id, call.message.message_id)

    elif call.data == 'back_to_classes':
        show_class_selection(chat_id, call.message.message_id)

    elif call.data == 'back_to_sections':
        show_section_selection(chat_id, call.message.message_id)

    elif call.data == 'back_to_topics':
        section_num = user_data[chat_id].get('section')
        if section_num:
            show_topic_selection(chat_id, call.message.message_id, section_num)


# Функция показа выбора материала
def show_material_selection(chat_id, message_id=None):
    markup = types.InlineKeyboardMarkup(row_width=1)

    btn_ktp = types.InlineKeyboardButton("📋 КТП", callback_data='КТП')
    btn_csp = types.InlineKeyboardButton("📘 КСП", callback_data='КСП')
    btn_presentations = types.InlineKeyboardButton("📊 Презентации", callback_data='Презентации')

    markup.add(btn_ktp, btn_csp, btn_presentations)

    if message_id:
        bot.edit_message_text(
            "👇 Выберите тип материала:",
            chat_id,
            message_id,
            reply_markup=markup
        )
    else:
        bot.send_message(chat_id, "👇 Выберите тип материала:", reply_markup=markup)


# Функция показа выбора класса
def show_class_selection(chat_id, message_id):
    markup = types.InlineKeyboardMarkup(row_width=1)

    material_type = user_data[chat_id]['material_type']
    btn_class9 = types.InlineKeyboardButton("9 класс", callback_data='9 класс')
    btn_back = types.InlineKeyboardButton("⬅️ Назад", callback_data='back_to_materials')

    markup.add(btn_class9, btn_back)

    bot.edit_message_text(
        f"Выбран: {material_type}\n\nВыберите класс:",
        chat_id,
        message_id,
        reply_markup=markup
    )


# Функция показа выбора раздела
def show_section_selection(chat_id, message_id):
    markup = types.InlineKeyboardMarkup(row_width=1)

    material_type = user_data[chat_id]['material_type']

    buttons = []
    for num, name in CLASS_9_SECTIONS.items():
        btn = types.InlineKeyboardButton(
            f"📁 Раздел {num}: {name}",
            callback_data=f'section_{num}'
        )
        buttons.append(btn)

    for btn in buttons:
        markup.add(btn)

    btn_back = types.InlineKeyboardButton("⬅️ Назад", callback_data='back_to_classes')
    markup.add(btn_back)

    bot.edit_message_text(
        f"Выбран: {material_type} | 9 класс\n\nВыберите раздел:",
        chat_id,
        message_id,
        reply_markup=markup
    )


# Функция показа выбора темы
def show_topic_selection(chat_id, message_id, section_num):
    markup = types.InlineKeyboardMarkup(row_width=1)

    material_type = user_data[chat_id]['material_type']
    section_name = CLASS_9_SECTIONS.get(section_num, f"Раздел {section_num}")
    topics = SECTION_TOPICS.get(section_num, [])

    for i, topic in enumerate(topics):
        btn = types.InlineKeyboardButton(
            f"📄 {topic}",
            callback_data=f'topic_{section_num}_{i}'
        )
        markup.add(btn)

    btn_back = types.InlineKeyboardButton("⬅️ Назад к разделам", callback_data='back_to_sections')
    markup.add(btn_back)

    bot.edit_message_text(
        f"Выбран: {material_type} | 9 класс | {section_name}\n\nВыберите тему:",
        chat_id,
        message_id,
        reply_markup=markup
    )


# Функция отправки материала - ОСНОВНОЕ ИЗМЕНЕНИЕ ЗДЕСЬ
def send_material(chat_id, message_id):
    user_state = user_data[chat_id]

    material_type = user_state['material_type']
    class_num = user_state['class']
    section_num = user_state['section']
    topic = user_state['topic']

    # Определяем путь к папке в зависимости от типа материала
    if material_type == 'КСП':
        base_folder = CSP_PATH
    elif material_type == 'Презентации':
        base_folder = PRESENTATIONS_PATH
    elif material_type == 'КТП':
        base_folder = os.path.join(BASE_PATH, 'КТП')
    else:
        base_folder = BASE_PATH

    # Формируем путь к файлу
    section_name = CLASS_9_SECTIONS.get(section_num, f"Раздел {section_num}")
    # Заменяем недопустимые символы в названии папки
    safe_section_name = section_name.replace(':', '_').replace('/', '_')
    section_folder = f"Раздел {section_num}_{safe_section_name}"

    # Полный путь к папке раздела
    folder_path = os.path.join(base_folder, section_folder)

    # Создаем клавиатуру для дальнейших действий
    markup = types.InlineKeyboardMarkup(row_width=1)
    btn_new_topic = types.InlineKeyboardButton("📝 Выбрать другую тему", callback_data='back_to_topics')
    btn_new_section = types.InlineKeyboardButton("📁 Выбрать другой раздел", callback_data='back_to_sections')
    btn_new_material = types.InlineKeyboardButton("🔄 Выбрать другой материал", callback_data='back_to_materials')
    markup.add(btn_new_topic, btn_new_section, btn_new_material)

    # Проверяем существование папки
    if not os.path.exists(folder_path):
        bot.edit_message_text(
            f"❌ Папка не найдена:\n{folder_path}\n\n"
            f"📋 Тип: {material_type}\n"
            f"👨‍🎓 Класс: {class_num}\n"
            f"📁 Раздел: {section_name}\n"
            f"📄 Тема: {topic}",
            chat_id,
            message_id,
            reply_markup=markup
        )
        return

    # Ищем файл с названием, совпадающим с темой
    found_files = []

    # Список возможных расширений файлов
    file_extensions = ['.doc', '.docx', '.ppt', '.pptx', '.pdf', '.txt', '.xls', '.xlsx']

    # Проверяем каждый файл в папке
    for filename in os.listdir(folder_path):
        file_path = os.path.join(folder_path, filename)

        # Проверяем, что это файл (а не папка)
        if os.path.isfile(file_path):
            # Получаем имя файла без расширения
            file_name_without_ext = os.path.splitext(filename)[0]

            # Сравниваем имя файла с темой (без учета регистра и лишних пробелов)
            if file_name_without_ext.strip().lower() == topic.strip().lower():
                found_files.append((filename, file_path))

    # Если файл с точным названием не найден, ищем частичное совпадение
    if not found_files:
        for filename in os.listdir(folder_path):
            file_path = os.path.join(folder_path, filename)

            if os.path.isfile(file_path):
                file_name_without_ext = os.path.splitext(filename)[0]

                # Разбиваем тему на слова и ищем совпадения
                topic_words = topic.lower().split()
                file_words = file_name_without_ext.lower().split()

                # Проверяем, есть ли значительная часть темы в названии файла
                common_words = set(topic_words) & set(file_words)
                if len(common_words) >= 1:  # Хотя бы одно общее слово
                    found_files.append((filename, file_path))

    if found_files:
        # Отправляем сообщение о найденных файлах
        bot.edit_message_text(
            f"✅ Найден файл по теме:\n\n"
            f"📋 Тип: {material_type}\n"
            f"👨‍🎓 Класс: {class_num}\n"
            f"📁 Раздел: {section_name}\n"
            f"📄 Тема: {topic}\n\n"
            f"📎 Отправляю файл...",
            chat_id,
            message_id,
            reply_markup=markup
        )

        # Отправляем файл
        for filename, file_path in found_files:
            try:
                with open(file_path, 'rb') as f:
                    # Определяем тип файла по расширению для красивого описания
                    ext = os.path.splitext(filename)[1].lower()

                    if ext in ['.ppt', '.pptx']:
                        file_type = "Презентация"
                        icon = "📊"
                    elif ext in ['.doc', '.docx']:
                        file_type = "Документ"
                        icon = "📋"
                    elif ext == '.pdf':
                        file_type = "PDF-документ"
                        icon = "📕"
                    elif ext in ['.xls', '.xlsx']:
                        file_type = "Таблица"
                        icon = "📈"
                    else:
                        file_type = "Файл"
                        icon = "📎"

                    # Отправляем файл
                    bot.send_document(
                        chat_id,
                        f,
                        caption=f"{icon} {file_type}: {filename}\n"
                                f"📁 Раздел: {section_name}\n"
                                f"📄 Тема: {topic}"
                    )

            except Exception as e:
                error_msg = f"❌ Ошибка при отправке файла {filename}: {str(e)}"
                bot.send_message(chat_id, error_msg)

    else:
        # Если файлы не найдены, показываем содержимое папки для отладки
        folder_contents = os.listdir(folder_path)
        files_list = "\n".join(folder_contents) if folder_contents else "Папка пуста"

        bot.edit_message_text(
            f"❌ Файл по теме '{topic}' не найден\n\n"
            f"📋 Тип: {material_type}\n"
            f"👨‍🎓 Класс: {class_num}\n"
            f"📁 Раздел: {section_name}\n"
            f"📄 Тема: {topic}\n\n"
            f"📂 Файлы в папке:\n{files_list}\n\n"
            f"💡 Убедитесь, что файл имеет такое же название, как тема",
            chat_id,
            message_id,
            reply_markup=markup
        )


# Обработчик текстовых сообщений
@bot.message_handler(func=lambda message: True)
def handle_text(message):
    if message.text == '/start':
        send_welcome(message)
    else:
        bot.send_message(
            message.chat.id,
            "Используйте команду /start для начала работы с ботом",
            reply_markup=types.ReplyKeyboardRemove()
        )


# Запуск бота
if __name__ == '__main__':
    print("✅ Бот запущен и готов к работе!")
    print("⏳ Ожидание сообщений...")
    bot.polling(none_stop=True)
