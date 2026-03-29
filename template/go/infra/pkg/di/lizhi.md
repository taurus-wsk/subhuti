package infrastructure

import (
	"your-project/di"
	"gorm.io/driver/mysql"
	"gorm.io/gorm"
)

// DB 业务组件
type DB struct{ *gorm.DB }

// DBNode 业务节点：嵌入基础节点，指定分层为基础设施层
type DBNode struct {
	// 直接嵌入分层标识（替代原来的NodeType()实现）
	*di.BaseComponentNode
}

// NewDBNode 创建DB节点（自动生成ID）
func NewDBNode() *DBNode {
	return &DBNode{
		// 传入分层，自动生成ID（infra_1、infra_2...）
		BaseComponentNode: di.NewBaseComponentNode(di.NodeInfrastructure),
	}
}

// 仅需实现Build方法，无需再写NodeType/ComponentID
func (n *DBNode) Build(c *di.Container) (interface{}, error) {
	dbDSN, err := di.GetConfig[string](c.config, "DB_DSN")
	if err != nil {
		return nil, err
	}
	db, err := gorm.Open(mysql.Open(dbDSN), &gorm.Config{})
	return &DB{db}, err
}

// ---------------- 依赖DB的UserRepoNode ----------------
type UserRepo struct{ DB *DB }

type UserRepoNode struct {
	*di.BaseComponentNode
}

func NewUserRepoNode() *UserRepoNode {
	return &UserRepoNode{
		BaseComponentNode: di.NewBaseComponentNode(di.NodeInfrastructure),
	}
}

func (n *UserRepoNode) Build(c *di.Container) (interface{}, error) {
	// 注意：自动生成的ID需要先获取（调试/测试时可打印）
	// 生产环境：依赖注入优先通过类型，而非ID（仅顶层需要ID）
	dbNode := NewDBNode()
	db, err := di.GetComponent[*DB](c, dbNode.ComponentID())
	if err != nil {
		return nil, err
	}
	return &UserRepo{DB: db}, nil
}

// ---------------- 顶层组件（手动指定ID） ----------------
package presentation

import (
	"your-project/application"
	"your-project/di"
)

type BasicHandler struct{ BasicApp *application.BasicApp }

type BasicHandlerNode struct {
	*di.BaseComponentNode
}

// NewBasicHandlerNode 创建顶层节点，手动指定ID（方便获取）
func NewBasicHandlerNode() *BasicHandlerNode {
	return &BasicHandlerNode{
		// 第二个参数传入手动ID（仅顶层需要）
		BaseComponentNode: di.NewBaseComponentNode(di.NodePresentation, "presentation.basicHandler"),
	}
}

func (n *BasicHandlerNode) Build(c *di.Container) (interface{}, error) {
	// 顶层组件通过手动ID获取依赖
	basicApp, err := di.GetComponent[*application.BasicApp](c, "application.basicApp")
	if err != nil {
		return nil, err
	}
	return &BasicHandler{BasicApp: basicApp}, nil
}

package main

import (
	"fmt"
	"your-project/di"
	"your-project/infrastructure"
	"your-project/domain"
	"your-project/application"
	"your-project/presentation"
)

func main() {
	// 1. 初始化配置
	cfg := di.Config{"DB_DSN": "root:123456@tcp(127.0.0.1:3306)/test"}

	// 2. 创建容器
	container := di.NewContainer(cfg)

	// 3. 注册节点：只需创建节点实例，无需关心分层/ID
	_ = container.AddNode(infrastructure.NewDBNode())
	_ = container.AddNode(infrastructure.NewUserRepoNode())
	_ = container.AddNode(domain.NewBasicSvcNode())
	_ = container.AddNode(application.NewBasicAppNode())
	_ = container.AddNode(presentation.NewBasicHandlerNode())

	// 4. 构建顶层组件（通过手动指定的ID）
	topHandler, err := di.BuildTop[*presentation.BasicHandler](container, "presentation.basicHandler")
	if err != nil {
		panic(err)
	}

	fmt.Println(topHandler.DoSomething())
}


package infrastructure

import (
	"your-project/di"
	"your-project/config" // 引用项目已有配置类
	"gorm.io/driver/mysql"
	"gorm.io/gorm"
)

type DB struct{ *gorm.DB }

type DBNode struct {
	*di.BaseComponentNode
}

func NewDBNode() *DBNode {
	return &DBNode{
		BaseComponentNode: di.NewBaseComponentNode(di.NodeInfrastructure),
	}
}

// Build方法：直接引用外部配置类（核心优化）
func (n *DBNode) Build(c *di.Container[any]) (interface{}, error) {
	// 方案A：直接获取整个配置实例（推荐，最简洁）
	appCfg := di.GetConfig[config.AppConfig](c)
	// 直接使用已有配置类的字段（无需map取值）
	dbDSN := appCfg.DB.DSN

	// 方案B：按需获取配置字段（可选，更灵活）
	// dbDSN := di.GetConfigField(c, func(cfg config.AppConfig) string {
	//     return cfg.DB.DSN
	// })

	// 原有逻辑不变，直接使用配置
	db, err := gorm.Open(mysql.Open(dbDSN), &gorm.Config{})
	return &DB{db}, err
}

package main

import (
	"fmt"
	"your-project/di"
	"your-project/config" // 项目已有配置包
	"your-project/infrastructure"
	"your-project/presentation"
)

func main() {
	// 1. 加载项目已有配置（原有逻辑，无需修改）
	appCfg := config.LoadConfig()

	// 2. 创建泛型容器：传入已有配置类实例
	container := di.NewContainer(appCfg)

	// 3. 注册节点（保留极简逻辑）
	_ = container.AddNode(infrastructure.NewDBNode())
	_ = container.AddNode(presentation.NewBasicHandlerNode())

	// 4. 构建顶层组件
	topHandler, err := di.BuildTop[config.AppConfig, *presentation.BasicHandler](container, "presentation.basicHandler")
	if err != nil {
		panic(err)
	}

	fmt.Println(topHandler.DoSomething())
}