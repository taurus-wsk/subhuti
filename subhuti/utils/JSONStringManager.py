import json
from pathlib import Path
from typing import TypeVar, Type

from pydantic import BaseModel

# 定义泛型类型，兼容任意Pydantic BaseModel子类
ModelType = TypeVar("ModelType", bound=BaseModel)


class JSONStringManager:
    """通用JSON字符串管理类
    功能：
    1. 将JSON字符串保存为指定路径的JSON文件（自动创建目录）
    2. 将JSON字符串绑定到任意Pydantic模型对象（数据校验+类型转换）
    """

    @staticmethod
    def save_json_str_to_file(
        json_str: str, save_path: str, encoding: str = "utf-8"
    ) -> bool:
        """
        将JSON字符串保存为JSON文件
        :param json_str: 合法的JSON字符串
        :param save_path: 保存路径（如：./output/parking_lot_v1.0.json）
        :param encoding: 文件编码，默认utf-8
        :return: 保存成功返回True，失败返回False
        """

        try:
            json_str = json_str.strip()
            if json_str.startswith("```json"):
                json_str = json_str.split("```json")[1].split("```")[0].strip()
            # json_str = json.loads(ai_msg)
            # 1. 校验JSON字符串合法性
            json.loads(json_str)

            # 2. 自动创建目录（如果不存在）
            save_path_obj = Path(save_path)
            save_path_obj.parent.mkdir(parents=True, exist_ok=True)

            # 3. 写入文件（格式化输出，便于阅读）
            with open(save_path_obj, "w", encoding=encoding) as f:
                json.dump(json.loads(json_str), f, ensure_ascii=False, indent=2)

            print(f"JSON文件保存成功：{save_path}")
            return True

        except json.JSONDecodeError as e:
            print(f"错误：JSON字符串格式非法 - {str(e)}")
            return False
        except PermissionError as e:
            print(f"错误：无文件写入权限 - {str(e)}")
            return False
        except Exception as e:
            print(f"错误：保存JSON文件失败 - {str(e)}")
            return False

    @staticmethod
    def bind_json_str_to_model(
        json_str: str, model_class: Type[ModelType]
    ) -> ModelType | None:
        """
        将JSON字符串绑定到指定的Pydantic模型对象（数据校验+类型转换）
        :param json_str: 合法的JSON字符串
        :param model_class: Pydantic模型类（如ParkingLotRequirementV2）
        :return: 绑定成功返回模型对象，失败返回None
        """
        try:
            # 1. 解析JSON字符串为字典
            json_data = json.loads(json_str)

            # 2. 绑定到Pydantic模型（自动校验字段类型/约束）
            model_obj = model_class(**json_data)

            print(f"JSON字符串成功绑定到{model_class.__name__}对象")
            return model_obj

        except json.JSONDecodeError as e:
            print(f"错误：JSON字符串格式非法 - {str(e)}")
            return None
        except ValueError as e:
            print(f"错误：JSON数据与模型字段不匹配 - {str(e)}")
            return None
        except Exception as e:
            print(f"错误：绑定JSON到模型失败 - {str(e)}")
            return None
