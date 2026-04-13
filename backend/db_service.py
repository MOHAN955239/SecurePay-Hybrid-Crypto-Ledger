import sqlite3
import os

class DBService:
    def __init__(self, db_path="securepay.db"):
        self.db_path = db_path
        self.init_db()

    def get_connection(self):
        return sqlite3.connect(self.db_path)

    def init_db(self):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            # Users table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT UNIQUE NOT NULL,
                    password_hash TEXT NOT NULL,
                    upi_id TEXT UNIQUE NOT NULL,
                    balance REAL DEFAULT 10000.0,
                    otp_secret TEXT,
                    is_admin INTEGER DEFAULT 0
                )
            ''')
            # Messages table (E2EE)
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    sender_id INTEGER NOT NULL,
                    recipient_id INTEGER NOT NULL,
                    encrypted_content TEXT NOT NULL,
                    signature TEXT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY(sender_id) REFERENCES users(id),
                    FOREIGN KEY(recipient_id) REFERENCES users(id)
                )
            ''')
            # Transactions table (Blockchain linked)
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS tx_ledger (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    block_index INTEGER NOT NULL,
                    data TEXT NOT NULL,
                    hash TEXT NOT NULL,
                    prev_hash TEXT NOT NULL,
                    timestamp REAL NOT NULL
                )
            ''')
            conn.commit()

    def add_user(self, username, password_hash, upi_id, is_admin=0):
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    "INSERT INTO users (username, password_hash, upi_id, is_admin) VALUES (?, ?, ?, ?)",
                    (username, password_hash, upi_id, is_admin)
                )
                conn.commit()
                return True
        except sqlite3.IntegrityError:
            return False

    def get_user(self, username):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
        user = cursor.fetchone()
        conn.close()
        return user

    def get_user_by_upi(self, upi_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE upi_id = ?", (upi_id,))
        user = cursor.fetchone()
        conn.close()
        return user

    def update_balance(self, upi_id, amount):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("UPDATE users SET balance = balance + ? WHERE upi_id = ?", (amount, upi_id))
            conn.commit()

    def get_all_blocks(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM tx_ledger ORDER BY block_index ASC")
        blocks = cursor.fetchall()
        conn.close()
        return blocks

    def save_block(self, block):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO tx_ledger (block_index, data, hash, prev_hash, timestamp) VALUES (?, ?, ?, ?, ?)",
                (block['index'], block['data'], block['hash'], block['prev_hash'], block['timestamp'])
            )
            conn.commit()


    def save_message(self, sender_id, recipient_id, content, signature):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO messages (sender_id, recipient_id, encrypted_content, signature) VALUES (?, ?, ?, ?)",
                (sender_id, recipient_id, content, signature)
            )
            conn.commit()

    def get_messages(self, user_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM messages WHERE sender_id = ? OR recipient_id = ? ORDER BY timestamp DESC",
            (user_id, user_id)
        )
        msgs = cursor.fetchall()
        conn.close()
        return msgs
