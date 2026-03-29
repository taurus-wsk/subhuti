from typing import Tuple


def parse_cli_command(input_str: str) -> Tuple[str, str]:
    """解析CLI指令：返回（指令名，参数）"""
    if not input_str:
        return ("empty", "")

    # 拆分指令和参数（支持空格分隔）
    parts = input_str.split(" ", 1)
    cmd = parts[0].lower()
    args = parts[1] if len(parts) > 1 else ""

    # 指令映射（简化指令）
    cmd_mapping = {
        "h": "help",
        "c": "clear",
        "e": "exit",
        "cls": "clear"
    }
    return (cmd_mapping.get(cmd, cmd), args)