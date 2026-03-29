package redis

import (
	"context"
	"fmt"
	"testing"

	"github.com/redis/go-redis/v9"
)

func TestAAb(t *testing.T) {
	// 创建 Redis 客户端配置
	rdb := redis.NewClient(&redis.Options{
		Addr:     "localhost:6379", // Redis 地址和端口（默认6379）
		Password: "",               // 密码（如果没有密码则为空）
		DB:       0,                // 使用默认数据库
	})

	// 创建上下文
	ctx := context.Background()

	// 测试连接（发送 PING 命令）
	pong, err := rdb.Ping(ctx).Result()
	if err != nil {
		fmt.Printf("连接 Redis 失败: %v\n", err)
		return
	}

	fmt.Printf("连接成功! 响应: %s\n", pong)

	// 测试数据操作（可选）
	err = rdb.Set(ctx, "test_key", "hello redis", 0).Err()
	if err != nil {
		fmt.Printf("设置键值失败: %v\n", err)
		return
	}

	val, err := rdb.Get(ctx, "test_key").Result()
	if err != nil {
		fmt.Printf("获取键值失败: %v\n", err)
		return
	}
	fmt.Printf("获取到的值: %s\n", val)
}
