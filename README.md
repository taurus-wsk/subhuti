uv init name
uv add xx
#删除后执行
uv sync
ollama serve
ollama ls
ollama run

protoc --python_out=. chat.proto
自然语言编程 md文档
我要一个web网站，图书管理系统
18万字描述

我们1万
c++ 绝顶高手
网络语言 golang
图像 ai py
app fluter
应用开发 java (离他远点)

提示词工程 ai听的官话

(1. 产品经理 需要和计划 工作周期 写md文档)

(2. 架构师 项目结构 写文档)

(3. 写代码的 生成文件)

(4. 测试 验收 )

# 须菩提工具自身结构

subhuti/ # 工具源码根目录
├── bin/ # 可执行文件目录（打包后生成subhuti可执行文件）
│ └── subhuti # 编译后的CLI可执行文件（Mac/Linux）
├── subhuti/ # 核心源码包（Python包结构）
│ ├── __init__.py # 包初始化，暴露核心CLI入口
│ ├── kernel/ # 微内核模块（核心调度）
│ │ ├── __init__.py
│ │ ├── cli_parser.py # 指令解析（gen/mod/ref等）
│ │ ├── plugin_manager.py # 插件加载/调度
│ │ └── state_manager.py # 项目状态管理（当前路径/扫描状态）
│ ├── plugins/ # 功能插件层（对标Cursor核心能力）
│ │ ├── __init__.py
│ │ ├── base_plugin.py # 插件基类（统一接口）
│ │ ├── generate.py # 项目生成插件
│ │ ├── modify.py # 文件修改插件
│ │ ├── refactor.py # 代码重构插件
│ │ ├── explain.py # 代码解释插件
│ │ ├── fix.py # 错误修复插件
│ │ └── query.py # 项目查询插件
│ ├── project/ # 项目索引层
│ │ ├── __init__.py
│ │ ├── scanner.py # 项目文件扫描（增量/全量）
│ │ ├── indexer.py # 轻量索引生成（文件结构/函数）
│ │ └── context_builder.py # 上下文拼接（注入Prompt）
│ ├── model/ # 模型引擎层
│ │ ├── __init__.py
│ │ ├── ollama_client.py # Ollama调用（Qwen2.5-Coder）
│ │ ├── prompt_engine.py # Prompt模板/上下文注入
│ │ └── code_parser.py # 代码语法校验/格式化
│ ├── storage/ # 存储层（LiteSQL核心）
│ │ ├── __init__.py
│ │ ├── litesql_client.py # SQLite单文件数据库客户端
│ │ ├── schema.sql # 数据库表结构（对话/会话/索引）
│ │ └── config_manager.py # 极简配置管理
│ └── utils/ # 工具类（通用能力）
│ ├── __init__.py
│ ├── path_safety.py # 路径校验/目录锁定
│ ├── memory_monitor.py # Mac内存监控/优化
│ ├── terminal_output.py # 终端流式输出/语法高亮
│ └── file_operation.py # 项目文件读写（生成/修改）
├── pyproject.toml # 项目依赖（Poetry/Pipenv）
├── requirements.txt # 极简依赖列表（便于用户安装）
└── README.md # 使用文档（指令示例/配置说明）

# 用户视角

your-project/ # 用户的项目根目录（如ai-agent-test）
├── .subhuti/ # 须菩提专属目录（隐藏，不污染项目）
│ ├── subhuti.db # LiteSQL单文件数据库（存储对话/会话/索引）
│ ├── config.json # 极简配置（仅3项：模型/上下文/忽略规则）
│ └── .gitignore # 忽略该目录（避免提交到代码仓库）
├── src/ # 用户项目源码（须菩提直接操作这里）
│ ├── KcpServer.cs
│ ├── KcpClient.cs
│ └── Utils.cs
├── tests/ # 用户测试文件（须菩提可生成/修改测试）
└── README.md # 用户项目文档

Prompt模块 作用
角色定义 明确 AI 的身份和专业背景，提升输出专业性（如「5 年 ToB 产品经验」）
任务指令 清晰说明 AI 需要完成的核心任务，避免歧义
格式约束 严格定义输出结构，包含字段说明、长度限制，强制 AI 遵守
质量要求 明确内容标准（如「可量化、可验证」），避免空泛表述
示例参考 提供正确输出示例，降低 AI 理解成本
禁止项 明确禁止行为（如「禁止修改已执行阶段」），规避常见错误
用户需求 单独模块放置用户需求，保证上下文清晰

命令模式
1.生成、修改需求计划
2.根据需求计划全执行，可以暂停重启
3.使用固定模版，自定义需求全局扫描后修改局部代码
4.单文件编辑


