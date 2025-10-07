import aiosqlite
from datetime import datetime, timedelta
from config import DATABASE_PATH

class Database:
    def __init__(self, db_path: str = DATABASE_PATH):
        self.db_path = db_path

    async def init_db(self):
        async with aiosqlite.connect(self.db_path) as db:
            # Пользователи
            await db.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    user_id INTEGER PRIMARY KEY,
                    username TEXT,
                    first_name TEXT,
                    last_name TEXT,
                    department TEXT,
                    is_active BOOLEAN DEFAULT TRUE,
                    registered_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Рассылки
            await db.execute('''
                CREATE TABLE IF NOT EXISTS broadcasts (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT,
                    message TEXT,
                    author_id INTEGER,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    is_sent BOOLEAN DEFAULT FALSE
                )
            ''')
            
            # Напоминания о дедлайнах
            await db.execute('''
                CREATE TABLE IF NOT EXISTS reminders (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT,
                    description TEXT,
                    deadline_date TIMESTAMP,
                    is_completed BOOLEAN DEFAULT FALSE,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Формы обратной связи
            await db.execute('''
                CREATE TABLE IF NOT EXISTS feedback (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER,
                    type TEXT,
                    message TEXT,
                    rating INTEGER,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Отметки о прохождении обучения
            await db.execute('''
                CREATE TABLE IF NOT EXISTS training_completion (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER,
                    training_name TEXT,
                    completed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    notes TEXT
                )
            ''')
            
            await db.commit()

    # Методы для работы с пользователями
    async def add_user(self, user_id: int, username: str, first_name: str, last_name: str, department: str = None):
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                '''INSERT OR REPLACE INTO users 
                (user_id, username, first_name, last_name, department, is_active) 
                VALUES (?, ?, ?, ?, ?, TRUE)''',
                (user_id, username, first_name, last_name, department)
            )
            await db.commit()

    async def get_all_users(self):
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute('SELECT user_id FROM users WHERE is_active = TRUE')
            users = await cursor.fetchall()
            return [user[0] for user in users]

    async def get_user_count(self):
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute('SELECT COUNT(*) FROM users WHERE is_active = TRUE')
            count = await cursor.fetchone()
            return count[0] if count else 0

    # Методы для рассылок
    async def add_broadcast(self, title: str, message: str, author_id: int):
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute(
                'INSERT INTO broadcasts (title, message, author_id) VALUES (?, ?, ?)',
                (title, message, author_id)
            )
            await db.commit()
            return cursor.lastrowid

    async def get_broadcasts(self, limit: int = 10):
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute('''
                SELECT id, title, message, created_at, is_sent 
                FROM broadcasts 
                ORDER BY created_at DESC 
                LIMIT ?
            ''', (limit,))
            return await cursor.fetchall()

    # Методы для напоминаний
    async def add_reminder(self, title: str, description: str, deadline_date: datetime):
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute(
                'INSERT INTO reminders (title, description, deadline_date) VALUES (?, ?, ?)',
                (title, description, deadline_date)
            )
            await db.commit()
            return cursor.lastrowid

    async def get_upcoming_reminders(self, days: int = 7):
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute('''
                SELECT id, title, description, deadline_date 
                FROM reminders 
                WHERE deadline_date BETWEEN datetime('now') AND datetime('now', ?) 
                AND is_completed = FALSE
                ORDER BY deadline_date
            ''', (f'+{days} days',))
            return await cursor.fetchall()

    # Методы для обратной связи
    async def add_feedback(self, user_id: int, feedback_type: str, message: str, rating: int = None):
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                'INSERT INTO feedback (user_id, type, message, rating) VALUES (?, ?, ?, ?)',
                (user_id, feedback_type, message, rating)
            )
            await db.commit()

    async def add_training_completion(self, user_id: int, training_name: str, notes: str = None):
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                'INSERT INTO training_completion (user_id, training_name, notes) VALUES (?, ?, ?)',
                (user_id, training_name, notes)
            )
            await db.commit()