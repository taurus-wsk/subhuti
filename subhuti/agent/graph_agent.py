import json
import json
import logging
import re
from typing import Literal, List

from langgraph.graph import StateGraph, END

from subhuti.agent.agent_state import AgentState, Message, TextContent, ThinkingContent, AnyContent, SkillUseContent, \
    ObservationContent, JudgeContent, AnswerContent
from subhuti.agent.doubao import DouBaoModel
from subhuti.tool.cmd_exce import execute_shell_command
from subhuti.tool.skill_manager import SkillManager

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


class AgentGraph:
    def __init__(self):
        self.agent = DouBaoModel()
        self.graph = self.build_subhuti_graph()
        self.skill_manager = SkillManager()
        self.skill_manager.load_skills()
        self.state = AgentState(messages=[])
        # 重试计数器，防止无限重试
        self.retry_count = 0
        self.max_retries = 2

    def node_thought(self, state: AgentState):
        """意图分类：判断是否需要定义目标调用 Skill"""
        # 如果是重试，重置技能列表
        if self.retry_count > 0:
            logger.info(f"第 {self.retry_count} 次重试")

        prompt = """
你是结构化思考节点（thinking），只输出严格合法JSON，禁止任何自然语言、解释、前缀或后缀。

输出格式必须严格如下：
{
  "role": "ai",
  "content": [
    {
      "type": "thinking",
      "thinking": "完整分析用户需求，明确目标，判断是否需要调用技能，不少于20字",
      "skills": ["技能名"]
    }
  ]
}

规则：
1. thinking 字段必须完整描述需求分析+目标+是否调用技能，不少于20字，不可过短。
2. 可用技能列表会单独提供，如果需要调用技能，把技能名称放入 skills 数组。
3. 不需要调用任何技能时，skills 必须为空数组 []。
4. 只输出JSON，无任何其他内容。
5. 必须输出完整结构，不可省略任何字段。
"""
        final_prompt = prompt + self.skill_manager.get_skill_prompt_for_ai() + self._user_to_prompt(state)

        try:
            ai_json_str = self.agent.generate("thinking", final_prompt)
            thinking_content = self._parse_ai_json_to_message(ai_json_str)
            state.messages.append(thinking_content)
        except Exception as e:
            logger.error(f"思考节点出错: {e}")
            state.messages.append(Message(
                role="ai",
                content=[ThinkingContent(
                    thinking="我需要分析用户需求，但暂时遇到了一些问题，我会尝试直接处理。",
                    skills=[]
                )]
            ))

        return state

    def node_action(self, state: AgentState):
        """Skill 执行器：调用 scripts/ 下真实函数"""
        last_ai_msg = state.messages[-1]
        thinking_content = None
        for item in last_ai_msg.content:
            if isinstance(item, ThinkingContent):
                thinking_content = item
                break

        if not thinking_content or not thinking_content.skills:
            return state

        skill_name = thinking_content.skills[0]
        if skill_name not in self.skill_manager.skills:
            logger.error(f"找不到技能: {skill_name}")
            state.messages[-1].content.append(SkillUseContent(
                skill_name=skill_name,
                skill_cmd=[],
                return_code=-1,
                stdout="",
                stderr=f"SKILL_NOT_FOUND: {skill_name}"
            ))
            return state

        skill = self.skill_manager.skills[skill_name]
        user_input = self._get_last_user_input(state)

        prompt = f"""
你是技能执行器，根据技能说明，输出一个或者多个可执行的命令。

技能说明：
{skill.content}

用户需求：{user_input}
AI的思考：{thinking_content.thinking}
需要调用技能：{skill_name}

输出严格JSON格式，禁止任何其他文字：
{{
  "type": "skill_use",
  "skill_name": "{skill_name}",
  "skill_cmd": ["这里填可执行的shell命令"]
}}
"""

        try:
            ai_json_str = self.agent.generate("action", prompt)
            res = self._parse_skill_use(ai_json_str)

            exec_result = execute_shell_command(cmd_list=res.skill_cmd)
            res.return_code = exec_result.returncode
            res.stdout = exec_result.stdout
            res.stderr = exec_result.stderr

            state.messages[-1].content.append(res)
        except Exception as e:
            logger.error(f"执行节点出错: {e}")
            state.messages[-1].content.append(SkillUseContent(
                skill_name=skill_name,
                skill_cmd=[],
                return_code=-1,
                stdout="",
                stderr=f"EXEC_ERROR: {str(e)}"
            ))

        return state

    def node_observation(self, state: AgentState):
        """根据工具结果，生成精准的观测总结"""
        last_ai_msg = state.messages[-1]
        skill_use = None
        for item in last_ai_msg.content:
            if isinstance(item, SkillUseContent):
                skill_use = item
                break

        if not skill_use:
            return state

        # 智能分析错误类型
        error_analysis = self._analyze_error(skill_use)

        summary = f"""执行 {skill_use.skill_name} 技能
状态：{error_analysis['status']}
原因：{error_analysis['reason']}"""

        res = ObservationContent(summary=summary)
        state.messages[-1].content.append(res)
        return state

    def node_judge(self, state: AgentState):
        """智能决策器：根据错误类型决定下一步"""
        last_ai_msg = state.messages[-1]

        has_skill = False
        for item in last_ai_msg.content:
            if isinstance(item, (ThinkingContent, SkillUseContent)):
                if isinstance(item, ThinkingContent) and item.skills:
                    has_skill = True
                if isinstance(item, SkillUseContent):
                    has_skill = True

        observation = None
        for item in last_ai_msg.content:
            if isinstance(item, ObservationContent):
                observation = item
                break

        if not has_skill or not observation:
            judge = JudgeContent(
                status="success",
                next_action="finish",
                message="我已经理解了您的需求，现在为您提供帮助。"
            )
            state.messages[-1].content.append(judge)
            return state

        # 智能判断逻辑
        error_analysis = self._parse_observation(observation.summary)

        # 判断是否可以重试
        can_retry = error_analysis.get('can_retry', False)
        should_retry = can_retry and (self.retry_count < self.max_retries)

        if should_retry:
            status = "need_retry"
            next_action = "rethink"
            message = error_analysis.get('retry_message', '遇到了一些小问题，我再试一次。')
            self.retry_count += 1
        else:
            status = error_analysis.get('status', 'failed')
            next_action = "finish"
            message = error_analysis.get('user_message', '执行失败，请稍后再试。')
            # 重置重试计数器
            self.retry_count = 0

        judge = JudgeContent(
            status=status,
            next_action=next_action,
            message=message
        )

        state.messages[-1].content.append(judge)
        return state

    def node_answer(self, state: AgentState):
        """最终整理回答：给用户明确的解决方向"""
        last_ai_msg = state.messages[-1]
        judge = None
        for item in last_ai_msg.content:
            if isinstance(item, JudgeContent):
                judge = item
                break

        if not judge:
            answer_text = "我已经完成了您的请求。"
        else:
            # 根据不同的错误类型，生成不同的回答
            answer_text = self._generate_answer_from_judge(judge)

        ac = AnswerContent(text=answer_text)
        state.messages[-1].content.append(ac)

        logger.info(f"最终回答: {answer_text}")
        return state

    def router_judge(self, state: AgentState) -> Literal["finish", "rethink"]:
        last_msg = state.messages[-1]
        judge = None
        for item in last_msg.content:
            if isinstance(item, JudgeContent):
                judge = item
                break

        if judge and judge.next_action == "rethink":
            return "rethink"

        return "finish"

    def build_subhuti_graph(self):
        workflow = StateGraph(AgentState)

        workflow.add_node("thought", self.node_thought)
        workflow.add_node("action", self.node_action)
        workflow.add_node("observation", self.node_observation)
        workflow.add_node("judge", self.node_judge)
        workflow.add_node("answer", self.node_answer)

        workflow.set_entry_point("thought")

        workflow.add_edge("thought", "action")
        workflow.add_edge("action", "observation")
        workflow.add_edge("observation", "judge")

        workflow.add_conditional_edges(
            "judge",
            self.router_judge,
            {
                "finish": "answer",
                "rethink": "thought"
            }
        )

        workflow.add_edge("answer", END)
        return workflow.compile()

    def run(self, user_input: str):
        # 重置重试计数器
        self.retry_count = 0

        self.trim_message_history()

        user_msg = Message(
            role="user",
            content=[TextContent(text=user_input)]
        )
        self.state.messages.append(user_msg)

        logger.info(f"处理用户输入: {user_input}")

        try:
            final_state = self.graph.invoke(self.state)
            self.state = final_state
            return final_state
        except Exception as e:
            logger.error(f"执行图出错: {e}")
            error_msg = Message(
                role="ai",
                content=[
                    JudgeContent(
                        status="failed",
                        next_action="finish",
                        message="执行过程中遇到了一些问题，请稍后再试。"
                    ),
                    AnswerContent(text="执行过程中遇到了一些问题，请稍后再试。")
                ]
            )
            self.state.messages.append(error_msg)
            return self.state

    def trim_message_history(self, max_rounds: int = 3):
        max_messages = max_rounds * 2
        if len(self.state.messages) > max_messages:
            self.state.messages = self.state.messages[-max_messages:]
            logger.info(f"裁剪历史消息，保留最近 {max_rounds} 轮")

    # ==========================
    # 辅助方法：智能错误分析
    # ==========================
    def _analyze_error(self, skill_use: SkillUseContent) -> dict:
        """智能分析错误类型"""
        stderr = skill_use.stderr
        returncode = skill_use.return_code

        if returncode == 0:
            return {
                'status': '成功',
                'reason': '命令执行成功',
                'can_retry': False,
                'user_message': '执行成功！',
                'status_code': 'success'
            }

        # 错误码分析
        error_patterns = [
            {
                'pattern': r'No such file or directory|SKILL_NOT_FOUND',
                'status': '失败',
                'reason': '找不到技能执行文件',
                'can_retry': False,
                'user_message': f'找不到 {skill_use.skill_name} 技能的执行文件，请检查技能是否正确安装。',
                'status_code': 'file_not_found'
            },
            {
                'pattern': r'Permission denied',
                'status': '失败',
                'reason': '没有执行权限',
                'can_retry': False,
                'user_message': '没有执行权限，请检查文件权限设置。',
                'status_code': 'permission_denied'
            },
            {
                'pattern': r'command not found',
                'status': '失败',
                'reason': '命令不存在',
                'can_retry': False,
                'user_message': '系统找不到所需的命令，请检查环境配置。',
                'status_code': 'cmd_not_found'
            },
            {
                'pattern': r'EXEC_ERROR',
                'status': '失败',
                'reason': '执行过程出错',
                'can_retry': True,
                'retry_message': '执行过程遇到了一些问题，我再试一次。',
                'user_message': '执行过程遇到了一些问题，请稍后再试。',
                'status_code': 'exec_error'
            }
        ]

        for pattern in error_patterns:
            if re.search(pattern['pattern'], stderr):
                return pattern

        # 默认错误
        return {
            'status': '失败',
            'reason': '执行失败',
            'can_retry': True,
            'retry_message': '遇到了一些小问题，我再试一次。',
            'user_message': '执行失败，请稍后再试。',
            'status_code': 'unknown_error'
        }

    def _parse_observation(self, summary: str) -> dict:
        """从观测总结中解析错误信息"""
        result = {
            'status': 'failed',
            'can_retry': False,
            'user_message': '执行失败，请稍后再试。'
        }

        if '状态：成功' in summary:
            result['status'] = 'success'
            result['user_message'] = '执行成功！'
            return result

        # 根据不同的错误原因设置不同的消息
        if '找不到技能执行文件' in summary:
            result['user_message'] = '找不到技能执行文件，请检查技能是否正确安装。'
        elif '没有执行权限' in summary:
            result['user_message'] = '没有执行权限，请检查文件权限设置。'
        elif '命令不存在' in summary:
            result['user_message'] = '系统找不到所需的命令，请检查环境配置。'
        elif '执行过程出错' in summary:
            result['can_retry'] = True
            result['retry_message'] = '执行过程遇到了一些问题，我再试一次。'

        return result

    def _generate_answer_from_judge(self, judge: JudgeContent) -> str:
        """根据决策结果生成友好回答"""
        message = judge.message

        # 如果是重试中，给出更友好的提示
        if judge.status == "need_retry":
            return f"{message} 请稍候..."

        # 针对不同的错误类型，给出更具体的解决方向
        error_answers = {
            "找不到技能执行文件": "创建失败，系统找不到对应的执行工具。请检查技能是否正确安装，或联系管理员确认配置。",
            "没有执行权限": "执行失败，没有足够的权限。请检查文件权限设置后再试。",
            "命令不存在": "执行失败，系统缺少必要的命令。请检查环境配置后再试。",
        }

        for error_key, answer in error_answers.items():
            if error_key in message:
                return answer

        # 默认回答
        return message

    def _get_last_user_input(self, state: AgentState) -> str:
        for msg in reversed(state.messages):
            if msg.role == "user":
                for content in msg.content:
                    if isinstance(content, TextContent):
                        return content.text
        return ""

    def _user_to_prompt(self, state: AgentState) -> str:
        user_input = self._get_last_user_input(state)
        return f"\n用户输入：\n{user_input}"

    def _parse_ai_json_to_message(self, json_str: str) -> Message:
        json_str = json_str.strip().strip("'\"")
        data = json.loads(json_str)

        role = data["role"]
        content_items = data["content"]

        content_list: List[AnyContent] = []
        for item in content_items:
            t = item["type"]
            if t == "thinking":
                content_list.append(ThinkingContent(
                    thinking=item["thinking"],
                    skills=item.get("skills", [])
                ))

        return Message(role=role, content=content_list)

    def _parse_skill_use(self, json_str: str) -> SkillUseContent:
        data = json.loads(json_str.strip().strip("'\""))
        return SkillUseContent(
            skill_name=data.get("skill_name"),
            skill_cmd=data.get("skill_cmd", [])
        )
