```json
{
  "model": "doubao",
  "message": [
    {
      "role": "user",
      "content": [
        {
          "type": "text",
          "text": "skill列表"
        },
        {
          "type": "text",
          "text": "人物基本信息"
        },
        {
          "type": "text",
          "text": "实际发送消息",
          "cache_control": {
            "type": "ephemeral"
          }
        }
      ]
    },
    {
      "role": "ai",
      "content": [
        {
          "type": "thinking",
          "thinking": "nihao"
        },
        {
          "type": "text",
          "text": "我来检查"
        },
        {
          "type": "tool_use",
          "name": "bash",
          "input": {
            "comand": "ls -la",
            "description": "检查文件"
          }
        }
      ]
    }
  ],
  "system": [
    {
      "type": "text",
      "text": "系统基本信息"
    },
    {
      "type": "text",
      "text": "你设计系统角色",
      "cache_control": {
        "type": "ephemeral"
      }
    }
  ]
}

```

```json
{
  "role": "ai",
  "content": "我来用问候回应代理回复你",
  "thinking": "ai分析",
  "tool_calls": [
    {
      "id": "",
      "name": "",
      "input": {
        "description": "",
        "prompt": "",
        "subagent_type": ""
      }
    }
  ],
  "usage": {
    "output_tokens": 165
  }
}
```