import hashlib
import secrets
import sqlite3

from app.models.db import get_connection

# 密码加密方法
def hash_password(password: str, salt: bytes) -> str:
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 100_000)
    return dk.hex()

# 用户对象类
class UserRepository:
    # 创建用户方法
    @staticmethod
    def create_user(username: str, password: str, role: str = "user", status: int = 1) -> bool:
        salt = secrets.token_bytes(16)
        password_hash = hash_password(password, salt)

        try:
            with get_connection() as conn:
                conn.execute("insert into users(username, password_hash, salt, role, status) values(?,?,?,?,?)", 
                           (username, password_hash, salt.hex(), role, status))
            return True
        except sqlite3.IntegrityError:
            return False

    # 通过用户名检索用户信息的方法
    @staticmethod
    def get_user_by_username(username: str):
        with get_connection() as conn:
            row = conn.execute("select id, username, password_hash, salt, role, status from users where username = ?", (username,)).fetchone()
            return row

    # 验证用户名和密码的方法
    @staticmethod
    def verify_user(username: str, password: str) -> bool:
        row = UserRepository.get_user_by_username(username)
        if not row:
            return False
        if row["status"] != 1:
            return False
        salt = bytes.fromhex(row["salt"])
        return hash_password(password, salt) == row["password_hash"]

    # 获取用户列表（分页）
    @staticmethod
    def get_user_list(page: int = 1, limit: int = 20, keyword: str = None):
        offset = (page - 1) * limit
        params = []
        where_sql = ""
        
        if keyword:
            where_sql = " WHERE username LIKE ?"
            params.append(f"%{keyword}%")
        
        count_sql = f"SELECT COUNT(*) as total FROM users{where_sql}"
        data_sql = f"SELECT id, username, role, status, created_at FROM users{where_sql} ORDER BY id DESC LIMIT ? OFFSET ?"
        params.extend([limit, offset])
        
        with get_connection() as conn:
            total = conn.execute(count_sql, params[:-2] if keyword else []).fetchone()["total"]
            rows = conn.execute(data_sql, params).fetchall()
            return {
                "total": total,
                "data": [dict(row) for row in rows]
            }

    # 删除用户
    @staticmethod
    def delete_user(user_id: int) -> bool:
        try:
            with get_connection() as conn:
                conn.execute("DELETE FROM users WHERE id = ?", (user_id,))
            return True
        except Exception:
            return False

    # 批量删除用户
    @staticmethod
    def batch_delete_users(user_ids: list) -> bool:
        try:
            with get_connection() as conn:
                placeholders = ",".join("?" * len(user_ids))
                conn.execute(f"DELETE FROM users WHERE id IN ({placeholders})", user_ids)
            return True
        except Exception:
            return False

    # 更新用户信息
    @staticmethod
    def update_user(user_id: int, **kwargs) -> bool:
        allowed_fields = {"password", "role", "status"}
        updates = {k: v for k, v in kwargs.items() if k in allowed_fields}
        
        if not updates:
            return False
        
        set_clauses = []
        values = []
        
        if "password" in updates:
            salt = secrets.token_bytes(16)
            password_hash = hash_password(updates["password"], salt)
            set_clauses.append("password_hash = ?")
            set_clauses.append("salt = ?")
            values.extend([password_hash, salt.hex()])
        
        if "role" in updates:
            set_clauses.append("role = ?")
            values.append(updates["role"])
        
        if "status" in updates:
            set_clauses.append("status = ?")
            values.append(updates["status"])
        
        values.append(user_id)
        set_sql = ", ".join(set_clauses)
        
        try:
            with get_connection() as conn:
                conn.execute(f"UPDATE users SET {set_sql} WHERE id = ?", values)
            return True
        except Exception:
            return False

    # 检查用户是否为管理员
    @staticmethod
    def is_admin(username: str) -> bool:
        row = UserRepository.get_user_by_username(username)
        return row is not None and row["role"] == "admin" and row["status"] == 1