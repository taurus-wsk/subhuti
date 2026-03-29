package redis

import (
	"context"
	"{{ProjectName}}/infra/pkg/di"

	"time"

	"github.com/redis/go-redis/v9"
)

type RedisCache struct {
	cli *redis.Client
}

// 🔥 无参构造，不需要传配置
func NewRedisCache() *RedisCache {
	return &RedisCache{}
}

// 🔥 Start 内部自己从 IConfig 拿配置！
func (r *RedisCache) Start(cfg di.IConfig) error {
	// 直接从配置接口拿数据
	cacheCfg := cfg.GetCacheConfig()

	cli := redis.NewClient(&redis.Options{
		Addr:     cacheCfg.Addr,
		Password: cacheCfg.Password,
		DB:       cacheCfg.DB,
	})

	// 测试连接
	_, err := cli.Ping(context.Background()).Result()
	if err != nil {
		return err
	}

	r.cli = cli
	return nil
}

func (r *RedisCache) Stop() error {
	if r.cli != nil {
		return r.cli.Close()
	}
	return nil
}

func (r *RedisCache) Set(key string, val interface{}, exp time.Duration) error {
	return r.cli.Set(context.Background(), key, val, exp).Err()
}

func (r *RedisCache) Get(key string) string {
	return r.cli.Get(context.Background(), key).Val()
}

func (r *RedisCache) Del(key string) error {
	return r.cli.Del(context.Background(), key).Err()
}
