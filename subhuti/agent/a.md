节点 核心职责 优化点
Plan 需求拆解 + 改进规划 区分首次 / 重试场景，重试强制带改进点，支持换技能
Execute 安全执行 双前置校验（技能存在性 + 危险命令拦截），禁止无效执行
Observation AI 归因分析 结果校验 + 根因定位 + 修复建议，给重试提供依据
Judge 理智决策 精准判断「成功结束 / 重试改进 / 失败结束」，不硬莽不摆烂
Answer 最终回答 拿完整 5 轮历史，生成友好、有指导意义的回复，失败给解决步骤

Plan：用户要创建 Go 项目，规划调用 go-project 技能
Execute：发现技能文件不存在，返回错误
Observation：AI 分析根因是「技能未安装」，修复建议「检查技能是否安装，或使用 shell 技能手动创建 Go 项目结构」，标记可重试
Judge：未到重试上限，决策重新规划
Plan（重试）：带着错误信息，规划使用 shell 技能，执行go mod init demo等原生命令创建项目
Execute：执行原生 Go 命令，成功创建项目
Observation：校验目标达成
Judge：成功结束
Answer：告诉用户 Go 项目已创建完成，可直接使用

用户输入
↓
Pre-Retrieval（纯代码：SQLite+ChromaDB 检索）
↓
Plan（用 state.retrieval_context）
↓
Execute（只靠技能）
↓
Observation（只看执行结果）
↓
Judge（只做决策）
↓
Answer（用 5 轮历史）
↓
Memory-Save（纯代码：SQLite 保存）
↓
结束