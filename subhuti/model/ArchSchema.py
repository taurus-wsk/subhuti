from typing import Dict, List, Optional

from pydantic import BaseModel, Field


class Project(BaseModel):
    """项目基础信息"""

    name: str = Field(
        description="项目名（英文小写连字符，如library-management-system）"
    )
    pkg: str = Field(
        description="项目包名（如github.com/xxx/library-management-system）"
    )
    go_version: str = Field(default="1.21+", description="Go版本，固定1.21+")
    deps: List[str] = Field(
        default=[], description="核心依赖，如['gin@v1.9.1', 'gorm@v1.25.4']"
    )


class FieldDef(BaseModel):
    """结构体字段定义"""

    name: str = Field(description="字段名（大驼峰，如BookID）")
    type: str = Field(description="Go类型，如string/int/time.Time")
    tag: str = Field(
        default="", description='数据库tag，如`gorm:"column:book_id;primaryKey"`'
    )


class HandlerDef(BaseModel):
    """HTTP处理器映射"""

    method: str = Field(description="HTTP方法，GET/POST/PUT/DELETE")
    path: str = Field(description="API路径，如/api/v1/books")
    func_id: str = Field(description="关联的需求func_id，如library_management_add_book")


class FunctionOp(BaseModel):
    """单个函数操作模型（适配架构的函数定义）"""

    name: str = Field(description="函数名（小驼峰，如addBook）")
    params: str = Field(description="函数参数，如ctx context.Context, book *Book")
    returns: str = Field(description="返回值，如error")
    handler: Optional[HandlerDef] = Field(
        default=None, description="HTTP处理器映射（非HTTP函数可空）"
    )
    # 兼容你之前的ID规范，补充架构外的扩展字段
    func_id: str = Field(description="抽象函数ID，格式：模块-阶段-序号（如book-1-002）")
    exec_id: str = Field(
        description="执行函数ID，格式：模块-阶段-序号-版本（如book-1-002-1）"
    )


class StructDef(BaseModel):
    """结构体定义"""

    name: str = Field(description="结构体名（大驼峰，如Book）")
    fields: List[FieldDef] = Field(default=[], description="结构体字段列表")


class Module(BaseModel):
    """业务模块定义"""

    id: str = Field(description="模块ID，如library_management")
    structs: List[StructDef] = Field(default=[], description="模块下的结构体列表")
    functions: List[FunctionOp] = Field(default=[], description="模块下的函数列表")


class TableDef(BaseModel):
    """数据表定义"""

    name: str = Field(description="表名（小写下划线，如books）")
    ddl: str = Field(description="创建表SQL，可直接执行")


class Database(BaseModel):
    """数据库定义"""

    tables: List[TableDef] = Field(default=[], description="表结构列表")
    indexes: List[str] = Field(default=[], description="索引SQL列表")


class Middleware(BaseModel):
    """中间件定义"""

    name: str = Field(description="中间件名，如auth")
    file: str = Field(description="文件名，如middleware/auth.go")
    code: str = Field(description="核心代码片段（极简）")


class ArchSchema(BaseModel):
    """完整架构方案（聚合所有结构）"""

    project: Project = Field(description="项目基础信息")
    layout: Dict[str, Dict[str, str]] = Field(
        default={},
        description="目录结构：键=目录路径，值=文件映射（键=文件名，值=占位符标识）",
    )
    modules: List[Module] = Field(default=[], description="业务模块列表")
    database: Database = Field(default=Database(), description="数据库定义")
    middlewares: List[Middleware] = Field(default=[], description="中间件列表")


# -------------------------- 使用示例 --------------------------
if __name__ == "__main__":
    # 1. 示例架构JSON数据（可替换为实际生成的架构JSON）
    arch_data = {
        "project": {
            "name": "library-management-system",
            "pkg": "github.com/dev/library-management-system",
            "go_version": "1.21+",
            "deps": ["gin@v1.9.1", "gorm@v1.25.4"],
        },
        "layout": {
            "cmd/server": {"main.go": "main", "wire.go": "wire"},
            "internal/entity": {"book.go": "struct"},
        },
        "modules": [
            {
                "id": "library_management",
                "structs": [
                    {
                        "name": "Book",
                        "fields": [
                            {
                                "name": "BookID",
                                "type": "string",
                                "tag": '`gorm:"column:book_id;primaryKey"`',
                            },
                            {
                                "name": "Title",
                                "type": "string",
                                "tag": '`gorm:"column:title;not null"`',
                            },
                        ],
                    }
                ],
                "functions": [
                    {
                        "name": "addBook",
                        "params": "ctx context.Context, book *Book",
                        "returns": "error",
                        "func_id": "book-1-002",
                        "exec_id": "book-1-002-1",
                        "handler": {
                            "method": "POST",
                            "path": "/api/v1/books",
                            "func_id": "library_management_add_book",
                        },
                    }
                ],
            }
        ],
        "database": {
            "tables": [
                {
                    "name": "books",
                    "ddl": "CREATE TABLE books (book_id VARCHAR(20) PRIMARY KEY, title VARCHAR(100) NOT NULL) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;",
                }
            ],
            "indexes": ["CREATE INDEX idx_book_title ON books(title);"],
        },
        "middlewares": [
            {
                "name": "auth",
                "file": "middleware/auth.go",
                "code": "func Auth() gin.HandlerFunc { return func(c *gin.Context) {} }",
            }
        ],
    }

    # 2. 解析并校验架构数据
    arch = ArchSchema(**arch_data)

    # 3. 遍历架构数据（示例：生成函数代码）
    for module in arch.modules:
        print(f"=== 模块：{module.id} ===")
        for func_op in module.functions:
            print(f"函数ID：{func_op.func_id}")
            print(f"执行ID：{func_op.exec_id}")
            print(f"函数名：{func_op.name}")
            print(f"HTTP接口：{func_op.handler.method} {func_op.handler.path}")
            print("-" * 50)
