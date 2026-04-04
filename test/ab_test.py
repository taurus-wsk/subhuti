import importlib.util


def load_tool_class(script_path):
    spec = importlib.util.spec_from_file_location("tools", script_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module  # 这就是你的“工具类”


if __name__ == "__main__":
    tools = load_tool_class("a.py")
    func_name = "create_project"
    func = getattr(tools, func_name)  # 🔥 这就是动态调用！
    func("eckert")  # 执行！
    print("hello world")
