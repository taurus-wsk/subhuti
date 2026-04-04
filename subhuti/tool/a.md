1. thought_node 思考做什么
2. action_node 调用工具
3. observation_node 工具返回
4. judge_node 是否继续
5. answer_node 最终回答

思考 （我要做什么）
可以直接返回就到 最终回答
如果是要做东西就是设定一个目标 ，去寻找可以用的 skill 调用 -》
获取 工具返回结果 -》
ai 思考 工具返回了什么 -》
ai 思考是否完成了目标
完成就最终回答→ 结束
没完成就循环到-〉入口的思考 我要做什么

用户输入
↓
thought（思考+目标）
↓
action（调用Skill）
↓
observation（观察结果）
↓
judge（是否完成）
↓
├── 完成 → answer → 结束
└── 未完成 → 回到 thought 循环

start
↓
intent_classify（意图分类：小模型超快）
↓
├─→ router_intent
│ ├─→ chat → direct_answer → final_answer → end
│ └─→ skill → skill_executor（调用scripts函数）
│ ↓
│ router_loop_or_end
│ ↙ ↘
└── think_again final_answer → end

```json
{
  "messages": [
    {
      "role": "user",
      "content": [
        {
          "type": "text",
          "text": "帮我创建golang demo项目"
        }
      ],
      "create_time": "2026-04-03 20:31:28"
    },
    {
      "role": "ai",
      "content": [
        {
          "type": "thinking",
          "thinking": "用户需求是创建一个Golang demo项目，目标是完成Go项目的初始化搭建，需要调用对应技能生成符合要求的Go项目结构，因此需要调用go-project技能",
          "skills": [
            "go-project"
          ]
        },
        {
          "type": "skill_use",
          "skill_cmd": [
            "python go-project.py demo"
          ],
          "skill_name": "go-project",
          "return_code": 2,
          "stdout": "",
          "stderr": "python: can't open file '/Users/hezenghui/PycharmProjects/subhuti-cli/.subhuti/skill/go-skill/go-project.py': [Errno 2] No such file or directory\n"
        },
        {
          "type": "observation",
          "summary": "执行 go-project 技能\n状态：失败\n原因：找不到技能执行文件"
        },
        {
          "type": "judge",
          "status": "failed",
          "next_action": "finish",
          "message": "找不到技能执行文件，请检查技能是否正确安装。"
        },
        {
          "type": "answer",
          "text": "创建失败，系统找不到对应的执行工具。请检查技能是否正确安装，或联系管理员确认配置。"
        }
      ],
      "create_time": "2026-04-03 20:31:37"
    }
  ]
}
```

查数据库条件
向量知识库（RAG）→ 只在 thinking 之前查
技能执行前 → 只查结构化记忆（项目 / 状态 / 历史结果）