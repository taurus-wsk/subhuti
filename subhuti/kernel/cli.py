import argparse
import os
import shutil


def replace_content(file_path, project_name):
    """替换文件里的 {{ProjectName}} 标记"""
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read()

        # 替换标记
        content = content.replace("{{ProjectName}}", project_name)

        with open(file_path, "w", encoding="utf-8") as f:
            f.write(content)
    except:
        # 图片/二进制文件跳过
        pass


def init_project(project_name):
    template_dir = os.path.join(os.path.dirname(__file__), "template")
    target_dir = project_name

    if os.path.exists(target_dir):
        print(f"❌ 项目 {project_name} 已存在！")
        return

    print(f"🚀 初始化项目: {project_name}")

    # 1. 复制整个模板
    shutil.copytree(template_dir, target_dir)

    # 2. 遍历所有文件，替换 {{ProjectName}}
    for root, dirs, files in os.walk(target_dir):
        for file in files:
            file_path = os.path.join(root, file)
            replace_content(file_path, project_name)

    print(f"\n✅ 项目创建完成: ./{project_name}")


def main():
    parser = argparse.ArgumentParser(description="subhuti-cli DDD 项目脚手架")
    subparsers = parser.add_subparsers(dest="command")

    # init 命令
    parser_init = subparsers.add_parser("init", help="初始化 DDD 项目")
    parser_init.add_argument("project", help="项目名")

    args = parser.parse_args()

    if args.command == "init":
        init_project(args.project)


if __name__ == "__main__":
    main()
