pkg/
└── di/
    ├── builder/
    │   └── container_builder.go   # 责任链模式建造者（核心）
    ├── factory/
    │   ├── base_factory.go        # 基础组件工厂（DB/Redis/Validator/Logger）
    │   ├── common_factory.go      # 通用组件工厂（Auth/Cache/Retry/Tracker/Tx）
    │   ├── repo_factory.go        # 仓储工厂（动态注册+多数据库适配）
    │   ├── domain_factory.go      # 领域服务工厂（注册式扩展）
    │   ├── application_factory.go # 应用服务工厂（注册式扩展）
    │   └── interface_factory.go   # 接口层工厂（注册式扩展）
    ├── container.go               # 容器接口定义（分层解耦）
    ├── types.go                   # 通用类型+配置+注册函数
    └── options.go                 # 扩展选项（可选配置）
DDD 
Dependency Injection Container，依赖注入容器
Auth      鉴权
Cache     缓存
Retry     重试
Tracker   监控/日志/埋点
Tx        事务

基础组件（DB/Redis/Logger）
   ↓
通用组件（Auth/Cache/Retry/Tracker/Tx）
   ↓
所有业务模块（每条都是 Repo → Domain → App → Handler）