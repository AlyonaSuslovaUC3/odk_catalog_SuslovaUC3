from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    session
)

import sqlite3

app = Flask(__name__)
app.secret_key = 'super_secret_key'
def get_db_connection():
    connection = sqlite3.connect('database.db')
    connection.row_factory = sqlite3.Row
    return connection

@app.route('/audit_log')
def audit_log():
    if session['role'] != 'admin':
        return '<h2>Доступ запрещен</h2>'
    
    connection = get_db_connection()
    logs = connection.execute(
        '''
        SELECT
            audit_log.*,
            users.login
        FROM audit_log
        LEFT JOIN users
            ON audit_log.user_id = users.user_id
        ORDER BY created_at DESC
        '''
    ).fetchall()
    connection.close()
    return render_template('audit_log_odk.html', logs=logs)

def write_log(user_id, action, status):
    connection = get_db_connection()
    connection.execute(
        '''
        INSERT INTO audit_log (
            user_id,
            action,
            status
        ) VALUES (?, ?, ?)
        ''',
        (
            user_id,
            action,
            status
        )
    )
    connection.commit()
    connection.close()

@app.route('/')
def home():
    return render_template('index_odk.html')

@app.route('/restore_password', methods=['GET', 'POST'])
def restore_password():
    message = None
    if request.method == "POST":
        email = request.form['email']
        login = request.form['login']
        new_password = request.form['new_password']

        if not email or not login or not new_password:
            return render_template('restore_password_odk.html', message='Все поля обязательны для заполнения')
        
        connection = get_db_connection()

        user = connection.execute(
            '''
            SELECT * FROM users
            WHERE email = ?
            AND login = ?
            ''',
            (
                email,
                login
            )
        ).fetchone()
        if user:
            connection.execute(
                '''
                UPDATE users
                SET password = ?
                WHERE user_id = ?
                ''',
                (
                    new_password,
                    user['user_id']
                )
            )
            connection.commit()
            write_log(
                user['user_id'], 'Восстановление пароля', 'Успешно'
            )
            connection.close()
            return redirect(url_for('login'))
        else:
            connection.close()
        
            return render_template('restore_password_odk.html', message='Неверный email или логин')
    return render_template('restore_password_odk.html', message=None)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        login = request.form['login']
        password = request.form['password']
        connection = get_db_connection()

        user = connection.execute(
            '''
            SELECT users.*, roles.role_name
            FROM users
            JOIN roles
            ON users.role_id = roles.role_id
            WHERE login = ?
            AND password = ?
            ''',
            (login, password)
        ).fetchone()
        connection.close()

        if user:
            session['user_id'] = user['user_id']
            session['login'] = user['login']
            session['role'] = user['role_name']
            write_log(
            session['user_id'], 'Вход в систему', 'Успешно'
            )
            if user['role_name'] == 'admin':
                return redirect(url_for('admin'))
            return redirect(url_for('catalog'))
        
        write_log(
            None, 'Попытка входа', 'Ошибка'
        )
        return '''
            <style>
                body {
                    margin: 0;
                    padding: 0;
                    font-family: "Segoe UI", Arial, sans-serif;
                    font-weight: bold;
                    color: #333;
                    background-color: #f4f6f9;
                }
                header {
                    background: linear-gradient(135deg, #851f1f, #b62a2a);
                    padding: 100px 0 40px 30px;
                    margin: 0 0 60px 0;
                    box-shadow: 0 2px 10px rgba(0,0,0,0.15);
                }
                div {
                    margin: 0 auto;
                    text-align: center;
                    background: white;
                    padding: 30px;
                    border-radius: 15px;
                    box-shadow: 0 3px 15px rgba(0,0,0,0.08);
                    max-width: 500px;
                }
                a {
                    color: white;
                    text-decoration: none;
                    margin: 0 15px 0 0;
                    font-weight: bold;
                }
                a:hover {
                    text-decoration: underline;
                }
            </style>
            <header>
                <a href="/login">Назад</a>
            </header>
            <div>Неверный логин или пароль</div>
        '''
    return render_template('login_odk.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        login = request.form['login']
        email = request.form['email']
        password = request.form['password']
        connection = get_db_connection()

        existing_user = connection.execute(
            '''
            SELECT * FROM users
            WHERE login = ?
            OR email = ?
            ''',
            (login, email)
        ).fetchone()

        if existing_user:
            write_log(
            existing_user['user_id'], 'Регистрация пользователя', 'Ошибка'
            )
            connection.close()
            return '''
                <style>
                    body {
                        margin: 0;
                        padding: 0;
                        font-family: "Segoe UI", Arial, sans-serif;
                        font-weight: bold;
                        color: #333;
                        background-color: #f4f6f9;
                    }
                    header {
                        background: linear-gradient(135deg, #851f1f, #b62a2a);
                        padding: 100px 0 40px 30px;
                        margin: 0 0 60px 0;
                        box-shadow: 0 2px 10px rgba(0,0,0,0.15);
                    }
                    div {
                        margin: 0 auto;
                        text-align: center;
                        background: white;
                        padding: 30px;
                        border-radius: 15px;
                        box-shadow: 0 3px 15px rgba(0,0,0,0.08);
                        max-width: 500px;
                    }
                    a {
                        color: white;
                        text-decoration: none;
                        margin: 0 15px 0 0;
                        font-weight: bold;
                    }
                    a:hover {
                        text-decoration: underline;
                    }
                </style>
                <header>
                    <a href="/login">Назад</a>
                </header>
                <div>Пользователь уже существует</div>
            '''
        connection.execute(
            '''
            INSERT INTO users (
                role_id,
                login,
                email,
                password,
                registration_date,
                status
            )
            VALUES (?, ?, ?, ?, datetime('now'), ?)
            ''',
            (
                2,
                login,
                email,
                password,
                'active'
            )
        )
        connection.commit()

        new_user = connection.execute(
            '''
            SELECT user_id
            FROM users
            WHERE login = ?
            ''',
            (login,)
        ).fetchone()
        if new_user:
            write_log(
                new_user['user_id'], 'Регистрация пользователя', 'Успешно'
            )

        connection.close()
        return redirect(url_for('login'))
    
    return render_template('register_odk.html')

@app.route('/catalog')
def catalog():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    connection = get_db_connection()
    categories = connection.execute(
        '''SELECT * FROM categories'''
    ).fetchall()
    
    category_id = request.args.get('category_id')
    if category_id:
        products = connection.execute(
            '''
            SELECT products.*,
                categories.category_name
            FROM products
            JOIN categories
                ON products.category_id = categories.category_id
            WHERE products.category_id = ?
            ''',
            (category_id,)
        ).fetchall()
    else:
        products = connection.execute(
            '''
            SELECT products.*,
                categories.category_name
            FROM products
            JOIN categories
                ON products.category_id = categories.category_id
            '''
        ).fetchall()
    connection.close()
    return render_template('catalog_odk.html',
                           products=products,
                           categories=categories,
                           selected_category=category_id
    )

@app.route('/admin')
def admin():
    if 'role' not in session:
        return redirect(url_for('login'))
    if session['role'] != 'admin':
        return '''
            <style>
                body {
                    margin: 0;
                    padding: 0;
                    font-family: "Segoe UI", Arial, sans-serif;
                    font-weight: bold;
                    color: #333;
                    background-color: #f4f6f9;
                }
                header {
                    background: linear-gradient(135deg, #851f1f, #b62a2a);
                    padding: 100px 0 40px 30px;
                    margin: 0 0 60px 0;
                    box-shadow: 0 2px 10px rgba(0,0,0,0.15);
                }
                div {
                    margin: 0 auto;
                    text-align: center;
                    background: white;
                    padding: 30px;
                    border-radius: 15px;
                    box-shadow: 0 3px 15px rgba(0,0,0,0.08);
                    max-width: 500px;
                }
                a {
                    color: white;
                    text-decoration: none;
                    margin: 0 15px 0 0;
                    font-weight: bold;
                }
                a:hover {
                    text-decoration: underline;
                }
            </style>
            <header>
                <a href="/login">Назад</a>
            </header>
            <div>Доступ запрещен</div>
        '''
    
    connection = get_db_connection()

    products = connection.execute(
        '''SELECT p.*, c.category_name
        FROM products p
        LEFT JOIN categories c ON p.category_id = c.category_id
        '''
    ).fetchall()
    categories = connection.execute(
        '''SELECT * FROM categories'''
    ).fetchall()
    connection.close()

    return render_template('admin_odk.html', products=products, categories=categories)

@app.route('/add_product', methods=['POST'])
def add_product():
    if session.get('role') != 'admin':
        return '<h2>Доступ запрещен</h2>'
    
    category_id = request.form['category_id']
    product_name = request.form['product_name']
    development_status = request.form['development_status']
    description = request.form['description']
    image_path = request.form['image_path']
    write_log(
        session['user_id'], 'Добавление продукта', 'Успешно'
    )

    connection = get_db_connection()
    connection.execute(
        '''
        INSERT INTO products (
            category_id,
            product_name,
            development_status,
            description,
            image_path
        )
        VALUES (?, ?, ?, ?, ?)
        ''',
        (
            category_id,
            product_name,
            development_status,
            description,
            image_path
        )
    )
    connection.commit()
    connection.close()
    return redirect(url_for('admin'))

@app.route('/delete_product/<int:product_id>')
def delete_product(product_id):
    if session.get('role') != 'admin':
        return '<h2>Доступ запрещен</h2>'
    write_log(
        session['user_id'], 'Удаление продукта', 'Успешно'
    )
    
    connection = get_db_connection()
    connection.execute(
        '''
        DELETE FROM products
        WHERE product_id = ?
        ''',
        (product_id,)
    )
    connection.commit()
    connection.close()
    return redirect(url_for('admin'))

@app.route('/edit_product/<int:product_id>', methods=['GET', 'POST'])
def edit_product(product_id):
    if session.get('role') != 'admin':
        return '<h2>Доступ запрещен</h2>'
    
    connection = get_db_connection()
    if request.method == 'POST':
        product_name = request.form['product_name']
        development_status = request.form['development_status']
        description = request.form['description']
        image_path = request.form['image_path']
        write_log(
        session['user_id'], 'Изменение продукта', 'Успешно'
        )

        connection.execute(
            '''
            UPDATE products
            SET
                product_name = ?,
                development_status = ?,
                description = ?,
                image_path = ?
            WHERE product_id = ?
            ''',
            (
                product_name,
                development_status,
                description,
                image_path,
                product_id
            )
        )
        connection.commit()
        connection.close()
        return redirect(url_for('admin'))
    
    product = connection.execute(
        '''
        SELECT * FROM products
        WHERE product_id = ?
        ''',
        (product_id,)
    ).fetchone()
    connection.close()
    return render_template('edit_product_odk.html', product=product)

@app.route('/categories')
def categories():
    if session.get('role') != 'admin':
        return '<h2>Доступ запрещен</h2>'
    
    connection = get_db_connection()
    categories = connection.execute(
        '''SELECT * FROM categories'''
    ).fetchall()
    connection.close()
    return render_template('categories_odk.html', categories=categories)

@app.route('/add_category', methods=['POST'])
def add_category():
    if session.get('role') != 'admin':
        return '<h2>Доступ запрещен</h2>'
    
    category_name = request.form['category_name']
    description = request.form['description']
    write_log(
        session['user_id'], 'Добавление категории', 'Успешно'
    )

    connection = get_db_connection()
    connection.execute(
        '''
        INSERT INTO categories (
            category_name,
            description
        )
        VALUES (?, ?)
        ''',
        (
            category_name,
            description
        )
    )
    connection.commit()
    connection.close()
    return redirect(url_for('categories'))

@app.route('/delete_category/<int:category_id>')
def delete_category(category_id):
    if session.get('role') != 'admin':
        return '<h2>Доступ запрещен</h2>'
    write_log(
        session['user_id'], 'Удаление категории', 'Успешно'
    )
    
    connection = get_db_connection()
    products_count = connection.execute(
        '''
        SELECT COUNT(*) as count
        FROM products
        WHERE category_id = ?
        ''',
        (category_id,)
    ).fetchone()

    if products_count['count'] > 0:
        write_log(
        session['user_id'], 'Удаление категории', 'Ошибка'
        )
        connection.close()
        return '''
            <style>
                body {
                    margin: 0;
                    padding: 0;
                    font-family: "Segoe UI", Arial, sans-serif;
                    font-weight: bold;
                    color: #333;
                    background-color: #f4f6f9;
                }
                header {
                    background: linear-gradient(135deg, #851f1f, #b62a2a);
                    padding: 100px 0 40px 30px;
                    margin: 0 0 60px 0;
                    box-shadow: 0 2px 10px rgba(0,0,0,0.15);
                }
                div {
                    margin: 0 auto;
                    text-align: center;
                    background: white;
                    padding: 30px;
                    border-radius: 15px;
                    box-shadow: 0 3px 15px rgba(0,0,0,0.08);
                    max-width: 500px;
                }
                a {
                    color: white;
                    text-decoration: none;
                    margin: 0 15px 0 0;
                    font-weight: bold;
                }
                a:hover {
                    text-decoration: underline;
                }
            </style>
            <header>
                <a href="/categories">Вернуться назад</a>
            </header>
            <div>Категория не может быть удалена, так как она содержит продукты.</div>
            '''

    connection.execute(
        '''
        DELETE FROM categories
        WHERE category_id = ?
        ''',
        (category_id,)
    )
    connection.commit()
    connection.close()
    return redirect(url_for('categories'))

@app.route('/edit_category/<int:category_id>', methods=['GET', 'POST'])
def edit_category(category_id):
    if session.get('role') != 'admin':
        return '<h2>Доступ запрещен</h2>'
    
    connection = get_db_connection()
    if request.method == 'POST':
        category_name = request.form['category_name']
        description = request.form['description']
        write_log(
        session['user_id'], 'Изменение категории', 'Успешно'
        )

        connection.execute(
            '''
            UPDATE categories
            SET
                category_name = ?,
                description = ?
            WHERE category_id = ?
            ''',
            (
                category_name,
                description,
                category_id
            )
        )
        connection.commit()
        connection.close()
        return redirect(url_for('admin'))
    
    category = connection.execute(
        '''
        SELECT * FROM categories
        WHERE category_id = ?
        ''',
        (category_id,)
    ).fetchone()
    connection.close()
    return render_template('edit_category_odk.html', category=category)

@app.route('/users')
def users():
    if session.get('role') != 'admin':
        return '<h2>Доступ запрещен</h2>'
    
    connection = get_db_connection()
    users = connection.execute(
        '''
        SELECT users.*,
            roles.role_name
        FROM users
        JOIN roles
            ON users.role_id = roles.role_id
        '''
    ).fetchall()
    connection.close()
    return render_template('users_odk.html', users=users)

@app.route('/change_role/<int:user_id>', methods=['GET', 'POST'])
def change_role(user_id):
    if session.get('role') != 'admin':
        return '<h2>Доступ запрещен</h2>'
    
    connection = get_db_connection()
    if request.method == 'POST':
        role_id = request.form['role_id']

        connection.execute(
            '''
            UPDATE users
            SET role_id = ?
            WHERE user_id = ?
            ''',
            (
                role_id,
                user_id
            )
        )
        connection.commit()
        connection.close()
        return redirect(url_for('users'))
    
    roles = connection.execute(
        '''SELECT * FROM roles'''
    ).fetchall()

    user = connection.execute(
        '''
        SELECT * FROM users
        WHERE user_id = ?
        ''',
        (user_id,)
    ).fetchone()
    write_log(
        session['user_id'], 'Изменение роли', 'Успешно'
    )
    connection.close()
    return render_template('change_role_odk.html', user=user, roles=roles)

@app.route('/delete_user/<int:user_id>')
def delete_user(user_id):
    if session.get('role') != 'admin':
        return '<h2>Доступ запрещен</h2>'
    write_log(
        session['user_id'], 'Удаление пользователя', 'Успешно'
    )
    
    if user_id == session['user_id']:
        write_log(
        session['user_id'], 'Удаление пользователя', 'Ошибка'
        )
        return '''
        <h2>Удалить собственную учетную запись невозможно</h2>
        <a href="/users">Вернуться назад</a>
        '''
    
    connection = get_db_connection()
    connection.execute(
        '''
        DELETE FROM users
        WHERE user_id = ?
        ''',
        (user_id,)
    )
    connection.commit()
    connection.close()
    return redirect(url_for('users'))

@app.route('/logout')
def logout():
    write_log(
        session['user_id'], 'Выход из системы', 'Успешно'
    )
    session.clear()
    return redirect(url_for('home'))

if __name__ == '__main__':
    app.run(debug=True)