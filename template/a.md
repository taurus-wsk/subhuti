```
library-template/
├── domain/
│   └── {{module_id}}/
│       └── {{module_name}}_aggregate.go.tpl  # 聚合根模板
├── application/
│   └── {{module_id}}/
│       └── {{module_name}}_app_service.go.tpl  # 应用服务模板
├── infrastructure/
│   └── {{module_id}}/
│       └── {{module_name}}_repository_impl.go.tpl  # 仓储实现模板
├── interface/
│   └── {{module_id}}/
│       └── {{module_name}}_handler.go.tpl  # 处理器模板
├── cmd/
│   └── server/
│       └── main.go.tpl  # 入口文件模板
└── template_config.json  # 模板配置（标记占位符和AI填充位置）
```