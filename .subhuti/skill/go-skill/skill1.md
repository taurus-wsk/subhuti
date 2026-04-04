# skills/go-skill/skill.yaml

name: go-project
version: 1.0.0
description: "初始化 Go 项目结构，自动创建目录、go.mod、依赖整理、vendor 目录"
author: "Your Name"

# 技能类型

type: "python_script"  # python_script / bash_script / composite

# 执行脚本

script: "go-project.py"

# 输入参数定义

inputs:

- name: "project_name"
  type: "string"
  required: true
  description: "项目名称"

# 前置检查

pre_checks:

- type: "command_exists"
  command: "go"
- type: "directory_writable"
  path: "."

# 错误处理规则

error_handling:

- pattern: "go: command not found"
  classification: "DEPENDENCY_MISSING"
  repair: "install_go"

# 修复策略

repair_strategies:

- name: "install_go"
  steps:
    - "brew install go"  # macOS
    - "apt install golang"  # Linux