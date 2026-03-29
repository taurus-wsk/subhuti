# Eckert App

2024-3-15：这个是项目是业余爱好，目前完成登录注册和 jwt 验证

# wire 将 gopat/bin/wire 复制到 /usr/local/bin 就可以使用

# dockekr

```
docker build -t eckert_server:1.4 .

docker run -d -p 8000:8000 -p 6379:6379 eckert_server:1.0
```

# 阿里云推送

```
docker images
```

```
docker tag  021565c70d1e registry.cn-hangzhou.aliyuncs.com/eckert_docker/golang:1.5
```

```
docker push registry.cn-hangzhou.aliyuncs.com/eckert_docker/golang:1.5
```

# 安装 mysql

终端命令：
vim ~/.bash_profile

配置环境的命令：
export PATH=$PATH:/usr/local/mysql/bin

source ~/.zshrc

mac 直接打开配置文件
open -e ~/.zshrc
配置环境的命令：

更新依赖两个一起用
go mod tidy
go mod vendor

查看日志
kubectl logs -f -l app=eckert

kubectl exec -it postgres-5cd5c698fc-k9nkp -- psql -U postgres -d postgres

-- 全局最大连接数（根据Pod资源调整，建议50-100）
ALTER SYSTEM SET max_connections = 50;
-- 限制postgres用户最大连接数（防单用户占满连接）
ALTER ROLE postgres CONNECTION LIMIT 10;

\password postgres

kubectl exec -it postgres-6bdcf5f5b5-xpdz6 -- psql -U postgres -d postgres -c "ALTER USER postgres WITH PASSWORD '123456';"

 proto文件生成
 protoc --go_out=. chat.proto

docker run -d --name pgvector-db-new --restart always   -p 5432:5432 -e POSTGRES_PASSWORD=123456 -e POSTGRES_USER=postgres -e POSTGRES_DB=pgvector_db pgvector/pgvector:pg16-trixie

docker run -d \
  --name pgvector-db \
  --restart always \
  --platform linux/arm64/v8 \
  -p 5432:5432 \
  -e POSTGRES_PASSWORD=123456 \
  -e POSTGRES_USER=postgres \
  -e POSTGRES_DB=pgvector_db \
  swr.cn-north-4.myhuaweicloud.com/ddn-k8s/docker.io/pgvector/pgvector:pg16

```
server
├── README.md               # 项目文档
├── application             # 业务调度层
│   ├── event               # 微服务事件推送或订阅
│   │   ├── publish         # 事件发布
│   │   └── subscribe       # 事件订阅
│   └── service             # 用于连接 Controller 和 Domain，进行三方接口调用等其他操作
├── domain                  # 领域服务层（领域逻辑和领域对象，主要的业务逻辑，采用充血模型）
│   ├── aggregate01         # Aggregate 聚合根目录
│   │   ├── entity          # entity 实体、VO 值对象以及工厂模式（Factory）相关
│   │   ├── event           # 事件实体以及与事件活动相关的业务逻辑代码
│   │   ├── repository      # 持久化领域对象，通常仅包括仓储接口，仓储实现应放到基础架构层实现
│   │   └── service         # 领域服务代码，一个领域服务是多个实体组合出来的一段业务逻辑
│   ├── aggregate02
│   └── ...
├── go.mod                  # 依赖文件
├── infrastructure          # 基础设施层
│   ├── api                 # 第三方 API/SDK
│   ├── configs             # 配置参数变量
│   ├── database            # 初始化数据库
│   ├── mq                  # 消息队列连接和配置
│   ├── dao                 # 数据持久化（Domain 层 repository 的具体实现，数据库 CRUD 操作）
│   └── pkg                 # 工具函数
│       ├── common          # 与业务相关包
│       └── utils           # 公共基础包
├── interfaces              # 接口层
│   ├── assembler           # 实现 DTO 数据传输对象与 Domain Entity 之间的相互转换和数据交换，从表示层（Presentation Layer）向领域层（Domain Layer）进行数据传递
│   ├── controller          # 控制器路由函数
│   └── dto/vo              # 可包含多个领域对象的属性：DTO（Data Transfer Object）主要关注数据的传输，通常用于面向服务或接口设计，用于在系统的不同部分之间传递数据。VO（View Object）则更常用于用户界面 UI 层，用于呈现数据给用户
└── main.go                 # 主入口
```

```

                ┌────────────────────────┐
                │     Infrastructure     │
              / └────────────────────────┘ \
             /               |           Repository 将仓储实现放到 Infra 目录内
            /                |               \
           ▼                 ▼                ▼
┌───────────────┐      ┌──────────────┐      ┌─────────────┐
│   handler  │ ────►│   Service    │ ────►│   Domain    │ 这里仅定义仓储接口
└───────────────┘      └──────────────┘      └─────────────┘
        ▲                     ▲
        │                     │
        ▼                     ▼
┌───────────────┐  ┌────────────────────────┐
│    前端页面    │  │   第三方 API 或其他微服务  │
└───────────────┘  └────────────────────────┘
```

Service 就是 app 下的 service ,service 是多领域（domain）调用的地方，但基本直接到领域也可以，其他内部服务调用的进入应该考虑在 handler 以后再管，控制层是可以直接到 domain 的
///////////
应用层
职责	具体说明	为什么不能丢（反例）
# 业务编排	组合多个领域服务 / 仓储的逻辑，处理 “流程性” 业务	Handler 直接调 Domain：如果后续要加 “统计后推送消息”，需改 Handler（污染接口层）
# DTO 转换	隔离领域层的聚合根和接口层的入参 / 出参（领域层不依赖外部格式）	Handler 直接用 Domain 的结构体：前端参数变化会直接修改领域层（耦合）
# 事务控制	管理跨领域操作的事务（如 “借阅图书 + 扣减库存” 需原子性）	Handler 调 Domain：事务逻辑散落在 Handler，难以维护
# 权限 / 日志 / 监控	统一处理非业务逻辑（横切关注点）	Handler 处理：每个接口都要写重复的日志 / 权限代码
# 结果封装	标准化返回格式（如统一的 code/message/data）	Domain 层返回原始数据：Handler 需重复封装，格式不统一

聚合根是 DDD 的核心，是模块的 “数据载体 + 业务规则容器”
作用	具体说明
数据封装	代表 “借阅记录” 这一业务实体，封装单表 / 多表的核心数据（聚合根可对应单表 / 多表）
业务规则	聚合根内部实现 “不变式”（如 “已归还的记录不能再次归还”）
唯一标识	每个聚合根有唯一 ID（BorrowRecordID），保证数据完整性
仓储操作的载体	仓储的 CRUD 都是围绕聚合根进行（而非零散的字段）

可以放pkg
加接口权限校验（仅管理员可查）；
加缓存（5 分钟过期）；
加埋点统计（上报到数据平台）；
加异常重试（失败后重试 2 次）；
加分布式事务（统计后同步更新用户积分）

核心解决方案：使用「依赖注入容器」+「分层初始化」
中大型 Go 项目的最佳实践是：
分层初始化：按「基础设施层 → 组件层 → 领域层 → 应用层 → 接口层」的顺序初始化（依赖倒置）；
依赖注入容器：用容器统一管理所有依赖的创建、注入和生命周期（无需第三方库，原生 Go 即可实现）。
