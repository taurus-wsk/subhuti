from rich.console import Console
from rich.markdown import Markdown
from rich.table import Table
from rich.prompt import Prompt

class TerminalOutput:
    """终端输出美化工具（适配编辑器终端）"""
    def __init__(self):
        self.console = Console(
            color_system="auto",  # 自动适配终端配色
            highlight=True,       # 语法高亮
            emoji=True            # 支持emoji
        )

    def print_welcome(self, project_path: str):
        """打印欢迎信息"""
        self.console.print("\n[bold magenta]✨ 须菩提（Subhuti）- 本地CLI代码助手[/bold magenta]")
        self.console.print(f"[blue]📂 当前项目：{project_path}[/blue]")
        self.console.print("[gray]💡 输入 'help' 查看指令，'exit' 退出，'clear' 清空历史[/gray]\n")

    def print_help(self):
        """打印帮助菜单"""
        table = Table(title="🎯 指令菜单")
        table.add_column("指令", style="cyan", justify="center")
        table.add_column("功能", style="green")
        table.add_row("help", "显示本菜单")
        table.add_row("clear", "清空对话历史")
        table.add_row("exit", "退出助手")
        table.add_row("任意文本", "输入代码需求（如：生成C# KCP客户端）")
        self.console.print(table)

    def print_user_input(self, content: str):
        """打印用户输入"""
        self.console.print(f"\n[bold green]👤 你：[/bold green] {content}")

    def print_ai_response(self, content: str):
        """打印AI回复（支持Markdown/代码高亮）"""
        self.console.print("[bold blue]🤖 须菩提：[/bold blue]")
        self.console.print(Markdown(content))
        self.console.print("-" * 80 + "\n")

    def print_error(self, message: str):
        """打印错误信息"""
        self.console.print(f"[bold red]❌ 错误：{message}[/bold red]")

    def print_success(self, message: str):
        """打印成功信息"""
        self.console.print(f"[bold green]✅ 成功：{message}[/bold green]")

    def prompt_input(self) -> str:
        """获取用户输入（带提示符）"""
        return Prompt.ask("[bold purple]💻 subhuti >[/bold purple]").strip()