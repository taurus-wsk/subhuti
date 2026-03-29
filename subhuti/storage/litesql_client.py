import datetime
import os
import sqlite3
from typing import List, Dict

from langchain_core.messages import HumanMessage, AIMessage


class LiteSQLClient:
    """LiteSQL（SQLite）单文件数据库客户端，管理对话/会话"""

    def __init__(self, project_path: str):
        # 项目目录下的.subhuti目录
        self.subhuti_dir = os.path.join(project_path, ".subhuti")
        os.makedirs(self.subhuti_dir, exist_ok=True)
        # 单文件数据库路径
        self.db_path = os.path.join(self.subhuti_dir, "subhuti.db")
        # 初始化数据库
        self._init_db()
        # 当前会话ID（默认绑定项目路径）
        self.current_session_id = self._get_or_create_session(project_path)

    def _init_db(self):
        """初始化数据库（执行建表语句）"""
        schema_path = os.path.join(os.path.dirname(__file__), "schema.sql")
        with open(schema_path, "r", encoding="utf-8") as f:
            schema_sql = f.read()

        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.executescript(schema_sql)
        conn.commit()
        conn.close()

    def _get_or_create_session(self, project_path: str) -> int:
        """获取或创建当前项目的默认会话"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # 查询是否已有该项目的会话
        cursor.execute(
            "SELECT id FROM sessions WHERE project_path = ?", (project_path,)
        )
        result = cursor.fetchone()
        if result:
            session_id = result[0]
        else:
            # 创建新会话
            session_name = (
                f"默认会话_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}"
            )
            cursor.execute(
                "INSERT INTO sessions (name, project_path) VALUES (?, ?)",
                (session_name, project_path),
            )
            session_id = cursor.lastrowid
            conn.commit()

        conn.close()
        return session_id

    def add_chat_message(self, role: str, content: str) -> None:
        """新增对话消息（用户/AI）"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute(
            """INSERT INTO chat_history (session_id, role, content) 
               VALUES (?, ?, ?)""",
            (self.current_session_id, role, content),
        )
        conn.commit()
        conn.close()

    def get_chat_history(self) -> List[Dict]:
        """获取当前会话的对话历史"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row  # 支持按列名访问
        cursor = conn.cursor()
        cursor.execute(
            """SELECT role, content, create_time FROM chat_history 
               WHERE session_id = ? ORDER BY create_time ASC""",
            (self.current_session_id,),
        )
        history = [
            {"role": row["role"], "content": row["content"], "time": row["create_time"]}
            for row in cursor.fetchall()
        ]
        conn.close()
        return history

    def get_history_as_messages(self) -> List:
        """转换为LangChain消息对象"""
        raw_history = self.get_chat_history()
        messages = []
        for msg in raw_history:
            if msg["role"] == "user":
                messages.append(HumanMessage(content=msg["content"]))
            elif msg["role"] == "assistant":
                messages.append(AIMessage(content=msg["content"]))
        return messages

    def clear_chat_history(self) -> None:
        """清空当前会话的对话历史"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute(
            "DELETE FROM chat_history WHERE session_id = ?", (self.current_session_id,)
        )
        conn.commit()
        conn.close()
