import os
from typing import List, Optional

# from langchain.agents import AgentStep
from langchain_core.messages import SystemMessage, HumanMessage
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langgraph.graph import StateGraph, END

from subhuti.node import architect, developer, tester, agent_state
from subhuti.node.agent_state import AgentState, RoleType
from subhuti.node.product_manager import ProductManager
from subhuti.storage.litesql_client import LiteSQLClient


def output_graph_image(graph, filename):
    try:
        png_data = graph.get_graph().draw_mermaid_png()
        output_file_dir = os.path.dirname(__file__)
        output_file_path = os.path.join(output_file_dir, filename + ".png")
        with open(output_file_path, "wb") as output_file:
            output_file.write(png_data)
    except Exception as e:
        print(e)


class CoderGraph:
    """LangGraph 对话图封装类"""

    def __init__(self, project_path: str):
        """
        初始化：支持传入默认角色设定
        :param default_role_prompt: 默认角色设定（100字以内），不传则用基础设定
        """
        self.subhuti_dir = os.path.join(project_path, ".subhuti")
        # self.ollama_model = OllamaModel()
        self.project_path = project_path
        self.storage = LiteSQLClient(project_path)
        self.product_manager = ProductManager(self.project_path)

        self.architect = architect.Architect()
        self.developer = developer.Developer()
        self.tester = tester.Tester()

        self.compiled_graph = self._build_graph()

    def _load_memory_node(self, state: AgentState) -> AgentState:
        """节点1：加载数据库记忆"""
        res = self.storage.get_history_as_messages()
        state.messages.extend(res)
        return state

    def build_chat_prompt_template(
            self,
            role_prompt: Optional[str] = None,
            custom_rules: Optional[List[str]] = None,
    ) -> ChatPromptTemplate:
        """
        构建完整的ChatPromptTemplate
        :param role_prompt: 临时角色设定（覆盖默认）
        :param custom_rules: 临时回复规则（覆盖默认）
        :return: 编译好的ChatPromptTemplate
        """
        # 组装模板组件
        messages = [
            # 系统消息（动态角色+规则）
            self.build_system_message(),
            # 对话历史占位符
            MessagesPlaceholder(variable_name="chat_history"),
            # 用户消息模板
            self.build_human_message_template(),
        ]
        # 创建ChatPromptTemplate
        return ChatPromptTemplate.from_messages(messages)

    def build_system_message(self) -> SystemMessage:
        """构建系统消息（角色设定+回复规则）"""

        # 系统消息模板
        system_content = f""""""
        return SystemMessage(content=system_content)

    def build_human_message_template(self) -> HumanMessage:
        """构建用户消息模板（包含用户问题+知识库参考）"""
        human_content = """【用户问题】：{user_input}
        【知识库参考】：{knowledge_context}"""
        return HumanMessage(content=human_content)

    def _build_graph(self):
        """构建并编译LangGraph（内部方法）"""
        builder = StateGraph(AgentState)

        # 添加节点
        builder.add_node("init_data_node", self.product_manager.init_data_node)
        builder.add_node("architect", self.architect.architect_node)
        builder.add_node("developer", self.developer.developer_node)
        builder.add_node("tester", self.tester.tester_node)
        builder.add_node("check_stop", agent_state.check_stop_node)

        def role_router(state: AgentState) -> RoleType:
            """路由函数：根据当前角色分发到对应节点"""
            return state.current_role

        # 设置入口点
        builder.add_conditional_edges(
            "init_data_node",  # 源节点
            role_router,  # 复用原有role_router！
            {
                "architect": "architect",  # current_role=architect → 架构师节点
                "end": END,  # current_role=end → 直接结束
            },
        )
        # ========== 简化：固定边（无需路由，强制执行） ==========
        # builder.add_edge("init_data_node", "architect")  # 产品经理→架构师（必走）
        builder.add_edge("architect", "developer")  # 架构师→开发（必走）
        builder.add_edge("developer", "tester")  # 开发→测试（必走）
        builder.add_edge("tester", "check_stop")  # 测试→检查停止（必走）

        # ========== 仅保留check_stop的条件边（控制继续/终止） ==========
        builder.add_conditional_edges(
            "check_stop",
            role_router,
            {"architect": "architect", "end": END},  # 继续→下一轮架构师  # 停止→结束
        )
        builder.set_entry_point("init_data_node")
        # 编译图
        graph = builder.compile()

        output_graph_image(
            graph,
            self.project_path + "/流程图表",  # 自定义保存路径/名称
        )

        return graph

    def run(self) -> AgentState:
        """对外暴露的运行方法"""
        initial_state = AgentState(messages=[])
        initial_state.subhuti_dir = self.subhuti_dir
        initial_state.plan_file_path = os.path.join(self.subhuti_dir, "plan.json")
        # session_config = RunnableConfig(configurable={"thread_id": "eckert_001"})
        return self.compiled_graph.invoke(initial_state)
