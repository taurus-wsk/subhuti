package enats

import (
	"log"
	"strconv"
	"strings"

	"time"

	"golang.org/x/time/rate"

	"github.com/nats-io/nats.go"
)

var (
	 
	tokenKey   string
)


func initNatsKV() (nats.KeyValue, error) {
	nc, err := nats.Connect("nats://localhost:4222")
	if err != nil {
		return nil, err
	}
	nc.JetStream() // 设置异步发布的最大挂起消息数
	js, err := nc.JetStream()
	if err != nil {
		return nil, err
	}
	tokenKey = "global_tokens"
	// 创建KV桶存储限流状态
	kv, err := js.CreateKeyValue(&nats.KeyValueConfig{
		Bucket:      "rate_limit_bucket",
		Description: "Global rate limit tokens",
		MaxBytes:    1024 * 1024,
		Storage:     nats.FileStorage,
	})
	if err != nil && err != nats.ErrBadBucket {
		log.Printf("创建 KV 桶失败: %v", err)
		return nil, err
	}
	
	// 初始化全局令牌（首次启动）
	if _, err := kv.Get(tokenKey); err == nats.ErrKeyNotFound {
		_, err = kv.Put(tokenKey, []byte("1000"))
	}
		
	return kv, nil
	
}

type LocalLimiter struct {
    limiter    *rate.Limiter
    kv         nats.KeyValue
    instanceID string
    syncInterval time.Duration
	localConsumed int64
}

func NewLocalLimiter(kv nats.KeyValue, instanceID string) *LocalLimiter {
    return &LocalLimiter{
        kv:         kv,
        instanceID: instanceID,
        syncInterval: 100 * time.Millisecond,
        limiter:    rate.NewLimiter(rate.Limit(100), 200), // 初始配额
    }
}
func (l *LocalLimiter) startSync() {
ticker := time.NewTicker(l.syncInterval)
defer ticker.Stop()

for range ticker.C {
	// 1. 上报本地消耗
	 
	current, _ := l.kv.Get(tokenKey)
	valueStr := string(current.Value())
	valueInt, err := strconv.Atoi(valueStr)
	if err != nil {
		log.Printf("Failed to parse token value: %v", err)
		continue
	}
	localConsumed := 0
	newTokens := max(0, valueInt-localConsumed)
	
	// 2. 原子更新全局令牌
	_, err = l.kv.Update(tokenKey, []byte(strconv.Itoa(newTokens)), current.Revision())
	if err != nil {
		log.Printf("Failed to update tokens: %v", err)
		continue
	}
	
	// 3. 获取实例数量动态调整本地配额
	instances, _ := l.kv.Get("instances")
	instanceCount := len(strings.Split(string(instances.Value()), ","))
	newRate := float64(1000) / float64(instanceCount)
	l.limiter.SetLimit(rate.Limit(newRate))
}
}