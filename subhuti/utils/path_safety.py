import os

def validate_project_path(project_path: str) -> str:
    """校验并返回绝对路径（确保路径合法）"""
    abs_path = os.path.abspath(project_path)
    # 确保路径存在
    if not os.path.exists(abs_path):
        os.makedirs(abs_path, exist_ok=True)
    return abs_path