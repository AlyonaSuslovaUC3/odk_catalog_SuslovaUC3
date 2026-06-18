import sqlite3
connection = sqlite3.connect('database.db')
cursor = connection.cursor()

# Таблица ролей
cursor.execute('''
CREATE TABLE IF NOT EXISTS roles (
    role_id INTEGER PRIMARY KEY AUTOINCREMENT,
    role_name TEXT NOT NULL,
    description TEXT
)
''')
# Таблица пользователей
cursor.execute('''
CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY AUTOINCREMENT,
    role_id INTEGER,
    login TEXT NOT NULL UNIQUE,
    email TEXT NOT NULL UNIQUE,
    password TEXT NOT NULL,
    registration_date TEXT,
    status TEXT,
    FOREIGN KEY (role_id)
    REFERENCES roles(role_id)
)
''')
# Добавление админа
cursor.execute('''
INSERT INTO users (
    role_id,
    login,
    email,
    password,
    registration_date,
    status
)
VALUES (
    1,
    'admin',
    'admin@odk.ru',
    'admin123',
    datetime('now'),
    'active'
)
''')
# Таблица категорий
cursor.execute('''
CREATE TABLE IF NOT EXISTS categories (
    category_id INTEGER PRIMARY KEY AUTOINCREMENT,
    category_name TEXT NOT NULL,
    description TEXT
)
''')
# Таблица продуктов
cursor.execute('''
CREATE TABLE IF NOT EXISTS products (
    product_id INTEGER PRIMARY KEY AUTOINCREMENT,
    category_id INTEGER,
    product_name TEXT NOT NULL,
    development_status TEXT,
    description TEXT,
    FOREIGN KEY (category_id)
    REFERENCES categories(category_id)
)
''')
# Добавление ролей
cursor.execute('''
INSERT INTO roles (role_name, description)
VALUES
('admin', 'Администратор системы'),
('user', 'Обычный пользователь')
''')

# Категории
cursor.execute('''
INSERT INTO categories (
    category_name,
    description
)
VALUES
(   'Турбовентиляторные двигатели', 'Авиационные двигатели'),
(   'Турбовинтовые двигатели', 'Авиационные двигатели'),
(   'Турбовальные двигатели', 'Авиационные двигатели')
''')
# Продукты
cursor.execute('''
INSERT INTO products (
    category_id,
    product_name,
    development_status,
    description
)
VALUES (
    1,
    'ПД-14',
    'Серийное производство',
    'Двигатели в классе тяги 14 000 кгс для самолетов МС-21'
),
(
    1,
    'ПД-8',
    'Прохождение комплекса испытаний',
    'Двигатели в классе тяги 8 000 кгс для самолетов SJ-100 и самолетов-амфибий Бе-200'
),
(
    1,
    'ПС-90А',
    'Производство и техническое обслуживание',
    'Двухконтурный двигатель со взлетной тягой до 16 000 кгс для среднемагистральных самолетов Ту-204/214 и дальнемагистральных самолетов Ил-96'
),
(
    1,
    'ПД-26/35',
    'На стадии разработки для дальнейшей интеграции в продуктовую линейку',
    'Двигатели в классе тяги до 35 000 кгс для применения в составе перспективных широкофюзеляжных дальнемагистральных самолетов'
),
(
    2,
    'ТВ7-117СТ-01/02',
    'Летно-конструкторские испытания самолета Ил-114',
    'Двигатели в классе мощности 3 000 л.с. для самолетов Ил-114 и ТВРС-44 Ладога'
),
(
    2,
    'ВК-1600С',
    'На стадии разработки для дальнейшей интеграции в продуктовую линейку',
    'Двигатели в классе мощности 1 600 л.с. для применения в составе перспективных самолетов местных воздушных линий'
),
(
    3,
    'ТВ3-117В/ВК-2500',
    'Поставка заказчикам на российском рынке',
    'Двигатели в классе мощности 2 500 л.с. для вертолетов Ми-8/17/24/28/35, Ка-52'
),
(
    3,
    'ТВ7-117В',
    'Поставка заказчикам',
    'Двигатели в классе мощности 3 000 л.с. для вертолетов Ми-38'
),
(
    3,
    'ВК-650В',
    'Производство в целях импортозамещения',
    'Двигатели в классе мощности 600-700 л.с. Летные испытания вертолета Ми-34. Изготовление для замены двигателей PW-207К и Arrius2G на вертолетах Ансат и Ка-226Т'
),
(
    3,
    'ВК-1600В',
    'Производство в целях импортозамещения',
    'Изготовление для замены двигателя Ardiden3G на вертолете Ка-62')
''')

connection.commit()
connection.close()
print("База данных успешно создана.")