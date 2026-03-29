package di

import (
	"fmt"
	"sync"
	"sync/atomic"
	"time"
)

// ==============================================
// 1. 配置接口 & 配置结构
// ==============================================
type IConfig interface {
	DIConfig()
	GetDBConfig() DBConfig
	GetCacheConfig() CacheConfig
}

type DBConfig struct {
	DSN string
}

type CacheConfig struct {
	Addr     string
	Password string
	DB       int
}

// ==============================================
// 2. 生命周期接口
// ==============================================
// 生命周期接口 → Start 传入 IConfig
type ILifecycle interface {
	Start(cfg IConfig) error // 👈 改成这样！
	Stop() error
}

// ==============================================
// 3. DB 接口
// ==============================================
type IDB interface {
	ILifecycle
	GetDB() interface{} // 返回 *gorm.DB / *sql.DB
}

// ==============================================
// 4. Cache 接口
// ==============================================
type ICache interface {
	ILifecycle
	Set(key string, value interface{}, exp time.Duration) error
	Get(key string) string
	Del(key string) error
}

// ==============================================
// 5. 分层
// ==============================================
type LayerNodeType struct {
	value int
}

var (
	NodeInfrastructure = LayerNodeType{value: 0}
	NodeDomain         = LayerNodeType{value: 1}
	NodeApplication    = LayerNodeType{value: 2}
	NodePresentation   = LayerNodeType{value: 3}
)

func (l LayerNodeType) Value() int { return l.value }

// ==============================================
// 6. 组件接口
// ==============================================
type IComponentNode interface {
	Build(container *Container) any
	NodeType() LayerNodeType
	ComponentID() string
}

// ==============================================
// 7. ID生成
// ==============================================
var (
	idCounter   atomic.Uint64
	layerPrefix = map[LayerNodeType]string{
		NodeInfrastructure: "infra_",
		NodeDomain:         "domain_",
		NodeApplication:    "app_",
		NodePresentation:   "pres_",
	}
)

func GenerateComponentID(layer LayerNodeType, manualID ...string) string {
	if len(manualID) > 0 && manualID[0] != "" {
		return manualID[0]
	}
	prefix := layerPrefix[layer]
	if prefix == "" {
		prefix = "comp_"
	}
	return fmt.Sprintf("%s%d", prefix, idCounter.Add(1))
}

// ==============================================
// 8. 基础组件
// ==============================================
type BaseComponentNode struct {
	layer  LayerNodeType
	compID string
}

func NewBaseComponentNode(layer LayerNodeType, manualID ...string) *BaseComponentNode {
	return &BaseComponentNode{
		layer:  layer,
		compID: GenerateComponentID(layer, manualID...),
	}
}

func (b *BaseComponentNode) NodeType() LayerNodeType                { return b.layer }
func (b *BaseComponentNode) ComponentID() string                    { return b.compID }
func (b *BaseComponentNode) Build(container *Container) interface{} { return nil }

// ==============================================
// 9. 最终容器
// ==============================================
type Container struct {
	config     IConfig
	nodeMap    map[string]IComponentNode
	resultMap  map[string]interface{}
	layerNodes map[LayerNodeType][]IComponentNode
	mu         sync.RWMutex

	db    IDB
	cache ICache
}


func NewContainer(cfg IConfig) *Container {
	return &Container{
		config:     cfg,
		nodeMap:    make(map[string]IComponentNode),
		resultMap:  make(map[string]interface{}),
		layerNodes: map[LayerNodeType][]IComponentNode{},
	}
}

// ==============================================
// 10. DB / Cache 存取
// ==============================================
func (c *Container) SetDB(db IDB) {
	c.mu.Lock()
	defer c.mu.Unlock()
	c.db = db
}

func (c *Container) DB() IDB {
	c.mu.RLock()
	defer c.mu.RUnlock()
	return c.db
}

func (c *Container) SetCache(cache ICache) {
	c.mu.Lock()
	defer c.mu.Unlock()
	c.cache = cache
}

func (c *Container) Cache() ICache {
	c.mu.RLock()
	defer c.mu.RUnlock()
	return c.cache
}

// ==============================================
// 11. 通用方法
// ==============================================
func GetConfig[T IConfig](c *Container) T {
	return c.config.(T)
}

func (c *Container) AddNode(node IComponentNode) error {
	c.mu.Lock()
	defer c.mu.Unlock()
	id := node.ComponentID()
	if _, ok := c.nodeMap[id]; ok {
		return fmt.Errorf("component %s exists", id)
	}
	c.layerNodes[node.NodeType()] = append(c.layerNodes[node.NodeType()], node)
	c.nodeMap[id] = node
	return nil
}

func GetComponent[T any](c *Container, id string) (T, error) {
	c.mu.RLock()
	inst, ok := c.resultMap[id]
	c.mu.RUnlock()

	if !ok {
		if err := c.buildNode(c, id); err != nil {
			var zero T
			return zero, err
		}
		c.mu.RLock()
		inst = c.resultMap[id]
		c.mu.RUnlock()
	}

	v, ok := inst.(T)
	if !ok {
		var zero T
		return zero, fmt.Errorf("type err")
	}
	return v, nil
}

func (c *Container) buildNode(container *Container, id string) error {
	c.mu.RLock()
	node, ok := c.nodeMap[id]
	c.mu.RUnlock()
	if !ok {
		return fmt.Errorf("not found")
	}

	inst := node.Build(container)

	c.mu.Lock()
	c.resultMap[id] = inst
	c.mu.Unlock()
	return nil
}

// 范型要转带星号的
func BuildAll[T any](c *Container, id string) T {
	layers := []LayerNodeType{
		NodeInfrastructure, NodeDomain, NodeApplication, NodePresentation,
	}
	for _, lay := range layers {
		for _, n := range c.layerNodes[lay] {
			_ = c.buildNode(c, n.ComponentID())
		}
	}
	res, err := GetComponent[T](c, id)
	if err != nil {
		panic("build component failed: " + err.Error())
	}
	return res
}

// ==============================================
// 12. 生命周期启动关闭
// ==============================================
func (c *Container) Start() error {
	fmt.Println("[DI] 启动基础设施...")

	// 🔥 把自己的 config 传进去！
	if c.db != nil {
		if err := c.db.Start(c.config); err != nil { // 👈 传 config
			return err
		}
		fmt.Println("[DI] DB 启动成功")
	}

	if c.cache != nil {
		if err := c.cache.Start(c.config); err != nil { // 👈 传 config
			return err
		}
		fmt.Println("[DI] Cache 启动成功")
	}

	return nil
}

func (c *Container) Stop() error {
	fmt.Println("[DI] 优雅关闭服务")
	if c.db != nil {
		_ = c.db.Stop()
	}
	if c.cache != nil {
		_ = c.cache.Stop()
	}
	fmt.Println("[DI] 已安全关闭")
	return nil
}

// ==============================================
// 🔥 13. 核心！从配置自动创建 DB + Cache
// ==============================================
func (c *Container) SetupDB(db IDB) {
	c.db = db
}

func (c *Container) SetupCache(cache ICache) {

	c.cache = cache
}
