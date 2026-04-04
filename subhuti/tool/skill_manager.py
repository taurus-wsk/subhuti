import os
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Callable, Optional

import yaml

from subhuti.storage.memory import Memory


@dataclass
class Skill:
    name: str
    description: str
    content: str
    func: Optional[Callable] = None


class SkillManager:
    def __init__(self):
        self.memory = Memory()
        self.skills: Dict[str, Skill] = {}
        # 【关键】初始化时自动注册所有技能
        self._register_default_skills()

    def load_skills(self):
        # ========================
        # 1. 先获取当前文件所在目录
        # ========================
        current_dir = Path(__file__).parent
        print(f"🔍 当前脚本目录: {current_dir}")
        project_root = current_dir.parent.parent
        # ========================
        # 2. 拼接技能目录（模仿 .git 风格）
        # ========================
        skill_root = project_root / ".subhuti" / "skill"
        print(f"📂 技能目标目录: {skill_root}")

        # ========================
        # 3. 检查目录是否存在
        # ========================
        if not skill_root.exists():
            print(f"⚠️  技能目录不存在，自动创建: {skill_root}")
            os.makedirs(skill_root, exist_ok=True)
        else:
            print(f"✅ 技能目录已存在: {skill_root}")

        # ========================
        # 4. 开始扫描加载
        # ========================
        for folder_name in os.listdir(skill_root):
            folder_path = skill_root / folder_name
            if not folder_path.is_dir():
                continue

            # 加载子文件夹里的 .md 技能文件
            for filename in os.listdir(folder_path):
                if filename.endswith(".md"):
                    md_file = folder_path / filename
                    self._parse_skill_file(md_file)

        print(f"\n🎉 技能加载完成，共加载 {len(self.skills)} 个技能")
        for name in self.skills:
            print(f"  - {name}")

    def _parse_skill_file(self, md_path: Path):
        try:
            with open(md_path, "r", encoding="utf-8") as f:
                content = f.read()

            match = re.match(r'---\n(.*?)\n---', content, re.DOTALL)
            if not match:
                return

            front_matter = yaml.safe_load(match.group(1))
            name = front_matter.get("name")
            desc = front_matter.get("description")

            if name and desc:
                self.skills[name] = Skill(
                    name=name,
                    description=desc,
                    content=content
                )
        except Exception as e:
            print(f"❌ 加载技能失败 {md_path}: {e}")

    def get_skill_prompt_for_ai(self):
        prompt = "可用技能：\n"
        for name, skill in self.skills.items():
            prompt += f"- {name}: {skill.description}-\n"
        return prompt

    def register_skill(self, skill: Skill):
        """注册技能"""
        self.skills[skill.name] = skill

    def get_skill(self, skill_name: str) -> Skill | None:
        """获取技能"""
        return self.skills.get(skill_name)

    def execute_skill(self, skill_name: str, **kwargs):
        """执行技能（AI 调用入口）"""
        skill = self.get_skill(skill_name)
        if not skill:
            return {"error": f"技能 {skill_name} 不存在"}
        return skill.func(**kwargs)

    def list_skills(self) -> list:
        """给AI看的技能列表"""
        return [
            {"name": s.name, "desc": s.description, "params": s.content}
            for s in self.skills.values()
        ]

    def _register_default_skills(self):
        """自动注册所有工具：记忆查询 + AI自由SQL"""
        self.register_skill(
            Skill(
                name="get_recent_tasks",
                description="获取最近 N 条任务历史记录",
                content="输入参数 limit: int，默认 5",
                func=self.memory.get_recent_tasks
            )
        )

        self.register_skill(
            Skill(
                name="ai_custom_sql_query",
                content="""
        支持自由编写 SELECT 语句查询任务执行流水、失败记录、技能使用情况、历史结果
        表名固定为：task_history
        ------------------------
        表结构与字段说明：
        id             INT     主键ID
        user_task      TEXT    用户原始需求/任务指令
        task_summary   TEXT    任务执行流水总结（做了什么）
        skill_used     TEXT    执行时使用的技能名称
        failed_reason  TEXT    失败原因（失败时才有）
        repair_suggest TEXT   修复建议（失败时才有）
        task_status    TEXT    任务状态：success / failed
        create_time    TIMESTAMP  任务创建时间
        ------------------------
        使用规则：
        1. 仅支持 SELECT 查询，禁止 UPDATE/INSERT/DELETE/DROP
        2. 必须使用正确的SQLite语法
        3. 建议使用 LIMIT 控制返回数量（最多20条）
        4. 可按状态、技能、时间进行筛选
        ------------------------
        参数：sql (str) → 合法的SELECT查询语句
        示例SQL：
        1. 查询最近5条失败任务：
        SELECT user_task, task_summary, failed_reason FROM task_history WHERE task_status='failed' ORDER BY create_time DESC LIMIT 5;

        2. 查询使用过某个技能的历史：
        SELECT * FROM task_history WHERE skill_used='go_init' LIMIT 5;
        """,
                description="【技能】AI 自定义 SQL 查询任务历史记忆库",
                func=self.memory.ai_custom_sql_query
            )
        )
