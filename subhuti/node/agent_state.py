import json
import time
from typing import List, Optional, Literal

from langchain_core.messages import BaseMessage
from pydantic import BaseModel, Field

# ====================== 1. 核心数据结构 ======================
RoleType = Literal[
    "product_manager", "architect", "developer", "tester", "check_stop", "end"
]


class FunctionOp(BaseModel):
    """单个函数操作模型（新增/修改）"""

    func_id: str = Field(description="抽象函数ID，格式：模块-阶段-序号（如book-1-002）")
    exec_id: str = Field(
        description="执行函数ID，格式：模块-阶段-序号-版本（如book-1-002-1）"
    )
    op_type: str = Field(
        description="操作类型",
        pattern="^(add|modify)$",  # 仅允许add/modify两种类型
        examples=["add", "modify"],
    )
    func_name: str = Field(description="函数名（含接口/结构体，如BookService.Create）")
    change_type: Optional[str] = Field(
        default=None,
        description="修改类型（仅modify操作需要），兼容型compatible/破坏性breaking",
        pattern="^(compatible|breaking)?$",
        examples=["compatible", "breaking"],
    )
    func_desc: str = Field(description="函数功能描述")
    input_params: str = Field(
        description="函数入参（完整签名，如ctx context.Context, book *model.Book）"
    )
    output_params: str = Field(description="函数出参（完整签名，如error/(int, error)）")
    max_lines: int = Field(
        default=99,
        ge=1,
        le=99,  # 限制行数1-99
        description="函数最大行数限制（默认99）",
    )
    required_stage: str = Field(description="函数生效阶段（如阶段5）")


class IterationStage(BaseModel):
    stage_name: str = Field(description="阶段名称")
    stage_goal: str = Field(description="阶段目标")
    is_completed: bool = Field(default=False, description="是否完成")
    is_executed: bool = Field(
        default=False, description="是否已执行（防止修改已执行阶段）"
    )
    execute_time: Optional[str] = Field(default=None, description="执行完成时间")
    function_ops: List[FunctionOp] = Field(
        default=[], description="阶段内的函数操作清单（新增/修改）"
    )


class TaskPlan(BaseModel):
    project_name: str = Field(description="项目名称", default_factory=str)
    background: str = Field(description="项目背景", default_factory=str)
    user_groups: List[str] = Field(description="用户群体", default_factory=list)
    core_scenes: List[str] = Field(description="核心场景", default_factory=list)
    iteration_stages: List[IterationStage] = Field(
        description="迭代阶段列表", default_factory=list
    )

    # 基础元信息
    plan_version: str = "v1.0"


class AgentState(BaseModel):
    # LangGraph 必需字段
    messages: List[BaseMessage] = Field(default_factory=list)
    # 基础标识
    plan_file_path: str = Field(
        default="plan.json", description="计划存储的JSON文件路径"
    )
    architect_file_path: str = Field(
        default="architect.json", description="计划存储的JSON文件路径"
    )
    # 任务计划（与JSON文件同步）
    task_plan: TaskPlan = Field(default_factory=TaskPlan)
    current_iter: int = Field(default=0, description="当前执行第几个迭代阶段")
    current_role: RoleType = Field(
        default="product_manager", description="当前执行角色"
    )

    subhuti_dir: str = Field(default=".subhuti_dir", description="配置文件存储位置")


def save_plan_to_json(state: AgentState):
    """将任务计划保存到JSON文件"""
    plan_dict = state.task_plan.model_dump()
    # 补充元信息
    plan_dict["current_iter"] = state.current_iter

    with open(state.plan_file_path, "w", encoding="utf-8") as f:
        json.dump(plan_dict, f, ensure_ascii=False, indent=4)
    print(f"✅ 计划已保存到 {state.plan_file_path}")


def check_stop_node(state: AgentState) -> AgentState:
    """检查停止节点：阶段完成后等待1分钟询问是否停止"""
    if state.current_iter >= len(state.task_plan.iteration_stages):
        state.current_role = "end"
        print(f"\n===== 阶段{state.current_iter }完成，直接结束 =====")
        return state
    print(f"\n===== 阶段{state.current_iter}完成，等待1分钟确认是否停止 =====")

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
        if not state.task_plan.iteration_stages[state.current_iter].is_completed:
            state.current_role = "architect"
        else:
            state.current_role = "end"

    return state


def build_task_plan_from_json(json_str: str) -> TaskPlan:
    # 解析JSON字符串为字典
    json_dict = json.loads(json_str)

    # 构建IterationStage列表（自动填充默认字段：is_completed/is_executed等）
    iteration_stages = [
        IterationStage(
            stage_name=stage["stage_name"],
            stage_goal=stage["stage_goal"],
            is_executed=stage["is_executed"],
            is_completed=stage["is_completed"],
            # 其他字段（is_completed/is_executed等）使用默认值
        )
        for stage in json_dict["iteration_stages"]
    ]

    # 构建完整的TaskPlan对象
    task_plan = TaskPlan(
        project_name=json_dict["project_name"],
        background=json_dict["background"],
        user_groups=json_dict["user_groups"],
        core_scenes=json_dict["core_scenes"],
        iteration_stages=iteration_stages,
        # 其他字段（plan_version/doc_root_dir等）使用默认值
    )
    return task_plan
