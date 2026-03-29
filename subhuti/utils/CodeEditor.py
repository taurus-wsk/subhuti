import os
import re
from typing import Dict, Optional


class CodeEditor:
    """代码编辑工具类：支持自动添加函数ID注释"""

    def __init__(self, project_root: str = "./"):
        self.project_root = project_root
        self.func_pattern = re.compile(
            r"(func\s+\([^)]*\)\s*[\w_]+\s*\([^)]*\)\s*[^}]*\{[\s\S]*?\})", re.MULTILINE
        )

    def edit_function(self, file_edit: Dict) -> bool:
        """核心方法：编辑函数+自动添加ID注释"""
        # 1. 自动为新函数代码添加规范注释
        new_code = self._add_id_comments(file_edit)
        file_edit["new_func_code"] = new_code

        # 2. 原有编辑逻辑（略，保持不变）
        file_path = os.path.join(self.project_root, file_edit["file_path"])
        func_id = file_edit["func_id"]
        op_type = file_edit["op_type"]
        old_code = file_edit["old_func_code"]

        if not os.path.exists(file_path):
            print(f"❌ 文件不存在：{file_path}")
            return False

        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read()

        try:
            if op_type == "modify":
                if old_code in content:
                    content = content.replace(old_code, new_code)
                else:
                    func_name = self._extract_func_name(old_code)
                    content = self._replace_func_by_name(content, func_name, new_code)
            elif op_type == "add":
                interface_name = self._extract_interface_name(new_code)
                if interface_name:
                    content = self._insert_after_interface(
                        content, interface_name, new_code
                    )
                else:
                    content += "\n" + new_code
            else:
                print(f"❌ 不支持的操作类型：{op_type}")
                return False
        except Exception as e:
            print(f"❌ 编辑函数 {func_id} 失败：{str(e)}")
            return False

        with open(file_path, "w", encoding="utf-8") as f:
            f.write(content)

        lines = len(new_code.strip().split("\n"))
        if lines > file_edit["max_lines"]:
            print(f"⚠️ 函数 {func_id} 行数超标（{lines}/{file_edit['max_lines']}）")
            return False

        print(f"✅ 成功编辑文件 {file_path} 的函数 {func_id}（已添加ID注释）")
        return True

    def _add_id_comments(self, file_edit: Dict) -> str:
        """自动添加函数ID注释"""
        new_code = file_edit["new_func_code"]
        func_id = file_edit["func_id"]
        exec_id = file_edit.get("exec_id", "")

        # 跳过已添加注释的情况
        if "// FuncID:" in new_code or "// ExecID:" in new_code:
            return new_code

        # 1. 抽象函数（架构层）- 加FuncID注释
        if "type " in new_code and "interface" in new_code:
            comment = f"// FuncID: {func_id}\n"
            return comment + new_code
        # 2. 实现函数（开发层）- 加ExecID+关联FuncID注释
        elif "func " in new_code:
            comment = f"// ExecID: {exec_id}\n// 关联FuncID: {func_id}\n"
            return comment + new_code
        # 3. 其他情况直接返回
        else:
            return new_code

    # 以下方法保持不变（_extract_func_name/_extract_interface_name等）
    def _extract_func_name(self, func_code: str) -> Optional[str]:
        match = re.search(r"func\s+[^)]*\)\s*([\w_]+)\s*\(", func_code)
        return match.group(1) if match else None

    def _extract_interface_name(self, func_code: str) -> Optional[str]:
        match = re.search(r"type\s+([\w_]+)\s+interface", func_code)
        return match.group(1) if match else None

    def _replace_func_by_name(self, content: str, func_name: str, new_code: str) -> str:
        for match in self.func_pattern.finditer(content):
            if func_name in match.group(1):
                return content.replace(match.group(1), new_code)
        return content

    def _insert_after_interface(
        self, content: str, interface_name: str, new_code: str
    ) -> str:
        interface_pattern = re.compile(
            rf"(type\s+{interface_name}\s+interface\s*{{[\s\S]*?}})", re.MULTILINE
        )
        match = interface_pattern.search(content)
        if match:
            return content.replace(match.group(1), match.group(1) + "\n\n" + new_code)
        return content + "\n" + new_code
