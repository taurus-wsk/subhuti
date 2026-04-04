import logging
import sqlite3

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class Memory:
    def __init__(self):
        self.db_path = "task_memory.db"
        self._init_database()

    def _init_database(self):
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS task_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_task TEXT NOT NULL,
                    task_summary TEXT NOT NULL,
                    skill_used TEXT,
                    failed_reason TEXT,
                    repair_suggest TEXT,
                    task_status TEXT NOT NULL,
                    create_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')

            # 正确创建索引（SQLite 语法）
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_status ON task_history (task_status)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_skill ON task_history (skill_used)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_create_time ON task_history (create_time)")

            conn.commit()
            conn.close()
            logger.info("✅ 任务记忆库初始化完成（带索引）")
        except Exception as e:
            logger.error(f"❌ 数据库初始化失败: {str(e)}")

    def save_task(self, user_task, task_summary, skill_used=None,
                  failed_reason=None, repair_suggest=None, task_status="success"):
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO task_history 
                (user_task, task_summary, skill_used, failed_reason, repair_suggest, task_status)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (user_task, task_summary, skill_used, failed_reason, repair_suggest, task_status))
            conn.commit()
            conn.close()
        except Exception as e:
            logger.warning(f"保存任务失败: {e}")

    def get_recent_tasks(self, limit=5):
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute('''
                SELECT user_task, task_summary, skill_used, failed_reason, repair_suggest, task_status
                FROM task_history ORDER BY create_time DESC LIMIT ?
            ''', (limit,))
            rows = cursor.fetchall()
            conn.close()
            return [
                {
                    "user_task": r[0],
                    "task_summary": r[1],
                    "skill_used": r[2],
                    "failed_reason": r[3],
                    "repair_suggest": r[4],
                    "task_status": r[5]
                } for r in rows
            ]
        except Exception as e:
            logger.warning(f"获取历史失败: {e}")
            return []

    # ==========================
    # 🔥 你要的：AI 自由 SQL 查询
    # ==========================
    def ai_custom_sql_query(self, sql: str) -> list:
        """
        AI 自己写 SQL 查询任务历史
        只允许 SELECT，禁止修改数据
        """
        try:
            # 安全限制：只允许查询，禁止删改
            sql = sql.strip().lower()
            if not sql.startswith("select"):
                return [{"error": "仅支持 SELECT 查询"}]

            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute(sql)
            rows = cursor.fetchall()
            columns = [desc[0] for desc in cursor.description]
            conn.close()

            # 转为字典格式给 AI
            return [dict(zip(columns, row)) for row in rows]

        except Exception as e:
            logger.error(f"SQL 执行失败: {e}")
            return [{"error": f"SQL 错误: {str(e)}"}]
