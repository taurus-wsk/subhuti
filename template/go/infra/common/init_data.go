package common

import (
	"{{ProjectName}}/infra/pkg/di"
	"encoding/base64"
	"fmt"
)

var RootDir string

type InitData struct {
	SqlConfig        *SqlConfig
	Env              string
	Redis            *Redis
	ZincSearchConfig *ZincSearchConfig
}

type SqlConfig struct {
	Username     string
	Password     string
	Path         string
	Port         string
	DbName       string
	Config       string
	MaxIdleConns int
	MaxOpenConns int
}
type Redis struct {
	Path     string
	Password string
}

type ZincSearchConfig struct {
	BaseURL    string
	AuthHeader string
	IndexName  string
}

// var Data = &InitData{}

func NewInitData(env *string) *InitData {
	// 120.46.184.74
	// 120.46.184.74

	d1 := &InitData{
		Env: "local",
		SqlConfig: &SqlConfig{
			Username:     "postgres",
			Password:     "123456",
			Path:         "127.0.0.1",
			Port:         "5432",
			DbName:       "postgres",
			Config:       " sslmode=disable TimeZone=Asia/Shanghai",
			MaxIdleConns: 10,
			MaxOpenConns: 10,
		},
		Redis: &Redis{
			Path:     "127.0.0.1:6379",
			Password: "123456",
		},
		ZincSearchConfig: &ZincSearchConfig{
			BaseURL:    "120.46.184.74:4080",
			AuthHeader: fmt.Sprintf("Basic %s", basicAuth("admin", "Complexpass#123")),
			IndexName:  "articles", // 索引名
		},
	}
	d2 := &InitData{
		SqlConfig: &SqlConfig{
			Username:     "postgres",
			Password:     "123456",
			Path:         "postgres-service",
			Port:         "5432",
			DbName:       "{{ProjectName}}",
			Config:       " sslmode=disable",
			MaxIdleConns: 10,
			MaxOpenConns: 10,
		},
		Redis: &Redis{
			Path:     "120.46.184.74:6379",
			Password: "123456",
		},
		ZincSearchConfig: &ZincSearchConfig{
			BaseURL:    "http://zincsearch-service:4080",
			AuthHeader: fmt.Sprintf("Basic %s", basicAuth("admin", "Complexpass#123")),
			IndexName:  "articles", // 索引名
		},
		Env: "release",
	}
	arr := []*InitData{d1, d2}
	for i := range arr {
		if arr[i].Env == *env {
			// Data = arr[i]
			return arr[i]
		}
	}

	// if Data.Env == "release" {
	// 	Data.SqlConfig.Path = "my-postgres-postgresql.postgres.svc.cluster.local"
	// 	Data.SqlConfig.Password = "Wsk123456"
	// }
	return arr[0]
}

func basicAuth(username, password string) string {
	auth := username + ":" + password
	return base64.StdEncoding.EncodeToString([]byte(auth))
}

func (i InitData) DIConfig() {}

func (i InitData) GetDBConfig() di.DBConfig {
	dsn := "host=" + i.SqlConfig.Path +
		" port=" + i.SqlConfig.Port + // 需要确保配置中有端口字段
		" user=" + i.SqlConfig.Username +
		" password=" + i.SqlConfig.Password +
		" dbname=" + i.SqlConfig.DbName +
		" " + i.SqlConfig.Config // 额外配置如 sslmode=disable

	return di.DBConfig{
		DSN: dsn,
	}
}
func (i InitData) GetCacheConfig() di.CacheConfig {
	return di.CacheConfig{
		Addr:     i.Redis.Path,
		Password: i.Redis.Password,
		DB:       0,
	}
}
