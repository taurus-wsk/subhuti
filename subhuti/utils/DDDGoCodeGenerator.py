import json
import os
import shutil
from typing import Dict


class DDDGoCodeGenerator:
    """DDD架构Go代码生成工具：文件级全量覆盖/新增/归档删除"""

    def __init__(self, arch_json_path: str, backup_dir: str = "./deleted_files"):
        """
        初始化生成器
        :param arch_json_path: 架构JSON文件路径
        :param backup_dir: 删除文件的归档目录
        """
        # 读取架构JSON
        with open(arch_json_path, "r", encoding="utf-8") as f:
            self.arch_data = json.load(f)
        # 初始化归档目录
        self.backup_dir = backup_dir
        if not os.path.exists(self.backup_dir):
            os.makedirs(self.backup_dir)

    def generate_all_files(self):
        """核心方法：生成/更新/归档所有文件"""
        # 遍历所有模块
        for module in self.arch_data.get("modules", []):
            module_id = module["module_id"]
            change_type = module["change_type"]
            layer = module["layer"]
            files = module["files"]

            print(f"\n=== 处理模块：{module_id}（{layer}层，{change_type}）===")

            # 处理模块下的所有文件
            for file in files:
                self._process_single_file(file)

    def _process_single_file(self, file_info: Dict):
        """处理单个文件：新增/修改→全量覆盖，删除→归档"""
        file_path = file_info["file_path"]
        change_type = file_info["change_type"]
        package = file_info["package"]
        code = file_info.get("code", "")

        # 1. 创建文件目录（如果不存在）
        dir_name = os.path.dirname(file_path)
        if not os.path.exists(dir_name):
            os.makedirs(dir_name)

        # 2. 按变更类型处理文件
        if change_type in ["new", "modified"]:
            # 新增/修改：全量覆盖写入
            self._write_file(file_path, code)
            print(f"✅ {change_type.upper()} 文件：{file_path}")

        elif change_type == "deleted":
            # 删除：归档文件到备份目录
            self._archive_deleted_file(file_path)
            print(f"🗑️ 归档删除文件：{file_path} → {self.backup_dir}")

    def _write_file(self, file_path: str, content: str):
        """全量覆盖写入文件"""
        with open(file_path, "w", encoding="utf-8") as f:
            # 确保代码结尾有换行
            if not content.endswith("\n"):
                content += "\n"
            f.write(content)

    def _archive_deleted_file(self, file_path: str):
        """归档删除的文件"""
        if os.path.exists(file_path):
            # 构建归档路径（保留原目录结构）
            rel_path = os.path.relpath(file_path, ".")
            backup_file_path = os.path.join(self.backup_dir, rel_path)
            # 创建归档目录
            backup_dir = os.path.dirname(backup_file_path)
            if not os.path.exists(backup_dir):
                os.makedirs(backup_dir)
            # 移动文件到归档目录
            shutil.move(file_path, backup_file_path)

    def validate_arch_data(self) -> bool:
        """校验架构JSON数据合法性"""
        required_fields = ["project", "modules", "change_summary"]
        for field in required_fields:
            if field not in self.arch_data:
                print(f"❌ 架构JSON缺少必填字段：{field}")
                return False

        # 校验文件代码非空（新增/修改）
        for module in self.arch_data["modules"]:
            for file in module["files"]:
                if file["change_type"] in ["new", "modified"] and not file.get("code"):
                    print(f"❌ 文件{file['file_path']}代码为空")
                    return False

        print("✅ 架构JSON数据校验通过")
        return True


# 工具使用示例
if __name__ == "__main__":
    # 配置参数
    ARCH_JSON_PATH = "ddd_arch_output.json"  # 架构JSON文件路径
    BACKUP_DIR = "./deleted_files"  # 删除文件归档目录

    # 初始化生成器
    generator = DDDGoCodeGenerator(ARCH_JSON_PATH, BACKUP_DIR)

    # 校验架构数据
    if not generator.validate_arch_data():
        exit(1)

    # 生成/更新/归档文件
    generator.generate_all_files()

    print("\n🎉 所有文件处理完成！")
