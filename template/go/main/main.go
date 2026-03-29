package main

import (
	"flag"
	"fmt"
	"os"
	"os/signal"
	"syscall"
	"time"

	"{{ProjectName}}/app/base_service"
	"{{ProjectName}}/handler/api"
	"{{ProjectName}}/handler/mid"
	"{{ProjectName}}/infra/com/postgresql"
	"{{ProjectName}}/infra/com/redis"
	"{{ProjectName}}/infra/common"
	"{{ProjectName}}/infra/pkg/di"
	"{{ProjectName}}/infra/pkg/euuid"
	"{{ProjectName}}/infra/repo"

	"github.com/gin-contrib/cors"
	"github.com/gin-gonic/gin"
)

func main() {
	defer func() {
		if r := recover(); r != nil {
			fmt.Println("Recovered from panic:", r)
		}
	}()
	// dir, _ := os.Getwd()

	// 1. 加载全局配置（包含所有Repo配置）

	// 2. 建造者模式构建容器（Repo统一管理，无需手动传参）

	// rootDir := filepath.Dir(dir)
	// data.RootDir = rootDir
	// println(rootDir)
	env := flag.String("name", "local", "环境变量")
	flag.Parse()

	// elog.InitLogger(nil) // 使用默认配置
	cfg := common.NewInitData(env)
	dic := di.NewContainer(cfg)
	dic.SetDB(postgresql.NewPostgres())
	dic.SetCache(redis.NewRedisCache())
	// 一配置数据库就得启动
	_ = dic.Start()
	dic.AddNode(repo.NewBaseRepo())
	dic.AddNode(base_service.NewBaseApp())
	dic.AddNode(api.NewApiHandler())

	apiH := di.BuildAll[*api.ApiHandler](dic, api.HandlerName)

	euuid.InitUUID()

	// 3. Gin 初始化
	r := gin.New() // 不使用默认，用自定义中间件
	// 🔥 核心：把 DI 容器绑定到 Gin Engine 上
	r.Use(func(c *gin.Context) {
		c.Set("dic", dic) // 👈 全局都能拿到
		c.Next()
	})
	r.Use(
		mid.RecoveryMiddleware(),
		mid.NewCors(&cors.Config{}),
		mid.Logger(),
	)
	apiH.Register0(r)
	r.Use(mid.JWTAuth())
	// 注册路由
	apiH.RegisterUser(r)
	// 5. 启动游戏服务
	r.Run(":8001")
	exit := make(chan os.Signal, 1)
	signal.Notify(exit, syscall.SIGINT, syscall.SIGTERM)
	<-exit
	dic.Stop()
	time.Sleep(1000)
}
