subhuti-cli/
├── subhuti/
│ ├── __init__.py
│ │
│ ├── pipeline/ # 【核心】流水线引擎
│ │ ├── __init__.py
│ │ ├── pipeline.py # Pipeline 定义与执行
│ │ ├── stage.py # Stage 抽象
│ │ ├── step.py # Step 抽象
│ │ └── context.py # Pipeline Context
│ │
│ ├── skills/ # 【阶段4】增强技能系统
│ │ ├── __init__.py
│ │ ├── registry.py # Skill Registry (技能注册中心)
│ │ ├── loader.py # Skill Loader (技能加载器)
│ │ ├── executor.py # Skill Executor (技能执行器)
│ │ ├── validator.py # Skill Validator (技能验证器)
│ │ ├── dependency.py # 【新增】Skill Dependency Manager (依赖管理)
│ │ ├── version.py # 【新增】Skill Version Manager (版本控制)
│ │ └── precheck.py # 【新增】Skill PreCheck Manager (预检查)
│ │
│ ├── task/ # 【阶段5】任务分解系统
│ │ ├── __init__.py
│ │ ├── decomposer.py # Task Decomposer (任务分解器)
│ │ ├── task.py # Task / SubTask 数据模型
│ │ ├── tracker.py # Progress Tracker (进度跟踪器)
│ │ └── executor.py # Task Executor (任务执行器)
│ │
│ ├── diagnosis/ # 错误诊断与修复引擎
│ │ ├── __init__.py
│ │ ├── classifier.py
│ │ ├── analyzer.py
│ │ ├── generator.py
│ │ ├── executor.py
│ │ ├── validator.py
│ │ └── rollback.py
│ │
│ ├── context/ # 项目上下文与智能管理
│ │ ├── __init__.py
│ │ ├── project.py
│ │ ├── scanner.py
│ │ ├── orchestrator.py
│ │ └── budget.py
│ │
│ ├── memory/ # 记忆与历史
│ │ ├── __init__.py
│ │ ├── store.py
│ │ ├── models.py
│ │ └── migrator.py
│ │
│ ├── agent/ # AI 代理层
│ │ ├── __init__.py
│ │ ├── state.py
│ │ ├── graph.py
│ │ ├── nodes/
│ │ └── llm/
│ │
│ ├── tool/ # 工具层
│ │ ├── __init__.py
│ │ ├── cmd_exec.py
│ │ └── fs.py
│ │
│ └── cli/ # 命令行入口
│ ├── __init__.py
│ └── main.py
│
├── skills/ # 技能目录
│ ├── go-skill/
│ │ ├── skill.yaml # 技能定义（含依赖、版本、预检查）
│ │ └── go-project.py
│ └── python-skill/
│ ├── skill.yaml
│ └── init-project.py
│
├── .subhuti/
│ ├── memory/
│ ├── snapshots/
│ ├── cache/
│ └── skill_versions/ # 【新增】技能版本存储
│
├── tests/
│ ├── test_skills.py # 【新增】技能系统测试
│ ├── test_task.py # 【新增】任务分解测试
│ ├── test_diagnosis.py
│ └── test_context.py
│
├── pyproject.toml
├── requirements.txt
└── README.md

然后具体的东西插件化

subhuti-cli/
├── plugins/
│ └── blender/ # 【新增】Blender 插件
│ ├── __init__.py
│ ├── plugin.yaml
│ ├── skills/
│ │ ├── __init__.py
│ │ ├── create_cube.py # 创建立方体
│ │ ├── create_sphere.py # 创建球体
│ │ ├── add_material.py # 添加材质
│ │ ├── set_light.py # 设置灯光
│ │ ├── render.py # 渲染
│ │ └── export.py # 导出模型
│ ├── context/
│ │ ├── __init__.py
│ │ └── scene.py # 3D场景上下文
│ ├── operators/
│ │ ├── __init__.py
│ │ ├── mesh.py # 网格操作
│ │ ├── material.py # 材质操作
│ │ ├── light.py # 灯光操作
│ │ └── camera.py # 相机操作
│ └── utils/
│ ├── __init__.py
│ └── bpy_wrapper.py # Blender API 封装

```md
Pipeline (流水线)
└── Stage (阶段)
└── Step (步骤)
└── Action (动作：执行脚本/命令)
```

```md
Automation Pipeline (自动化流水线)
└── Stage (阶段：Plan / Execute / Verify / Repair)
└── Step (步骤：具体的脚本/命令)
└── Skill (技能：Python脚本 / Bash命令)
```

┌─────────────────────────────────────────────────────────────────┐
│ Subhuti 自动化流水线 │
├─────────────────────────────────────────────────────────────────┤
│ │
│ ┌───────────────────────────────────────────────────────────┐ │
│ │ 【上层】原生 Pipeline 引擎（你自己写） │ │
│ │ ┌─────────────────────────────────────────────────────┐ │ │
│ │ │ Pipeline (流水线)                                    │ │ │
│ │ │ └── Stage 1: Init │ │ │
│ │ │ └── Step 1.1: Check Environment │ │ │
│ │ │ └── Step 1.2: Load Skills │ │ │
│ │ │ └── Stage 2: AI Planning (调用 LangGraph)          │ │ │
│ │ │ └── Stage 3: Execute │ │ │
│ │ │ └── Step 3.1: Task 1 │ │ │
│ │ │ └── Step 3.2: Task 2 │ │ │
│ │ │ └── Stage 4: Verify │ │ │
│ │ └─────────────────────────────────────────────────────┘ │ │
│ └───────────────────────────────────────────────────────────┘ │
│ ↓ (调用)                                │
│ ┌───────────────────────────────────────────────────────────┐ │
│ │ 【下层】LangGraph AI 层（AI 决策） │ │
│ │ ┌─────────────────────────────────────────────────────┐ │ │
│ │ │ Plan → Execute → Observation → Judge → Answer │ │ │
│ │ │ ↓ (retry) ↑ │ │ │
│ │ └─────────────────────────────────────────────────────┘ │ │
│ └───────────────────────────────────────────────────────────┘ │
│ │
│ ┌───────────────────────────────────────────────────────────┐ │
│ │ 【底层】技能系统 + 项目上下文 + 错误诊断 │ │
│ └───────────────────────────────────────────────────────────┘ │
│ │
└─────────────────────────────────────────────────────────────────┘