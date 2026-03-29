from typing import List

import psutil
from langchain.agents import create_agent
from langchain_core.agents import AgentStep
from langchain_core.messages import BaseMessage
from langchain_core.messages import SystemMessage
from langchain_ollama import ChatOllama
from pydantic import BaseModel, Field

from subhuti.storage.config_manager import (
    OLLAMA_MODEL,
    OLLAMA_BASE_URL,
)


class AgentStateBak(BaseModel):
    """
    符合 AgentState 限制的状态类（BaseModel 版）
    包含 Agent 必需的 2 个核心字段：messages + intermediate_steps
    """

    # 1. 对话消息列表（核心字段，存储用户/AI/系统消息）
    # 类型：List[BaseMessage]，默认空列表，支持 LangChain 所有消息对象
    messages: List[BaseMessage] = Field(
        default_factory=list,
        description="存储对话历史消息，包含 HumanMessage、AIMessage 等",
    )

    # 2. 工具调用中间步骤（核心字段，存储 Agent 调用工具的历史记录）
    # 类型：List[AgentStep]，默认空列表，记录工具调用的输入/输出
    intermediate_steps: List[AgentStep] = Field(
        default_factory=list,
        description="存储 Agent 工具调用的中间步骤，包含工具名称、参数、结果",
    )
    # 3. （可选）自定义扩展字段（按需添加，不违反 AgentState 限制）
    user_id: str = Field(default="default_user", description="用户唯一标识")


class OllamaModel:
    def __init__(self, temperature=0.1):
        memory = psutil.virtual_memory()
        used_percent = memory.percent
        num_ctx = 2048
        # 内存占用<70%：用8192；70%-85%：用4096；>85%：用2048
        if used_percent < 70:
            num_ctx = 8192
        elif used_percent < 85:
            num_ctx = 4096

        # 初始化所有组件：LLM（Ollama自定义）+工具+Checkpointer
        self.llm = ChatOllama(
            model=OLLAMA_MODEL,
            base_url=OLLAMA_BASE_URL,
            temperature=temperature,
            num_predict=2048,
            num_ctx=num_ctx,
        )  # 核心：Ollama自定义模型初始化

        self.prompt = self._build_ollama_prompt()  # 核心：Ollama轻量化prompt

        # self.session_config = RunnableConfig(configurable={"thread_id": "001"})

        self.base_agent = create_agent(
            model=self.llm,
            system_prompt=self.prompt,
            tools=[],
            debug=True,
        )

    def get_agent(self):
        return self.base_agent

    def _build_ollama_prompt(self) -> SystemMessage:
        system_prompt = """
        你是须菩提（Subhuti）代码助手，基于Qwen2.5-Coder-7B构建，严格遵循以下规则：
        1. 仅聚焦代码相关需求，不回答无关问题；
        2. 输出简洁，优先给出可运行代码，辅以必要注释；
        """

        # Ollama适配：仅保留3个核心占位符，顺序不可变
        return SystemMessage(content=system_prompt)
