from typing import List, Literal, Optional

from pydantic import BaseModel, Field


# ---------------- 基础子模型 ----------------
class UserGroup(BaseModel):
    """用户群体模型（核心/次要用户）"""

    type: Literal["核心用户", "次要用户"] = Field(
        description="用户类型，仅支持核心用户/次要用户"
    )
    name: str = Field(description="用户群体名称，如图书馆管理员、车主")
    desc: str = Field(description="用户特征及核心诉求描述")


class CoreScenario(BaseModel):
    """核心业务场景模型"""

    scenario_id: str = Field(description="场景唯一标识，如sc_1、sc_2")
    name: str = Field(description="场景名称，如车辆进入停车场")
    desc: str = Field(description="场景描述，包含用户核心操作流程")


class MetaInfo(BaseModel):
    """项目元信息模型"""

    version: str = Field(description="当前版本号，如v1.0、v1.1")
    base_version: str = Field(description="基于的历史版本号，全新版本为空字符串")
    project: str = Field(description="项目名称，如图书馆管理系统、停车场管理系统")
    update_time: str = Field(description="更新时间，格式为YYYY-MM-DD")


class ModuleInfo(BaseModel):
    """模块信息模型"""

    module_id: str = Field(
        description="模块唯一标识（小写），如vehicle_entry、record_management"
    )
    module_name: str = Field(description="模块名称，如车辆进入管理、记录管理")
    module_desc: str = Field(description="模块核心职责描述")
    change_type: Literal["新增", "修改", "删除", "无变更"] = Field(
        description="模块变更类型"
    )


class InputParam(BaseModel):
    """函数入参模型"""

    name: str = Field(description="参数名称，如vehicle_id、record_id")
    type: str = Field(description="参数类型，如string、int、float、object、[]object")
    required: bool = Field(description="参数是否必填")
    desc: str = Field(description="参数描述")
    default: Optional[str] = Field(
        default=None, description="默认值（仅非必填参数有值）"
    )


class OutputParam(BaseModel):
    """函数出参模型"""

    name: str = Field(description="参数名称，如record_id、fee、record_info")
    type: str = Field(description="参数类型，如string、float、object、[]object")
    desc: str = Field(description="参数描述")


class FunctionInfo(BaseModel):
    """函数信息模型"""

    func_id: str = Field(
        description="函数唯一标识，如vehicle_entry_record、query_record"
    )
    module_id: str = Field(description="所属模块ID，关联modules中的module_id")
    func_name: str = Field(description="函数名称，如记录车辆进入、查询记录")
    func_desc: str = Field(description="函数描述，包含核心业务规则")
    change_type: Literal["新增", "修改", "删除", "无变更"] = Field(
        description="函数变更类型"
    )
    input_params: List[InputParam] = Field(description="函数入参列表")
    output_params: List[OutputParam] = Field(description="函数出参列表")


class ChangeSummary(BaseModel):
    """版本变更汇总模型"""

    new_modules: List[str] = Field(description="新增的模块ID列表")
    modified_modules: List[str] = Field(description="修改的模块ID列表")
    deleted_modules: List[str] = Field(description="删除的模块ID列表")
    new_functions: List[str] = Field(description="新增的函数ID列表")
    modified_functions: List[str] = Field(description="修改的函数ID列表")
    deleted_functions: List[str] = Field(description="删除的函数ID列表")


# ---------------- 顶层总模型 ----------------
class ParkingLotRequirement(BaseModel):
    """停车场管理系统需求总模型（适配所有版本）"""

    meta: MetaInfo = Field(description="项目元信息")
    business_info: BaseModel = Field(
        description="业务核心信息"
    )  # 动态兼容business_info的子结构
    modules: List[ModuleInfo] = Field(description="模块列表")
    functions: List[FunctionInfo] = Field(description="函数列表")
    change_summary: ChangeSummary = Field(description="版本变更汇总")


# ---------------- 业务信息子模型（补充） ----------------
class BusinessInfo(BaseModel):
    """业务核心信息模型（独立拆分，便于扩展）"""

    background: str = Field(description="项目背景，包含业务痛点+解决方案+预期价值")
    user_groups: List[UserGroup] = Field(description="用户群体列表，至少2类")
    core_scenarios: List[CoreScenario] = Field(description="核心业务场景列表，3-6个")


# ---------------- 扩展：替换顶层模型的business_info类型（精准匹配） ----------------
class ParkingLotRequirementV2(BaseModel):
    """精准匹配的停车场需求总模型（推荐使用）"""

    meta: MetaInfo = Field(description="项目元信息")
    business_info: BusinessInfo = Field(description="业务核心信息")
    modules: List[ModuleInfo] = Field(description="模块列表")
    functions: List[FunctionInfo] = Field(description="函数列表")
    change_summary: ChangeSummary = Field(description="版本变更汇总")
