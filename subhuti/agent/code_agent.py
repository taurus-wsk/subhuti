import dataclasses
import json
import logging
import re
from typing import List

from langgraph.graph import StateGraph, END

from subhuti.agent.agent_state import AgentState, Message, TextContent, ThinkingContent, AnyContent, SkillUseContent, \
    ObservationContent, JudgeContent, AnswerContent
from subhuti.agent.doubao import DouBaoModel
from subhuti.tool.cmd_exce import execute_shell_command
from subhuti.tool.skill_manager import SkillManager

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


class CodeAgent:
    def __init__(self):
        self.agent = DouBaoModel()
        self.graph = self.build_subhuti_graph()
        self.skill_manager = SkillManager()
        self.skill_manager.load_skills()
        self.state = AgentState(messages=[])
        # 理智重试配置：最多2轮，每轮必须有改进，禁止无限循环
        self.max_retry_times = 2
        self.current_retry = 0
        self.max_loop = 5

    def node_ai_retrieval_decider(self, state: AgentState):
        user_input = self._get_last_user_input(state)

        prompt = f"""
    用户当前输入：{user_input}
    技能：{self.skill_manager.skills.get("ai_custom_sql_query")}
    规则：你是检索决策器，任务就判断根据用户输入是否需要执行sql查询，只输出sqlite 语句，无其他内容。
    判断是否需要输出sql语句，如果不需要sql语句 则输出 get_recent_tasks 。
    """
        raw = self.agent.generate("retrieval_decider", prompt)
        if raw == "get_recent_tasks":
            result = self.skill_manager.execute_skill(
                "get_recent_tasks",
                limit=5
            )
        else:
            result = self.skill_manager.execute_skill(
                "ai_custom_sql_query",
                sql=raw
            )
        # retrieval_context = json.dumps(result, ensure_ascii=False, default=str)
        state.messages[0].content.extend(result)
        return state

    def node_plan(self, state: AgentState):
        """【Plan 规划节点】只执行一次：生成最终目标 + 基础技能"""

        # ======================
        # 关键：重试场景 不重新 Plan！直接跳过
        # ======================
        if self.current_retry > 0:
            logger.info(f"🔁 重试模式，跳过重新规划，直接执行修复")
            return state

        # 首次执行才走规划
        # logger.info("🟢 首次执行，开始任务规划")

        prompt = f"""
    你是任务规划员，从全部技能列表中，拿出部分技能名及其描述，只输出严格合法JSON，禁止任何自然语言、解释、前缀或后缀。

    输出格式必须严格如下：
    {{
      "role": "ai",
      "content": [
        {{
          "type": "thinking",
          "thinking": "完整的需求分析+最终目标+执行计划，不少于40字",
          "skills": ["从全部技能列表中选择的技能名"] 
        }}
      ]
    }}

    全部技能列表：
    {self.skill_manager.get_skill_prompt_for_ai()}

    用户最终需求：
    {self._get_last_user_input(state)}
    """

        try:
            ai_json_str = self.agent.generate("plan", prompt)
            plan_content = self._parse_ai_json_to_message(ai_json_str)
            state.messages.append(plan_content)
            # logger.info("✅ 首次规划完成")
        except Exception as e:
            logger.error(f"规划节点出错: {e}")
            state.messages.append(Message(
                role="ai",
                content=[ThinkingContent(
                    thinking="规划异常，使用默认执行逻辑",
                    skills="shell_exec"
                )]
            ))

        return state

    def node_execute(self, state: AgentState):
        last_ai_msg = state.messages[-1]
        plan_content = None
        for item in last_ai_msg.content:
            if isinstance(item, ThinkingContent):
                plan_content = item
                break

        if not plan_content:
            return state

        user_goal = self._get_last_user_input(state)

        # ======================
        # 1. 准备技能列表
        # ======================
        skill_list = ""
        for k in plan_content.skills:
            skill = self.skill_manager.skills.get(k)
            if skill:
                skill_list += f"- {skill.content}\n"

        # ======================
        # 2. 判断上一步状态（关键！）
        # ======================
        last_obs = None
        for msg in reversed(state.messages):
            for item in msg.content:
                if isinstance(item, ObservationContent):
                    last_obs = item
                    break
            if last_obs:
                break

        # ======================
        # 3. 根据状态选提示词
        # ======================
        if not last_obs:
            # 首次执行
            prompt = self._get_first_execute_prompt(user_goal, skill_list)
        elif not last_obs.success:
            # 上一步失败 → 修复
            prompt = self._get_repair_prompt(user_goal, skill_list, last_obs)
        elif not last_obs.target_achieved:
            # 上一步成功但目标未完成 → 继续
            prompt = self._get_continue_prompt(user_goal, skill_list, last_obs)
        else:
            # 目标已达成 → 跳过
            return state

        # ======================
        # 4. 统一生成命令 + 执行
        # ======================
        try:
            ai_raw = self.agent.generate("execute", prompt)
            data = json.loads(ai_raw)

            res = SkillUseContent(
                skill_use=data["skill_use"],
                skill_cmd=data["skill_cmd"],
                reason=data["reason"],
                return_code=0,
                stdout="",
                stderr=""
            )

            # 统一执行（不管是修复还是继续）
            if self._is_dangerous_command(res.skill_cmd):
                res.return_code = -1
                res.stderr = "危险命令已拦截"
            else:
                exec_result = execute_shell_command(cmd_list=res.skill_cmd)
                res.return_code = exec_result.returncode
                res.stdout = exec_result.stdout[:500]
                res.stderr = exec_result.stderr[:500]

            state.messages[-1].content.append(res)
            logger.info(f"执行：{res.skill_cmd} | 返回码：{res.return_code}")

        except Exception as e:
            state.messages[-1].content.append(SkillUseContent(
                skill_use="system_bash",
                skill_cmd=[],
                reason="执行异常",
                return_code=-1,
                stdout="",
                stderr=f"执行失败：{str(e)}"
            ))

        return state

    def _get_first_execute_prompt(self, user_goal, skill_list):
        return f"""
        你是任务执行专家，目标是完成用户最终目标。
        优先使用技能，无技能时使用系统命令。
        必须输出完整可直接运行的 shell 命令。
    
        【最终目标】: {user_goal}
        【可用技能】:
        {skill_list}
    
        输出严格JSON：
        {{
          "reason": "简短说明",
          "skill_use": "技能名 或 system_bash",
          "skill_cmd": ["完整shell命令"]
        }}
        """

    def _get_repair_prompt(self, user_goal, skill_list, last_obs):
        return f"""
    上一步执行失败！请先修复问题，再继续任务。

    【最终目标】: {user_goal}
    【可用技能】:
    {skill_list}
    【失败原因】: {last_obs.root_cause}
    【修复建议】: {last_obs.repair_suggestion}

    输出严格JSON：
    {{
      "reason": "简短说明",
      "skill_use": "技能名 或 system_bash",
      "skill_cmd": ["完整shell命令"]
    }}
    """

    def _get_continue_prompt(self, user_goal, skill_list, last_obs):
        return f"""
    上一步执行成功，但目标未完成。请继续执行下一步，靠近最终目标。

    【最终目标】: {user_goal}
    【可用技能】:
    {skill_list}
    【上一步结果】: {last_obs.message}

    输出严格JSON：
    {{
      "reason": "简短说明",
      "skill_use": "技能名 或 system_bash",
      "skill_cmd": ["完整shell命令"]
    }}
    """

    def node_observation(self, state: AgentState):
        last_ai_msg = state.messages[-1]
        skill_use = None

        for item in last_ai_msg.content:
            if isinstance(item, SkillUseContent):
                skill_use = item

        if not skill_use:
            state.messages[-1].content.append(
                ObservationContent(
                    success=True,
                    target_achieved=True,
                    message="无需技能，目标已达成"
                )
            )
            return state

        # 命令执行失败（return_code != 0）
        if skill_use.return_code != 0:
            prompt = f"""
    任务执行失败！
    用户目标：{self._get_last_user_input(state)}
    技能：{skill_use.skill_use}
    命令：{skill_use.skill_cmd}
    错误：{skill_use.stderr}

    返回JSON：
    {{
      "root_cause": "原因",
      "repair_suggestion": "修复方案"
    }}
    """
            try:
                data = json.loads(self.agent.generate("observation", prompt))
                obs = ObservationContent(
                    success=False,
                    target_achieved=False,
                    message="执行失败",
                    root_cause=data["root_cause"],
                    repair_suggestion=data["repair_suggestion"]
                )
            except:
                obs = ObservationContent(
                    success=False,
                    target_achieved=False,
                    message="执行失败",
                    root_cause=skill_use.stderr,
                    repair_suggestion="请更换方案重试"
                )
            state.messages[-1].content.append(obs)
            return state

        # ======================
        # ✅ 命令执行成功（return_code=0）
        # 但：目标未必达成！
        # ======================
        prompt = f"""
    命令执行成功，请判断**用户的真实目标是否已经完全达成**。

    用户目标：{self._get_last_user_input(state)}
    执行技能：{skill_use.skill_use}
    执行命令：{skill_use.skill_cmd}
    标准输出：{skill_use.stdout}
    标准错误：{skill_use.stderr}

    请严格判断：
    target_achieved = true  # 目标完全达成
    target_achieved = false # 仅命令不报错，但目标未完成（需继续下一步）

    返回JSON格式：
    {{
      "target_achieved": true/false,
      "reason": "判断原因"
    }}
    """

        try:
            data = json.loads(self.agent.generate("observation_target", prompt))
            target_achieved = data["target_achieved"]
        except:
            target_achieved = True

        obs = ObservationContent(
            success=True,
            target_achieved=target_achieved,
            message=f"命令执行成功，目标{'已达成' if target_achieved else '未达成，需继续执行'}",
            root_cause=None,
            repair_suggestion=None
        )
        state.messages[-1].content.append(obs)
        return state

    def node_answer(self, state: AgentState):
        """【Answer 回答节点】拿完整5轮历史，生成友好、有指导意义的最终回答"""
        # 完整历史+全链路执行过程，全部给AI
        full_history = self._state_to_full_prompt(state)

        ANSWER_PROMPT = f"""
你是最终回答生成器，根据完整对话历史和执行全流程，生成自然、友好、有指导意义的最终回复。

完整对话与执行历史：
{full_history}

要求：
1. 口语化、不生硬、不啰嗦，符合命令行工具的交互风格
2. 成功场景：清晰告诉用户完成了什么，可直接使用
3. 失败场景：明确告诉用户根本原因，给出可落地的手动解决步骤
4. 绝对不提命令、返回码、技术细节、节点名称
5. 只输出最终回答，无任何多余内容
"""
        try:
            answer_text = self.agent.generate("answer", ANSWER_PROMPT)
        except Exception as e:
            logger.error(f"回答节点出错: {e}")
            answer_text = "任务处理完成，如有问题请检查相关配置后重试。"

        ac = AnswerContent(text=answer_text)
        state.messages[-1].content.append(ac)
        logger.info(f"执行结果：{answer_text}")
        res = self._state_to_full_prompt(state)
        return state

    def node_memory_save(self, state: AgentState):
        """
        【终极正确版】
        支持 1/2/3轮重试，自动提取：
        用户任务 + 最后一次执行技能 + 最终状态 + 最终失败原因 + 最终修复建议
        """
        # 1. 用户原始任务（永远取第一条 user 消息）
        user_task = None
        for msg in state.messages:
            if msg.role == "user":
                for item in msg.content:
                    if hasattr(item, "text") and item.type == "text":
                        user_task = item.text
                        break
                if user_task:
                    break

        # 2. 自动遍历所有消息，拿【最后一次执行的技能 + 最后一次失败信息】
        skill_used = None
        final_status = "success"
        failed_reason = None
        repair_suggest = None
        task_summary = "任务执行成功"

        for msg in reversed(state.messages):  # 倒序找最新的
            if msg.role != "ai":
                continue

            # 找最后一次执行的技能
            if not skill_used:
                for item in msg.content:
                    if isinstance(item, SkillUseContent):
                        skill_used = item.skill_use
                        break

            # 找最后一次失败原因 & 建议
            if not failed_reason:
                for item in msg.content:
                    if isinstance(item, ObservationContent) and not item.success:
                        failed_reason = item.root_cause
                        repair_suggest = item.repair_suggestion
                        final_status = "failed"
                        task_summary = f"执行技能 {skill_used} 失败"
                        break

        # 3. 存入记忆（无论重试多少次，都存最后一次结果）
        self.skill_manager.memory.save_task(
            user_task=user_task,
            task_summary=task_summary,
            skill_used=skill_used,
            failed_reason=failed_reason,
            repair_suggest=repair_suggest,
            task_status=final_status
        )

        logger.info(f"✅ 任务记忆已保存：{final_status} | 技能：{skill_used}")
        return state

    def router_judge(self, state: AgentState) -> str:
        """
        【LangGraph 标准写法】
        路由函数 = 决策 + 跳转
        返回："finish" 或 "replan"
        """
        last_ai_msg = state.messages[-1]
        obs: ObservationContent = last_ai_msg.content[-1]

        # 没有观测 或 执行成功 → 结束

        # --------------------------
        # 情况1：命令执行失败
        # --------------------------
        message = "任务执行成功，目标已达成"
        next_action = "finish"
        if not obs.success:
            if self.current_retry < self.max_retry_times:
                self.current_retry += 1
                next_action = "replan"
                message = "执行失败，将基于修复建议重新规划方案重试"
            else:
                self.current_retry = 0
                message = "执行失败，已达到最大重试次数，或问题无法通过自动修复解决，请手动检查后重试"
                next_action = "finish"
        else:
            if not obs.target_achieved:
                self.current_retry += 1
                message = "修复完成，继续执行目标任务"
                next_action = "replan"
            if self.max_loop == self.current_retry:
                message = "未修复，但已经超过最大执行次数，任务失败"
                next_action = "finish"
        judge = JudgeContent(
            next_action=next_action,
            message=message
        )
        state.messages[-1].content.append(judge)
        return next_action

    def build_subhuti_graph(self):
        """构建标准流水线+重试闭环的流程图"""
        workflow = StateGraph(AgentState)

        # 核心5节点，职责单一清晰
        workflow.add_node("ai_retrieval_decider", self.node_ai_retrieval_decider)
        workflow.add_node("plan", self.node_plan)
        workflow.add_node("execute", self.node_execute)
        workflow.add_node("observation", self.node_observation)
        workflow.add_node("answer", self.node_answer)
        workflow.add_node("memory_save", self.node_memory_save)

        workflow.set_entry_point("ai_retrieval_decider")

        workflow.add_edge("ai_retrieval_decider", "plan")
        workflow.add_edge("plan", "execute")
        workflow.add_edge("execute", "observation")

        # 智能路由：失败可重试→回到plan重新规划，成功/不可修复→到answer结束
        workflow.add_conditional_edges(
            "observation",
            self.router_judge,
            {
                "finish": "answer",
                "replan": "execute"
            }
        )

        # workflow.add_edge("answer", END)

        workflow.add_edge("answer", "memory_save")
        workflow.add_edge("memory_save", END)
        return workflow.compile()

    def run(self, user_input: str):
        """入口方法，每次运行重置状态，保证隔离"""
        # 每次新任务重置重试计数器
        self.current_retry = 0

        # 新增用户输入
        user_msg = Message(
            role="user",
            content=[TextContent(text=user_input)]
        )
        self.state.messages.append(user_msg)

        logger.info(f"开始处理用户需求：{user_input}")

        try:
            final_state = self.graph.invoke(self.state)
            self.state = final_state
            return final_state
        except Exception as e:
            logger.error(f"流程图执行出错: {e}")
            # 异常兜底
            error_msg = Message(
                role="ai",
                content=[
                    JudgeContent(status="failed", next_action="finish", message="系统执行出错"),
                    AnswerContent(text="执行过程中遇到了系统错误，请稍后再试。")
                ]
            )
            self.state.messages.append(error_msg)
            return self.state

    def _extract_commands_from_suggestion(self, suggestion: str) -> list:
        """从修复建议里提取所有以 `rm / mkdir / cp / mv / subhuti install` 开头的命令"""
        import re
        pattern = r'(rm -rf|subhuti install|mkdir|cd|go mod|cp|mv|chmod|apt install|yum install).*'
        commands = re.findall(pattern, suggestion)
        return [cmd.strip() for cmd in commands]

    # ==========================
    # 辅助工具方法
    # ==========================
    def _is_dangerous_command(self, cmd_list: List[str]) -> bool:
        """高危命令拦截，防止系统破坏"""
        dangerous_patterns = [
            r'rm\s+-rf\s+/', r'mkfs\s+', r'dd\s+if=/dev',
            r':\(\)\s*{\s*:\s*\|\s*:\s*&\s*}\s*;\s*:', r'chmod\s+-R\s+777\s+/',
            r'>\s*/dev/sd', r'mv\s+/\s+/dev/null', r'chattr\s+-i\s+/',
        ]
        cmd_str = ' '.join(cmd_list).lower()
        for pattern in dangerous_patterns:
            if re.search(pattern, cmd_str):
                return True
        return False

    def _state_to_full_prompt(self, state: AgentState) -> str:
        """完整状态转提示词，给Answer节点全量上下文"""
        messages_data = [dataclasses.asdict(msg) for msg in state.messages]
        return json.dumps(messages_data, ensure_ascii=False, default=str)

    def _get_last_user_input(self, state: AgentState) -> str:
        """获取用户最终需求，全程不跑偏"""
        for msg in reversed(state.messages):
            if msg.role == "user":
                for content in msg.content:
                    if isinstance(content, TextContent):
                        return content.text
        return ""

    def _parse_ai_json_to_message(self, json_str: str) -> Message:
        """解析规划节点的AI输出"""
        json_str = json_str.strip().strip("'\"")
        data = json.loads(json_str)
        role = data["role"]
        content_items = data["content"]
        content_list: List[AnyContent] = []
        for item in content_items:
            if item["type"] == "thinking":
                content_list.append(ThinkingContent(
                    thinking=item["thinking"],
                    skills=item.get("skills", [])
                ))
        return Message(role=role, content=content_list)
