import json
import sqlite3
from dataclasses import dataclass, field, asdict
from datetime import datetime
from typing import List, Optional, Literal

from pydantic import BaseModel


# ==============================================
# 内容类型（你自定义的所有节点）
# ==============================================
@dataclass
class TextContent:
    type: Literal["text", "task_history"] = "text"
    text: Optional[str] = None


@dataclass
class ThinkingContent:
    type: Literal["thinking"] = "thinking"
    thinking: Optional[str] = None
    skills: Optional[str] = None


@dataclass
class SkillUseContent:
    type: Literal["skill_use"] = "skill_use"
    skill_cmd: List[str] = field(default_factory=list)  # 👈 加上这行就好
    skill_use: Optional[str] = None
    reason: Optional[str] = None
    # 直接把执行结果放在里面 ✅
    return_code: Optional[int] = None
    stdout: Optional[str] = None
    stderr: Optional[str] = None


@dataclass
class ObservationContent:
    success: bool  # 成功/失败（结构化！）
    message: str  # 简单描述
    target_achieved: bool  # 完成目标
    root_cause: Optional[str] = None  # 失败根因（只有失败才有）
    repair_suggestion: Optional[str] = None  # 修复建议（只有失败才有）
    type: Literal["observation"] = "observation"


@dataclass
class JudgeContent:
    type: Literal["judge"] = "judge"
    status: Optional[str] = None  # success / failed / need_retry / need_info
    next_action: Optional[str] = None
    message: Optional[str] = None  # 最终给用户的话


@dataclass
class AnswerContent:
    type: Literal["answer"] = "answer"
    text: Optional[str] = None


# 所有内容类型
AnyContent = (
        TextContent |
        ThinkingContent |
        SkillUseContent |
        ObservationContent |
        JudgeContent |
        AnswerContent
)


# ==============================================
# 消息类（内存中是数组，存库自动转字符串）
# ==============================================
@dataclass
class Message:
    role: Literal["user", "ai", "system"]
    content: List[AnyContent]  # 内存中：数组！
    create_time: str = field(default_factory=lambda: datetime.now().strftime("%Y-%m-%d %H:%M:%S"))


# ==============================================
# 最精简 AgentState（你要求的）
# ==============================================

class AgentState(BaseModel):
    messages: List[Message]


def content_to_json(content: List[AnyContent]) -> str:
    return json.dumps([asdict(item) for item in content], ensure_ascii=False)


def json_to_content(json_str: str) -> List[AnyContent]:
    data = json.loads(json_str)
    content = []
    for item in data:
        t = item["type"]
        if t == "text":
            content.append(TextContent(**item))
        elif t == "thinking":
            content.append(ThinkingContent(**item))
        elif t == "skill_use":
            content.append(SkillUseContent(**item))
        elif t == "observation":
            content.append(ObservationContent(**item))
        elif t == "judge":
            content.append(JudgeContent(**item))
        elif t == "answer":
            content.append(AnswerContent(**item))
    return content


def init_db():
    conn = sqlite3.connect("agent.db")
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            role TEXT NOT NULL,
            content TEXT NOT NULL, 
            create_time TEXT NOT NULL
        )
    ''')
    conn.commit()
    conn.close()


def save_message(msg: Message):
    conn = sqlite3.connect("agent.db")
    c = conn.cursor()
    content_json = content_to_json(msg.content)  # 转字符串
    c.execute(
        "INSERT INTO messages (role, content, create_time) VALUES (?, ?, ?)",
        (msg.role, content_json, msg.create_time)
    )
    conn.commit()
    conn.close()


def load_all_messages() -> AgentState:
    conn = sqlite3.connect("agent.db")
    c = conn.cursor()
    c.execute("SELECT role, content, create_time FROM messages ORDER BY create_time ASC")
    rows = c.fetchall()
    conn.close()

    messages = []
    for role, content_json, create_time in rows:
        content = json_to_content(content_json)  # 转回数组
        messages.append(Message(
            role=role,
            content=content,
            create_time=create_time
        ))
    return AgentState(messages=messages)
