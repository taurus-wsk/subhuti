from langchain_core.messages import AIMessage

from subhuti.agent.model import OllamaModel
from subhuti.node.agent_state import AgentState, save_plan_to_json


class Developer:
    def __init__(self):
        self.agent = OllamaModel().get_agent()

    def developer_node(self, state: AgentState) -> AgentState:
        """开发节点：执行当前阶段代码编写"""
        if state.current_iter >= len(state.task_plan.iteration_stages):
            state.current_role = "end"
            return state

        current_stage = state.task_plan.iteration_stages[state.current_iter]
        # 标记为已执行（防止后续修改）
        current_stage.is_executed = True
        save_plan_to_json(state)

        print(f"\n===== 【开发】执行{current_stage.stage_name} =====")

        state.messages.append(
            AIMessage(content=f"架构师完成{current_stage.stage_name}设计")
        )
        state.current_role = "tester"
        return state
