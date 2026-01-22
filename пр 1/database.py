import sqlite3

def create_database():
    """Создать базу данных с 3 таблицами"""
    conn = sqlite3.connect('games.db')
    cursor = conn.cursor()
    
    # 1. Таблица игр
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS games (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        price REAL,
        genre_id INTEGER,
        playtime INTEGER,
        difficulty TEXT,
        FOREIGN KEY (genre_id) REFERENCES genres(id)
    )
    ''')
    
    # 2. Таблица жанров
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS genres (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT UNIQUE NOT NULL
    )
    ''')
    
    # 3. Таблица пользователей (история поиска)
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        telegram_id INTEGER UNIQUE,
        username TEXT,
        first_name TEXT,
        last_search TEXT,
        search_count INTEGER DEFAULT 0
    )
    ''')
    
    # Заполняем жанры
    genres = [
        ('Шутер',),
        ('RPG',),
        ('Стратегия',),
        ('Приключение',),
        ('Песочница',),
        ('Платформер',),
        ('Рогалик',),
        ('Хоррор',),
        ('Выживание',),
        ('Головоломка',),
        ('МОБА',),
        ('Симулятор',),
        ('Спорт',),
        ('Гонки',),
        ('Файтинг',)
    ]
    
    cursor.executemany('INSERT OR IGNORE INTO genres (name) VALUES (?)', genres)
    
    # Проверяем, есть ли уже игры
    cursor.execute("SELECT COUNT(*) FROM games")
    count = cursor.fetchone()[0]
    
    if count == 0:
        # Добавляем игры (связываем с жанрами по ID)
        games = [
            # Шутеры (id: 1)
            ('Counter-Strike 2', 0, 1, 0, 'Средняя'),
            ('Apex Legends', 0, 1, 300, 'Средняя'),
            ('Valorant', 0, 1, 300, 'Сложная'),
            ('Doom Eternal', 39.99, 1, 20, 'Сложная'),
            ('Team Fortress 2', 0, 1, 300, 'Средняя'),
            
            # RPG (id: 2)
            ('The Witcher 3', 39.99, 2, 100, 'Средняя'),
            ('Cyberpunk 2077', 59.99, 2, 60, 'Средняя'),
            ('Elden Ring', 59.99, 2, 80, 'Очень сложная'),
            ('Skyrim', 39.99, 2, 200, 'Средняя'),
            ('Baldur\'s Gate 3', 59.99, 2, 100, 'Сложная'),
            
            # Стратегии (id: 3)
            ('Civilization VI', 59.99, 3, 300, 'Средняя'),
            ('StarCraft II', 0, 3, 100, 'Сложная'),
            ('Age of Empires IV', 39.99, 3, 80, 'Средняя'),
            ('XCOM 2', 59.99, 3, 60, 'Сложная'),
            ('Total War: Warhammer III', 59.99, 3, 120, 'Сложная'),
            
            # Приключения (id: 4)
            ('Red Dead Redemption 2', 59.99, 4, 80, 'Средняя'),
            ('God of War', 49.99, 4, 25, 'Средняя'),
            ('The Last of Us', 49.99, 4, 15, 'Средняя'),
            ('Uncharted 4', 39.99, 4, 15, 'Легкая'),
            ('Horizon Zero Dawn', 39.99, 4, 40, 'Средняя'),
            
            # Песочницы (id: 5)
            ('Minecraft', 26.95, 5, 1000, 'Легкая'),
            ('Terraria', 9.99, 5, 100, 'Средняя'),
            ('Garry\'s Mod', 9.99, 5, 500, 'Средняя'),
            ('Stardew Valley', 14.99, 5, 80, 'Легкая'),
            ('No Man\'s Sky', 59.99, 5, 100, 'Средняя'),
            
            # Платформеры (id: 6)
            ('Hollow Knight', 14.99, 6, 30, 'Сложная'),
            ('Celeste', 19.99, 6, 10, 'Очень сложная'),
            ('Super Meat Boy', 14.99, 6, 8, 'Очень сложная'),
            ('Cuphead', 19.99, 6, 15, 'Очень сложная'),
            ('Ori and the Blind Forest', 19.99, 6, 10, 'Средняя'),
            
            # Рогалики (id: 7)
            ('Hades', 24.99, 7, 50, 'Сложная'),
            ('Dead Cells', 24.99, 7, 40, 'Сложная'),
            ('Risk of Rain 2', 24.99, 7, 50, 'Сложная'),
            ('Enter the Gungeon', 14.99, 7, 30, 'Сложная'),
            ('Binding of Isaac', 14.99, 7, 200, 'Средняя'),
            
            # Хорроры (id: 8)
            ('Resident Evil 4', 59.99, 8, 15, 'Средняя'),
            ('Outlast', 19.99, 8, 6, 'Средняя'),
            ('Amnesia: The Dark Descent', 19.99, 8, 8, 'Средняя'),
            ('Alien: Isolation', 34.99, 8, 18, 'Сложная'),
            ('Phasmophobia', 13.99, 8, 50, 'Средняя'),
            
            # Выживание (id: 9)
            ('Subnautica', 24.99, 9, 30, 'Средняя'),
            ('The Forest', 19.99, 9, 40, 'Сложная'),
            ('Green Hell', 24.99, 9, 30, 'Сложная'),
            ('7 Days to Die', 24.99, 9, 100, 'Средняя'),
            ('Rust', 39.99, 9, 1000, 'Сложная'),
            
            # Головоломки (id: 10)
            ('Portal 2', 9.99, 10, 8, 'Средняя'),
            ('The Witness', 39.99, 10, 30, 'Сложная'),
            ('Baba Is You', 14.99, 10, 20, 'Сложная'),
            ('The Talos Principle', 39.99, 10, 25, 'Сложная'),
            ('Return of the Obra Dinn', 19.99, 10, 10, 'Сложная')
        ]
        
        cursor.executemany('''
        INSERT INTO games (name, price, genre_id, playtime, difficulty)
        VALUES (?, ?, ?, ?, ?)
        ''', games)
        
    
    conn.commit()
    conn.close()

def get_games_by_genre(genre_name):
    """Получить игры по жанру"""
    conn = sqlite3.connect('games.db')
    cursor = conn.cursor()
    
    cursor.execute('''
    SELECT g.*, ge.name as genre_name 
    FROM games g
    JOIN genres ge ON g.genre_id = ge.id
    WHERE ge.name = ?
    LIMIT 15
    ''', (genre_name,))
    
    games = cursor.fetchall()
    conn.close()
    return games

def get_games_by_price(max_price):
    """Получить игры по цене"""
    conn = sqlite3.connect('games.db')
    cursor = conn.cursor()
    
    cursor.execute('''
    SELECT g.*, ge.name as genre_name 
    FROM games g
    JOIN genres ge ON g.genre_id = ge.id
    WHERE g.price <= ?
    LIMIT 15
    ''', (max_price,))
    
    games = cursor.fetchall()
    conn.close()
    return games

def get_random_game():
    """Получить случайную игру"""
    conn = sqlite3.connect('games.db')
    cursor = conn.cursor()
    
    cursor.execute('''
    SELECT g.*, ge.name as genre_name 
    FROM games g
    JOIN genres ge ON g.genre_id = ge.id
    ORDER BY RANDOM()
    LIMIT 1
    ''')
    
    game = cursor.fetchone()
    conn.close()
    return game

def get_all_genres():
    """Получить все жанры"""
    conn = sqlite3.connect('games.db')
    cursor = conn.cursor()
    
    cursor.execute("SELECT name FROM genres ORDER BY name")
    genres = [row[0] for row in cursor.fetchall()]
    
    conn.close()
    return genres

def register_user(telegram_id, username, first_name):
    """Зарегистрировать пользователя"""
    conn = sqlite3.connect('games.db')
    cursor = conn.cursor()
    
    cursor.execute('''
    INSERT OR REPLACE INTO users (telegram_id, username, first_name, search_count)
    VALUES (?, ?, ?, COALESCE((SELECT search_count FROM users WHERE telegram_id = ?), 0))
    ''', (telegram_id, username, first_name, telegram_id))
    
    conn.commit()
    conn.close()

def update_user_search(telegram_id, search_type):
    """Обновить историю поиска пользователя"""
    conn = sqlite3.connect('games.db')
    cursor = conn.cursor()
    
    cursor.execute('''
    UPDATE users 
    SET last_search = ?, 
        search_count = search_count + 1
    WHERE telegram_id = ?
    ''', (search_type, telegram_id))
    
    conn.commit()
    conn.close()

def get_user_stats(telegram_id):
    """Получить статистику пользователя"""
    conn = sqlite3.connect('games.db')
    cursor = conn.cursor()
    
    cursor.execute('''
    SELECT * FROM users WHERE telegram_id = ?
    ''', (telegram_id,))
    
    user = cursor.fetchone()
    conn.close()
    return user

def search_games(genre_name=None, max_price=None, difficulty=None):
    """Поиск игр по критериям"""
    conn = sqlite3.connect('games.db')
    cursor = conn.cursor()
    
    query = '''
    SELECT g.*, ge.name as genre_name 
    FROM games g
    JOIN genres ge ON g.genre_id = ge.id
    WHERE 1=1
    '''
    params = []
    
    if genre_name:
        query += " AND ge.name = ?"
        params.append(genre_name)
    
    if max_price is not None:
        query += " AND g.price <= ?"
        params.append(max_price)
    
    if difficulty:
        query += " AND g.difficulty = ?"
        params.append(difficulty)
    
    query += " LIMIT 15"
    
    cursor.execute(query, params)
    games = cursor.fetchall()
    
    conn.close()
    return games
