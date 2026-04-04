import argparse
import os
import shutil
import sys


def resource_path(relative_path):
    """获取内部资源路径（打包后可用）"""
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)


def replace_content(file_path, project_name):
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read()
        content = content.replace("{{ProjectName}}", project_name)
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(content)
    except:
        pass


def init_project(project_name):
    # 🔥 读取打包内部模板！
    template_dir = resource_path("template/go")
    target_dir = project_name

    if os.path.exists(target_dir):
        print(f"❌ 项目 {target_dir} 已存在！")
        return

    print(f"🚀 初始化项目: {target_dir}")

    shutil.copytree(template_dir, target_dir)

    for root, dirs, files in os.walk(target_dir):
        for file in files:
            file_path = os.path.join(root, file)
            replace_content(file_path, project_name)

    print(f"\n✅ 项目创建完成: ./{target_dir}")


def main():
    parser = argparse.ArgumentParser(description="subhuti-cli DDD 项目脚手架")
    subparsers = parser.add_subparsers(dest="command")

    parser_init = subparsers.add_parser("init", help="初始化 DDD 项目")
    parser_init.add_argument("project", help="要创建的项目名称，例如：subhuti init eckert")

    args = parser.parse_args()
    if args.command is None:
        # 🔥 这里是调试默认值！直接运行就会自动走 init + 默认项目名
        args.command = "init"
        args.project = "demo"  # 你想默认生成的项目名
    if args.command == "init":
        init_project(args.project)


if __name__ == "__main__":
    main()
