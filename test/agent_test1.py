from typing import List, Dict, Any
from typing import Literal

from langgraph.graph import StateGraph, END
from pydantic import BaseModel, Field


# ==========================
# 1. 你定的最终 Pydantic 结构
# ==========================
class SystemTextItem(BaseModel):
    type: Literal["text"] = "text"
    text: str


class SystemSkillListItem(BaseModel):
    type: Literal["skill_list"] = "skill_list"
    text: str


class UserTextContent(BaseModel):
    type: Literal["text"] = "text"
    text: str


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


ContentItem = (
        UserTextContent |
        AiThinkingContent |
        AiSkillUseContent |
        AiObservationContent |
        AiJudgeContent |
        AiAnswerContent
)

SystemItem = SystemTextItem | SystemSkillListItem


class Message(BaseModel):
    role: Literal["user", "ai"]
    content: List[ContentItem] = Field(default_factory=list)


class ChatContext(BaseModel):
    model: str = "subhuti-agent"
    system: List[SystemItem] = Field(default_factory=list)
    messages: List[Message] = Field(default_factory=list)


class AgentState(BaseModel):
    chat_context: ChatContext = Field(default_factory=ChatContext)
    is_finish: bool = False


# ==========================
# 2. 你的 AgentGraph 类（我补全内容）
# ==========================
class AgentGraph:
    def __init__(self):
        self.graph = self.build_subhuti_graph()

    # ==========================
    # 补全：node 节点模拟实现（能跑通）
    # ==========================
    def node_thought(self, state: AgentState):
        """思考：用户要做什么，设定目标"""
        print("📝 节点1：thinking -> 分析用户需求")

        # 获取用户输入
        user_msg = state.chat_context.messages[-1]
        user_text = user_msg.content[0].text

        # 插入 AI thinking
        ai_msg = Message(role="ai")
        ai_msg.content.append(AiThinkingContent(
            thinking=f"用户需求：{user_text}，需要调用技能 create_project"
        ))
        state.chat_context.messages.append(ai_msg)

        return state

    def node_action(self, state: AgentState):
        """执行技能调用"""
        print("⚙️ 节点2：action -> 调用技能 create_project")

        # 找到最后一条AI消息
        ai_msg = state.chat_context.messages[-1]

        # 添加 skill_use
        ai_msg.content.append(AiSkillUseContent(
            direct_answer=False,
            skill_name="create_project",
            parameters={"project_name": "demo"},
            result="项目创建中...",
            status="running"
        ))

        return state

    def node_observation(self, state: AgentState):
        """技能执行结果返回"""
        print("🔍 节点3：observation -> 技能执行完成")

        ai_msg = state.chat_context.messages[-1]
        ai_msg.content.append(AiObservationContent(
            result="项目 demo 创建成功，目录已生成",
            status="success"
        ))

        return state

    def node_judge(self, state: AgentState):
        """判断任务是否完成"""
        print("✅ 节点4：judge -> 任务已完成")

        ai_msg = state.chat_context.messages[-1]
        ai_msg.content.append(AiJudgeContent(
            is_finish=True,
            reason="已完成用户目标"
        ))

        state.is_finish = True
        return state

    def node_answer(self, state: AgentState):
        """生成最终回答"""
        print("💬 节点5：answer -> 返回结果")

        ai_msg = state.chat_context.messages[-1]
        ai_msg.content.append(AiAnswerContent(
            text="✅ 项目 demo 已创建完成！"
        ))

        return state

    # ==========================
    # 路由判断
    # ==========================
    def router_judge(self, state: AgentState) -> Literal["finish", "rethink"]:
        return "finish" if state.is_finish else "rethink"

    # ==========================
    # 你已写好的图构建（不动）
    # ==========================
    def build_subhuti_graph(self):
        workflow = StateGraph(AgentState)

        workflow.add_node("thought", self.node_thought)
        workflow.add_node("action", self.node_action)
        workflow.add_node("observation", self.node_observation)
        workflow.add_node("judge", self.node_judge)
        workflow.add_node("answer", self.node_answer)

        workflow.set_entry_point("thought")

        workflow.add_edge("thought", "action")
        workflow.add_edge("action", "observation")
        workflow.add_edge("observation", "judge")

        workflow.add_conditional_edges(
            "judge",
            self.router_judge,
            {"finish": "answer", "rethink": "thought"}
        )

        workflow.add_edge("answer", END)
        return workflow.compile()

    # ==========================
    # ✅ 我帮你写的：run 函数（创建完整 AgentState）
    # ==========================
    def run(self, user_input: str):
        # 1. 创建 system 提示（角色 + 技能列表）
        system = [
            SystemTextItem(
                text="你是 subhuti-cli 智能助手，严格按照 thinking → action → observation → judge → answer 流程执行"
            ),
            SystemSkillListItem(
                text="create_project||创建Go DDD项目脚手架;generate_curd||生成CRUD;modify_python_file||修改py文件;bash||执行命令"
            )
        ]

        # 2. 创建用户消息
        user_message = Message(
            role="user",
            content=[UserTextContent(text=user_input)]
        )

        # 3. 组装完整对话上下文
        chat_context = ChatContext(
            system=system,
            messages=[user_message]
        )

        # 4. 初始化 Graph 状态
        initial_state = AgentState(
            chat_context=chat_context,
            is_finish=False
        )

        # 5. 执行图
        final_state = self.graph.invoke(initial_state)

        return final_state


# ==========================
# 测试运行
# ==========================
if __name__ == "__main__":
    agent = AgentGraph()
    result = agent.run("帮我创建demo项目")

    print("\n✅ 执行完成！最终AI回复：")
    ai_msg = result['chat_context'].messages[-1]
    for item in ai_msg.content:
        print(f"- {item.type}: {getattr(item, 'text', getattr(item, 'thinking', ''))}")
