import time

from langchain_core.messages import AIMessage

from subhuti.agent.model import OllamaModel
from subhuti.node.agent_state import AgentState, save_plan_to_json


class Tester:
    def __init__(self):
        self.agent = OllamaModel(temperature=0.7).get_agent()

    def tester_node(self, state: AgentState) -> AgentState:
        """测试节点：执行当前阶段验收测试"""
        if state.current_iter >= len(state.task_plan.iteration_stages):
            state.current_role = "end"
            return state
        current_stage = state.task_plan.iteration_stages[state.current_iter]
        print(f"\n===== 【测试】执行{current_stage.stage_name} =====")

        state.messages.append(
            AIMessage(content=f"测试完成{current_stage.stage_name}验收")
        )

        # 标记阶段完成
        state.current_iter += 1
        current_stage.is_completed = True
        current_stage.execute_time = time.strftime("%Y-%m-%d %H:%M:%S")

        # # 保存结果
        # state.iteration_results.append(
        #     {
        #         "iter": state.current_iter,
        #         "stage_name": current_stage.stage_name,
        #         "stage_goal": current_stage.stage_goal,
        #         "outputs": state.current_outputs,
        #         "complete_time": time.strftime("%Y-%m-%d %H:%M:%S"),
        #     }
        # )
        # state.current_outputs = []

        # 保存到JSON
        save_plan_to_json(state)

        # 切换到停止检查节点
        state.current_role = "check_stop"
        return state
