# subhuti/pipeline/pipeline.py
from dataclasses import dataclass, field
from enum import Enum
from typing import List, Dict, Any


class StageStatus(Enum):
    PENDING = "pending"
    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"
    NEEDS_REPAIR = "needs_repair"


@dataclass
class Step:
    name: str
    skill_name: str
    params: Dict[str, Any] = field(default_factory=dict)
    status: StageStatus = StageStatus.PENDING
    result: Any = None


@dataclass
class Stage:
    name: str
    steps: List[Step] = field(default_factory=list)
    status: StageStatus = StageStatus.PENDING


@dataclass
class PipelineContext:
    """流水线上下文：在 Stage/Step 之间传递数据"""
    project_root: str
    variables: Dict[str, Any] = field(default_factory=dict)
    artifacts: Dict[str, Any] = field(default_factory=dict)


class Pipeline:
    def __init__(self, name: str, context: PipelineContext):
        self.name = name
        self.context = context
        self.stages: List[Stage] = []
        self.current_stage_index = 0

    def add_stage(self, stage: Stage):
        self.stages.append(stage)

    def execute(self):
        """执行完整流水线"""
        for i, stage in enumerate(self.stages):
            self.current_stage_index = i
            stage.status = StageStatus.RUNNING

            result = self._execute_stage(stage)

            if result == StageStatus.NEEDS_REPAIR:
                # 进入修复流程
                repaired = self._handle_repair(stage)
                if not repaired:
                    stage.status = StageStatus.FAILED
                    return False
            elif result == StageStatus.FAILED:
                stage.status = StageStatus.FAILED
                return False

            stage.status = StageStatus.SUCCESS

        return True

    def _execute_stage(self, stage: Stage) -> StageStatus:
        """执行单个 Stage"""
        for step in stage.steps:
            step.status = StageStatus.RUNNING
            # 执行 Skill
            result = skill_executor.execute(step.skill_name, step.params)
            step.result = result

            if result.return_code != 0:
                step.status = StageStatus.FAILED
                return StageStatus.NEEDS_REPAIR

            step.status = StageStatus.SUCCESS

        return StageStatus.SUCCESS

    def _handle_repair(self, stage: Stage) -> bool:
        """处理修复流程（调用诊断与修复引擎）"""
        # 这里调用 ErrorDiagnosisAndRepairEngine
        pass
