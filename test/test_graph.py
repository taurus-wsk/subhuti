import json
import os
import time
from typing import List, Literal, Optional, Dict, Any

from langchain_core.agents import AgentStep
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage
from langgraph.graph import StateGraph, END
from pydantic import BaseModel, Field

# ====================== 1. 核心数据结构 ======================
RoleType = Literal[
    "product_manager", "architect", "developer", "tester", "check_stop", "end"
]


class IterationStage(BaseModel):
    stage_name: str = Field(description="阶段名称")
    stage_goal: str = Field(description="阶段目标")
    is_completed: bool = Field(default=False, description="是否完成")
    is_executed: bool = Field(
        default=False, description="是否已执行（防止修改已执行阶段）"
    )
    execute_time: Optional[str] = Field(default=None, description="执行完成时间")


class TaskPlan(BaseModel):
    total_goal: str = Field(default="", description="项目总目标")
    work_cycle: str = Field(default="", description="整体周期")
    iteration_stages: List[IterationStage] = Field(
        default_factory=list, description="迭代阶段列表"
    )
    plan_update_time: Optional[str] = Field(
        default=None, description="计划最后修改时间"
    )


class AgentState(BaseModel):
    # LangGraph 必需字段
    messages: List[BaseMessage] = Field(default_factory=list)
    intermediate_steps: List[AgentStep] = Field(default_factory=list)

    # 基础标识
    user_id: str = "default_user"
    session_id: str = "library_system"
    plan_file_path: str = Field(
        default="task_plan.json", description="计划存储的JSON文件路径"
    )

    # 任务计划（与JSON文件同步）
    task_plan: TaskPlan = Field(default_factory=TaskPlan)
    current_iter: int = Field(default=0, description="当前执行第几个迭代阶段")
    current_role: RoleType = Field(
        default="product_manager", description="当前执行角色"
    )

    # 结果存储
    iteration_results: List[Dict[str, Any]] = Field(
        default_factory=list, description="已完成阶段结果"
    )
    current_outputs: List[Dict[str, Any]] = Field(
        default_factory=list, description="当前阶段临时输出"
    )

    # 停止询问控制
    stop_asked: bool = Field(default=False, description="是否已询问过是否停止")
    stop_execution: bool = Field(default=False, description="是否停止执行")


# ====================== 2. 工具函数（JSON计划持久化） ======================
def save_plan_to_json(state: AgentState):
    """将任务计划保存到JSON文件"""
    plan_dict = state.task_plan.model_dump()
    # 补充元信息
    plan_dict["session_id"] = state.session_id
    plan_dict["last_iter"] = state.current_iter

    with open(state.plan_file_path, "w", encoding="utf-8") as f:
        json.dump(plan_dict, f, ensure_ascii=False, indent=4)
    print(f"✅ 计划已保存到 {state.plan_file_path}")


def load_plan_from_json(state: AgentState) -> AgentState:
    """从JSON文件加载任务计划（优先加载已存在的计划）"""
    if os.path.exists(state.plan_file_path):
        with open(state.plan_file_path, "r", encoding="utf-8") as f:
            plan_dict = json.load(f)

        # 恢复计划
        state.task_plan = TaskPlan(
            total_goal=plan_dict.get("total_goal", ""),
            work_cycle=plan_dict.get("work_cycle", ""),
            iteration_stages=[
                IterationStage(**s) for s in plan_dict.get("iteration_stages", [])
            ],
            plan_update_time=plan_dict.get("plan_update_time"),
        )
        state.current_iter = plan_dict.get("last_iter", 0)
        print(
            f"✅ 从 {state.plan_file_path} 加载已有计划，当前执行到第{state.current_iter}阶段"
        )
    return state


def update_unexecuted_plan(state: AgentState, new_plan: TaskPlan) -> AgentState:
    """仅更新未执行的阶段计划（已执行的阶段不修改）"""
    updated_stages = []
    for old_stage in state.task_plan.iteration_stages:
        # 已执行/已完成的阶段保留原内容
        if old_stage.is_executed or old_stage.is_completed:
            updated_stages.append(old_stage)
        else:
            # 查找新计划中对应阶段（按名称匹配）
            new_stage = next(
                (
                    s
                    for s in new_plan.iteration_stages
                    if s.stage_name == old_stage.stage_name
                ),
                old_stage,
            )
            updated_stages.append(new_stage)

    # 添加新计划中新增的未执行阶段
    for new_stage in new_plan.iteration_stages:
        if not any(s.stage_name == new_stage.stage_name for s in updated_stages):
            updated_stages.append(new_stage)

    state.task_plan.iteration_stages = updated_stages
    state.task_plan.total_goal = new_plan.total_goal or state.task_plan.total_goal
    state.task_plan.work_cycle = new_plan.work_cycle or state.task_plan.work_cycle
    state.task_plan.plan_update_time = time.strftime("%Y-%m-%d %H:%M:%S")

    # 保存更新后的计划
    save_plan_to_json(state)
    print(f"✅ 已更新未执行阶段计划，总计{len(updated_stages)}个阶段")
    return state


# ====================== 3. 核心节点函数 ======================
def product_manager_node(state: AgentState) -> AgentState:
    """产品经理节点：首次生成计划/更新未执行计划"""
    # 先加载已有计划
    state = load_plan_from_json(state)

    # 如果已有计划，询问是否更新
    if (
        state.task_plan.total_goal
        and input("已有任务计划，是否更新未执行阶段？(y/n)").strip().lower() == "y"
    ):
        # 模拟产品经理更新计划（实际可替换为LLM生成）
        new_plan = TaskPlan(
            total_goal=state.task_plan.total_goal,
            work_cycle=state.task_plan.work_cycle,
            iteration_stages=[
                IterationStage(
                    stage_name="阶段1：图书列表功能",
                    stage_goal="完成图书列表查询接口（优化分页） + 前端列表页面",
                ),
                IterationStage(
                    stage_name="阶段2：图书新增/编辑功能",
                    stage_goal="完成新增/编辑表单 + 后端CRUD接口（新增参数校验）",
                ),
                IterationStage(
                    stage_name="阶段3：图书借阅/归还功能",
                    stage_goal="完成借阅流程 + 库存扣减 + 验收测试",
                ),
                IterationStage(
                    stage_name="阶段4：数据统计功能", stage_goal="新增图书借阅统计报表"
                ),  # 新增阶段
            ],
            plan_update_time=time.strftime("%Y-%m-%d %H:%M:%S"),
        )
        state = update_unexecuted_plan(state, new_plan)
    else:
        # 首次生成计划
        state.task_plan = TaskPlan(
            total_goal="开发图书管理系统Web版（Vue3+SpringBoot）",
            work_cycle="2026-03-20 ~ 2026-04-10",
            iteration_stages=[
                IterationStage(
                    stage_name="阶段1：图书列表功能",
                    stage_goal="完成图书列表查询接口 + 前端列表页面",
                ),
                IterationStage(
                    stage_name="阶段2：图书新增/编辑功能",
                    stage_goal="完成新增/编辑表单 + 后端CRUD接口",
                ),
                IterationStage(
                    stage_name="阶段3：图书借阅/归还功能",
                    stage_goal="完成借阅流程 + 库存扣减 + 验收测试",
                ),
            ],
            plan_update_time=time.strftime("%Y-%m-%d %H:%M:%S"),
        )
        # 保存首次计划
        save_plan_to_json(state)
        state.messages.append(
            AIMessage(
                content=f"产品经理已生成初始计划：{state.task_plan.total_goal}，共{len(state.task_plan.iteration_stages)}个阶段"
            )
        )

    # 切换到架构师角色
    state.current_role = "architect"
    return state


def architect_node(state: AgentState) -> AgentState:
    """架构师节点：执行当前阶段架构设计"""
    if state.current_iter >= len(state.task_plan.iteration_stages):
        state.current_role = "end"
        return state

    current_stage = state.task_plan.iteration_stages[state.current_iter]
    # 标记为已执行（防止后续修改）
    current_stage.is_executed = True
    save_plan_to_json(state)

    print(f"\n===== 【架构师】执行{current_stage.stage_name} =====")

    state.messages.append(
        AIMessage(content=f"架构师完成{current_stage.stage_name}设计")
    )
    state.current_role = "developer"
    return state


def developer_node(state: AgentState) -> AgentState:
    """开发节点：执行当前阶段代码编写"""
    current_stage = state.task_plan.iteration_stages[state.current_iter]
    print(f"\n===== 【开发】执行{current_stage.stage_name} =====")

    # 模拟代码生成

    state.messages.append(
        AIMessage(content=f"开发完成{current_stage.stage_name}代码编写")
    )
    state.current_role = "tester"
    return state


def tester_node(state: AgentState) -> AgentState:
    """测试节点：执行当前阶段验收测试"""
    current_stage = state.task_plan.iteration_stages[state.current_iter]
    print(f"\n===== 【测试】执行{current_stage.stage_name} =====")

    state.current_outputs.append(
        {
            "role": "tester",
            "content": "ddd",
            "files": [f"测试报告-{current_stage.stage_name}.md"],
            "time": time.strftime("%Y-%m-%d %H:%M:%S"),
        }
    )
    state.messages.append(AIMessage(content=f"测试完成{current_stage.stage_name}验收"))

    # 标记阶段完成
    current_stage.is_completed = True
    current_stage.execute_time = time.strftime("%Y-%m-%d %H:%M:%S")

    # 保存结果
    state.iteration_results.append(
        {
            "iter": state.current_iter,
            "stage_name": current_stage.stage_name,
            "stage_goal": current_stage.stage_goal,
            "outputs": state.current_outputs,
            "complete_time": time.strftime("%Y-%m-%d %H:%M:%S"),
        }
    )
    state.current_outputs = []

    # 保存到JSON
    save_plan_to_json(state)

    # 切换到停止检查节点
    state.current_role = "check_stop"
    return state


def check_stop_node(state: AgentState) -> AgentState:
    """检查停止节点：阶段完成后等待1分钟询问是否停止"""
    print(f"\n===== 阶段{state.current_iter + 1}完成，等待1分钟确认是否停止 =====")
    stop_flag = False
    start_time = time.time()

    # 等待1分钟，期间检测输入
    while time.time() - start_time < 6:
        # 非阻塞输入（简化版，实际可改用多线程）
        try:
            import sys
            import select

            if sys.stdin in select.select([sys.stdin], [], [], 0)[0]:
                user_input = input("是否停止执行？(y/n)").strip().lower()
                if user_input == "y":
                    stop_flag = True
                    break
                else:
                    break
        except:
            pass
        time.sleep(1)

    if stop_flag:
        print(f"🔴 用户选择停止执行，当前已完成{state.current_iter + 1}个阶段")
        state.current_role = "end"
    else:
        print("🟢 1分钟无响应，继续执行下一个阶段")
        # 推进到下一轮
        state.current_iter += 1
        if state.current_iter < len(state.task_plan.iteration_stages):
            state.current_role = "architect"
        else:
            state.current_role = "end"

    return state


# ====================== 4. 路由函数 ======================
def role_router(state: AgentState) -> RoleType:
    """路由函数：根据当前角色分发到对应节点"""
    return state.current_role


# ====================== 5. 构建LangGraph（含流程图生成） ======================
def build_graph():
    """构建LangGraph流程图（生成Mermaid可视化文本）"""
    builder = StateGraph(AgentState)

    # 添加节点
    builder.add_node("product_manager", product_manager_node)
    builder.add_node("architect", architect_node)
    builder.add_node("developer", developer_node)
    builder.add_node("tester", tester_node)
    builder.add_node("check_stop", check_stop_node)

    # 设置入口点
    builder.set_entry_point("product_manager")

    # ========== 简化：固定边（无需路由，强制执行） ==========
    builder.add_edge("product_manager", "architect")  # 产品经理→架构师（必走）
    builder.add_edge("architect", "developer")  # 架构师→开发（必走）
    builder.add_edge("developer", "tester")  # 开发→测试（必走）
    builder.add_edge("tester", "check_stop")  # 测试→检查停止（必走）

    # ========== 仅保留check_stop的条件边（控制继续/终止） ==========
    builder.add_conditional_edges(
        "check_stop",
        role_router,
        {"architect": "architect", "end": END},  # 继续→下一轮架构师  # 停止→结束
    )

    # 编译图
    graph = builder.compile()

    output_graph_image(
        graph,
        "流程图表",  # 自定义保存路径/名称
    )

    return graph


def output_graph_image(graph, filename):
    try:
        png_data = graph.get_graph().draw_mermaid_png()
        output_file_dir = os.path.dirname(__file__)
        output_file_path = os.path.join(output_file_dir, filename + ".png")
        with open(output_file_path, "wb") as output_file:
            output_file.write(png_data)
    except Exception as e:
        print(e)


# ====================== 6. 运行主函数 ======================
if __name__ == "__main__":
    # 初始化状态
    state = AgentState(
        session_id="library_system_2026", plan_file_path="task_plan.json"
    )
    state.messages.append(HumanMessage(content="启动图书管理系统开发流程"))

    # 构建图（自动生成流程图）
    graph = build_graph()
    final_state = None

    # 流式执行
    # for step in graph.stream(state):
    #     final_state = step
    #     # 打印执行日志
    #     for node, node_state in step.items():
    #         print(f"\n【{node}节点执行完成】")
    #         print(f"当前阶段：{node_state.current_iter + 1}")
    #         print(f"当前角色：{node_state.current_role}")
    graph.invoke(state)
    # 输出最终结果
    if final_state:
        print("\n" + "=" * 60)
        print("===== 执行完成汇总 =====")
        state = list(final_state.values())[0]
        print(f"项目总目标：{state.task_plan.total_goal}")
        print(f"总阶段数：{len(state.task_plan.iteration_stages)}")
        print(
            f"已完成阶段数：{sum(1 for s in state.task_plan.iteration_stages if s.is_completed)}"
        )

        # 打印已完成阶段结果
        for res in state.iteration_results:
            print(f"\n--- 阶段{res['iter'] + 1}：{res['stage_name']} ---")
            for output in res["outputs"]:
                print(f"  【{output['role']}】生成文件：{output['files']}")
