from typing import List, Literal, Dict, Any

from pydantic import BaseModel


# ------------------------------
# System 模块
# ------------------------------
class SystemTextItem(BaseModel):
    type: Literal["text"] = "text"
    text: str


class SystemSkillListItem(BaseModel):
    type: Literal["skill_list"] = "skill_list"
    text: str


# ------------------------------
# User 消息内容
# ------------------------------
class UserTextContent(BaseModel):
    type: Literal["text"] = "text"
    text: str


# ------------------------------
# AI 消息内容（你最终版的 5 种 type）
# ------------------------------
class AiThinkingContent(BaseModel):
    type: Literal["thinking"] = "thinking"
    thinking: str


class AiSkillUseContent(BaseModel):
    type: Literal["skill_use"] = "skill_use"
    direct_answer: bool
    skill_name: str
    parameters: Dict[str, Any]
    result: str
    status: str


class AiObservationContent(BaseModel):
    type: Literal["observation"] = "observation"
    result: str
    status: str


class AiJudgeContent(BaseModel):
    type: Literal["judge"] = "judge"
    is_finish: bool
    reason: str


class AiAnswerContent(BaseModel):
    type: Literal["answer"] = "answer"
    text: str


# ------------------------------
# 所有内容类型
# ------------------------------
ContentItem = (
        UserTextContent
        | AiThinkingContent
        | AiSkillUseContent
        | AiObservationContent
        | AiJudgeContent
        | AiAnswerContent
)

SystemItem = SystemTextItem | SystemSkillListItem


# ------------------------------
# 单条消息
# ------------------------------
class Message(BaseModel):
    role: Literal["user", "ai"]
    content: List[ContentItem]


# ------------------------------
# 完整对话上下文（整个JSON）
# ------------------------------
class AgentState(BaseModel):
    system: List[SystemItem]
    messages: List[Message]

# ------------------------------
# LangGraph State（可直接运行）
# ------------------------------
# class AgentState(BaseModel):
#     chat_context: ChatContext
#     is_finish: bool = False
