import subprocess
import sys

from pathlib import Path


def execute_shell_command(cmd_list: list[str]):
    """
    执行技能命令（打包后也能用）
    :param cmd_list: ["python go-project.py demo"]
    :param skill_dir: 技能所在目录 .subhuti/skill/go-skill
    """
    try:
        # 必须切换到技能脚本所在目录！
        # cwd = ".subhuti/skill/go-skill"
        # 2. 🔥 固定正确路径（永远不会找不到）
        if getattr(sys, 'frozen', False):
            root = Path(sys.executable).parent
        else:
            root = Path(__file__).parent.parent.parent

        skill_dir = root / ".subhuti" / "skill" / "go-skill"
        # 执行命令（最安全的方式）
        result = subprocess.run(
            cmd_list,
            cwd=skill_dir,  # 关键：切换到技能目录
            shell=True,  # 关键：允许命令行模式
            capture_output=True,
            text=True,
            encoding="utf-8"
        )

        # 返回输出
        return result

    except Exception as e:
        return {"success": False, "error": str(e)}
