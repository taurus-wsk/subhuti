---
name: go-project
description: 初始化 Go 项目结构，自动创建目录、go.mod、依赖整理、vendor 目录
---

# go-project 技能

## 功能

创建标准 Go 项目结构，自动执行：

- 创建项目文件夹
- 初始化 Go module
- 生成 cmd / internal / pkg 标准目录
- 自动整理依赖 go mod tidy
- 自动生成 vendor 目录

## 使用方法

```bash
python go-project.py <项目名>