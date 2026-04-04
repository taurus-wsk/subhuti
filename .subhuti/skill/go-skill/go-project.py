#!/usr/bin/env python3
import sys
import os
import subprocess

if len(sys.argv) != 2:
    print("Usage: python go-project.py <项目名>")
    sys.exit(1)

project_name = sys.argv[1]
os.makedirs(project_name, exist_ok=True)
os.chdir(project_name)

subprocess.run(["go", "mod", "init", project_name], check=True)

for dir_name in ["cmd", "internal", "pkg"]:
    os.makedirs(dir_name, exist_ok=True)

subprocess.run(["go", "mod", "tidy"], check=True)
subprocess.run(["go", "mod", "vendor"], check=True)

print(f"Go项目 {project_name} 初始化完成")
