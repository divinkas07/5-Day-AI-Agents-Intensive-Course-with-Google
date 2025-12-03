import sqlite3
import json
import datetime
import os

DB_FILE = "mukokai.db"

class DatabaseManager:
    def __init__(self):
        self.conn = sqlite3.connect(DB_FILE, check_same_thread=False)
        self.create_tables()

    def create_tables(self):
        cursor = self.conn.cursor()
        
        # Sessions Table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        ''')
        
        # Messages Table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id INTEGER NOT NULL,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                timestamp TEXT NOT NULL,
                FOREIGN KEY (session_id) REFERENCES sessions (id)
            )
        ''')

        # Branding Config Table (Single Row)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS branding_config (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                company_name TEXT,
                logo_path TEXT
            )
        ''')

        # Publications Table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS publications (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                post_id TEXT NOT NULL,
                platform TEXT NOT NULL,
                text TEXT,
                image_path TEXT,
                timestamp TEXT NOT NULL,
                status TEXT
            )
        ''')
        self.conn.commit()

    # ... (Session methods remain unchanged) ...

    def save_branding_config(self, company_name: str, logo_path: str):
        """Saves or updates branding configuration."""
        cursor = self.conn.cursor()
        cursor.execute('''
            INSERT INTO branding_config (id, company_name, logo_path) 
            VALUES (1, ?, ?) 
            ON CONFLICT(id) DO UPDATE SET company_name=excluded.company_name, logo_path=excluded.logo_path
        ''', (company_name, logo_path))
        self.conn.commit()

    def get_branding_config(self):
        """Returns branding config as a dict or None."""
        cursor = self.conn.cursor()
        cursor.execute('SELECT company_name, logo_path FROM branding_config WHERE id = 1')
        row = cursor.fetchone()
        if row:
            return {"company_name": row[0], "logo_path": row[1]}
        return None

    def log_publication(self, post_id: str, platform: str, text: str, image_path: str, status: str):
        """Logs a publication."""
        cursor = self.conn.cursor()
        cursor.execute('''
            INSERT INTO publications (post_id, platform, text, image_path, timestamp, status)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (post_id, platform, text, image_path, str(datetime.datetime.now()), status))
        self.conn.commit()

        self.conn.commit()

    # ... (Previous methods) ...

    def log_app_event(self, event_type: str, details: str = ""):
        """Logs an application event."""
        cursor = self.conn.cursor()
        cursor.execute('INSERT INTO app_logs (event_type, details, timestamp) VALUES (?, ?, ?)',
                       (event_type, details, str(datetime.datetime.now())))
        self.conn.commit()

    def log_agent_event(self, agent_name: str, action: str, input_data: str = "", output_data: str = ""):
        """Logs an agent event."""
        cursor = self.conn.cursor()
        cursor.execute('INSERT INTO agent_logs (agent_name, action, input, output, timestamp) VALUES (?, ?, ?, ?, ?)',
                       (agent_name, action, str(input_data), str(output_data), str(datetime.datetime.now())))
        self.conn.commit()

    def get_logs(self, log_type: str = "app"):
        """Returns logs for app or agent."""
        cursor = self.conn.cursor()
        table = "app_logs" if log_type == "app" else "agent_logs"
        cursor.execute(f'SELECT * FROM {table} ORDER BY id DESC LIMIT 50')
        columns = [description[0] for description in cursor.description]
        return [dict(zip(columns, row)) for row in cursor.fetchall()]


    def create_session(self, name: str = None) -> int:
        """Creates a new session and returns its ID."""
        if not name:
            name = f"Session {datetime.datetime.now().strftime('%Y-%m-%d %H:%M')}"
            
        cursor = self.conn.cursor()
        cursor.execute('INSERT INTO sessions (name, created_at) VALUES (?, ?)', 
                       (name, str(datetime.datetime.now())))
        self.conn.commit()
        return cursor.lastrowid

    def get_all_sessions(self):
        """Returns a list of all sessions (id, name)."""
        cursor = self.conn.cursor()
        cursor.execute('SELECT id, name FROM sessions ORDER BY id DESC')
        return cursor.fetchall()

    def get_session_messages(self, session_id: int):
        """Returns all messages for a given session."""
        cursor = self.conn.cursor()
        cursor.execute('SELECT role, content FROM messages WHERE session_id = ? ORDER BY id ASC', (session_id,))
        return [{"role": row[0], "content": row[1]} for row in cursor.fetchall()]

    def add_message(self, session_id: int, role: str, content: str):
        """Adds a message to a session."""
        cursor = self.conn.cursor()
        cursor.execute('INSERT INTO messages (session_id, role, content, timestamp) VALUES (?, ?, ?, ?)',
                       (session_id, role, content, str(datetime.datetime.now())))
        self.conn.commit()

    def delete_session(self, session_id: int):
        """Deletes a session and its messages."""
        cursor = self.conn.cursor()
        cursor.execute('DELETE FROM messages WHERE session_id = ?', (session_id,))
        cursor.execute('DELETE FROM sessions WHERE id = ?', (session_id,))
        self.conn.commit()
