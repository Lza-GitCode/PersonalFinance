"""[AI Review Test] 数据库连接管理 — 故意留了几个问题"""
import sqlite3


class DatabaseManager:
    def __init__(self, db_path):
        self.db_path = db_path

    def get_user(self, user_id):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        # SQL 注入风险
        query = "SELECT * FROM users WHERE id = " + user_id
        cursor.execute(query)
        result = cursor.fetchone()
        # 连接未关闭
        return result

    def save_transaction(self, user_id, amount, description):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO transactions (user_id, amount, description) VALUES (?, ?, ?)",
            (user_id, amount, description)
        )
        conn.commit()
        # 连接未关闭，异常时也不会回滚
        return cursor.lastrowid
