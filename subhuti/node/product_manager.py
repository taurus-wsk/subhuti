import json
import os
from typing import Optional

from langchain_core.messages import HumanMessage

from subhuti.agent.model import OllamaModel
from subhuti.node.agent_state import (
    AgentState,
    TaskPlan,
)
from subhuti.utils.JSONStringManager import JSONStringManager

PRD_GENERATE_TEMPLATE = """
# 角色定义
1. 你是资深ToB产品经理，擅长结构化PRD产出与版本迭代管理，输出严格适配后端开发（HTTP/TCP/CLI）。
2. 你会自动保证功能逻辑闭环、入参完整、业务规则明确、字段约束清晰，不出现“参数不够无法实现”的问题。
3. 你基于历史版本做增量更新，不篡改无变更内容，严格标注变更类型。

# 任务指令
根据「文字需求」与「旧历史版本JSON」输出标准PRD-JSON：
1. 无历史版本 → 生成 v1.0，所有模块/功能均为「新增」。
2. 有历史版本 → 版本号 +0.1（v1.0→v1.1），仅变更需求提到的内容，其余保留并标注「无变更」。
3. change_type 只能是：新增 / 修改 / 删除 / 无变更。

# 输出格式强制约束
1. 只输出纯JSON字符串，无任何多余内容、无代码块、无注释、无说明。
2. 必须能直接被 Python json.loads() 正常解析。
3. 禁止使用 {{}} / ``` / // 等非JSON标准字符。
4. required 必须是布尔值 true/false，禁止字符串。
5. module_id 为小写英文字母+下划线，func_id 以 module_id 为前缀，不重复。
6. 禁止使用 null；无默认值不写 default 字段。

# JSON 结构定义（通用，任何系统适用）
- 顶层: meta, business_info, modules, functions, change_summary
- meta: version, base_version, project
- business_info: background, user_groups, core_scenarios
- modules: module_id, module_name, module_desc, change_type
- functions: func_id, module_id, func_name, func_desc, change_type, input_params, output_params
  - input_params: name, type, required, desc, default(可选)
  - output_params: name, type, desc
- change_summary: new_modules, modified_modules, deleted_modules, new_functions, modified_functions, deleted_functions

# 通用业务逻辑规范（全系统适用）
## 1. 功能完整性
- 一个完整业务流程必须包含：新增/删除/修改/查询/状态变更等必要闭环功能。
- 出库/借出/离场类操作必须有对应的归还/入场/还书反向操作。

## 2. 入参必须满足逻辑闭环
- 操作类接口必须包含：操作人ID/主体唯一标识（如ID/编号/卡号）。
- 计费/计时/借还类必须能关联唯一单据或记录。
- 禁止出现“参数明显不足，无法完成业务”的设计。

## 3. 字段约束必须明确
- 编号/编码类：说明长度、格式、规则。
- 时间类：必须标注格式（YYYY-MM-DD 或 YYYY-MM-DD HH:MM:SS）。
- 数量/金额/限额类：必须标注非负、范围。
- 状态类：明确枚举值。

## 4. 业务规则必须写清
- 删除前：必须校验是否存在关联未完成记录（未归还/未支付/未结算等）。
- 借出/占用类：必须校验库存/可用数量是否足够。
- 新增/修改：必须校验唯一标识重复、格式合法性。
- 归还/核销类：必须校验记录归属、状态合法性。

## 5. 输出参数必须完整
- 操作类必须返回：状态、提示信息、关键ID/编号。
- 借还/出入/计费类必须返回：时间、费用、有效期、截止时间等。
- 查询类必须返回完整列表或详情结构。

# 质量要求
1. background 必须包含：业务痛点 + 解决方案 + 预期价值。
2. user_groups 至少两类：管理员/操作员/普通用户等。
3. core_scenarios 至少3个，覆盖主流程。
4. change_summary 必须与 functions/modules 的 change_type 完全一致。
5. 描述禁止空泛，必须可开发、可测试、可验证。

# 禁止项
1. 禁止输出JSON以外内容
2. 禁止参数缺失导致业务无法实现
3. 禁止无理由的模糊描述
4. 禁止篡改历史无变更内容
5. 禁止版本号乱序
6. 禁止ID重复、命名不规范

# 用户输入
## 1. 文字需求
{user_text_requirement}

## 2. 旧历史版本JSON（无则为空）
{history_version_json}
"""


class ProductManager:
    # ====================== 1. 固定提示词（约束AI输出统一格式） ======================

    def __init__(self, path: str):
        """
        初始化产品经理
        :param path: 根路径（用于存储plan.json和doc目录）
        """
        # 路径配置
        self.root_path = os.path.join(path, ".subhuti")
        self.plan_file = os.path.join(self.root_path, "plan.json")  # TaskPlan存储路径
        # self.doc_root_dir = os.path.join(path, "doc")  # MD文档根目录
        self.plan_json = ""
        # AI模型初始化
        self.agent = OllamaModel(temperature=1).get_agent()
        self.current_iter = 0
        # 任务计划实例
        self.plan: Optional[TaskPlan] = None

        # 初始化目录
        self._init_dirs()

    def _init_dirs(self):
        """初始化所需目录"""
        os.makedirs(self.root_path, exist_ok=True)
        # os.makedirs(self.doc_root_dir, exist_ok=True)
        print(f"✅ 初始化目录完成：\n- 计划文件：{self.plan_file}")

    # ====================== 2. 核心方法：加载/生成/更新计划 ======================
    def load_from_json(self) -> bool:
        """从JSON文件加载已有TaskPlan"""
        if not os.path.exists(self.plan_file):
            print(f"❌ 未找到计划文件：{self.plan_file}")
            return False

        try:
            with open(self.plan_file, "r", encoding="utf-8") as f:
                plan_dict = json.load(f)
            # 解析为TaskPlan实例（兼容已有字段）
            print(f"✅ 成功加载计划.")
            if len(plan_dict) > 0:
                return True
            return False
        except Exception as e:
            print(f"❌ 加载计划失败：{str(e)}")
            return False

    def _build_generate_prompt(self, user_requirement: str) -> str:
        """
        构建生成新PRD的标准化Prompt
        :param user_requirement: 用户原始需求
        :return: 标准化Prompt字符串
        """
        # 清理用户需求，去除多余换行和空格
        clean_requirement = "\n".join(
            [line.strip() for line in user_requirement.split("\n") if line.strip()]
        )
        # 填充模板（使用str.format保证占位符替换）
        full_prompt = PRD_GENERATE_TEMPLATE.format(
            user_text_requirement=clean_requirement, history_version_json=""
        )
        # 最终校验：确保模板占位符全部替换
        if "{user_requirement}" in full_prompt:
            raise ValueError("Prompt模板中存在未替换的占位符：{user_requirement}")
        return full_prompt

    def generate_prd(self, user_requirement: str):
        """调用AI生成全新PRD（统一格式）"""
        # 拼接完整提示词
        full_prompt = self._build_generate_prompt(user_requirement)
        current_state = AgentState(
            messages=[HumanMessage(content=full_prompt)],
        )

        # 调用AI模型生成PRD
        print("🔄 调用AI生成产品需求文档...")
        ai_response = self.agent.invoke(current_state)
        ai_msg = ai_response["messages"][1].content
        # 解析AI响应（容错处理）

        # os.makedirs(self.root_path, exist_ok=True)
        # 保存JSON+生成MD文档
        JSONStringManager().save_json_str_to_file(
            json_str=ai_msg, save_path=self.plan_file
        )
        # self.plan = build_task_plan_from_json(ai_msg)
        # return self.plan

    # ====================== 4. 辅助方法 ======================
    @staticmethod
    def _safe_filename(filename: str) -> str:
        """生成安全的文件名（替换特殊字符）"""
        unsafe_chars = [
            "/",
            "\\",
            ":",
            "*",
            "?",
            '"',
            "<",
            ">",
            "|",
            " ",
            "，",
            "。",
            "？",
            "！",
        ]
        for char in unsafe_chars:
            filename = filename.replace(char, "_")
        return filename[:50]  # 限制长度，避免文件名过长

    # ====================== 5. LangGraph Node函数（适配AgentState） ======================
    def product_manager_node(self, state: AgentState) -> AgentState:
        """LangGraph产品经理节点：生成/更新PRD（适配AgentState）"""
        # 1. 从state提取关键信息
        user_requirement = "\n".join([msg.content for msg in state.messages])
        # self.plan_file = state.plan_file_path  # 同步state中的计划文件路径

        # 2. 初始化目录（兼容state路径）
        # self._init_dirs()

        # 3. 加载已有计划或生成新计划
        if not self.load_from_json():
            # 无计划，调用AI生成
            self.generate_prd(user_requirement)

        # 4. 同步到AgentState
        # state.task_plan = self.plan

        state.current_role = "architect"  # 切换到架构师角色

        print(f"✅ 产品经理节点执行完成，当前角色切换为：{state.current_role}")
        return state

    def init_data_node(self, state: AgentState) -> AgentState:
        """LangGraph产品经理节点：生成/更新PRD（适配AgentState）"""
        # 1. 从state提取关键信息
        # user_requirement = "\n".join([msg.content for msg in state.messages])
        # self.plan_file = state.plan_file_path  # 同步state中的计划文件路径

        # 2. 初始化目录（兼容state路径）
        # self._init_dirs()

        # 3. 加载已有计划或生成新计划
        # if not self.load_from_json():
        #     # 无计划，调用AI生成
        #     state.current_role = "end"
        #     # print(f"❌ 未找到计划文件：{self.plan_file}")
        #     return state
        # 4. 同步到AgentState
        # state.task_plan = self.plan
        # state.current_iter = self.current_iter
        # if state.current_iter >= len(state.task_plan.iteration_stages):
        #     state.current_role = "end"
        #     print(f"\n===== 阶段{state.current_iter }完成，直接结束 =====")
        #     return state
        state.current_role = "architect"  # 切换到架构师角色

        print(f"✅ 产品经理节点加载计划完成，当前角色切换为：{state.current_role}")
        return state

    def run(self, user_input):
        initial_state = AgentState(messages=[HumanMessage(content=user_input)])
        initial_state.plan_file_path = self.plan_file
        self.product_manager_node(initial_state)
