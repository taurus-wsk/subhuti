package mid

import (
	"{{ProjectName}}/infra/common"

	"github.com/gin-contrib/cors"
	"github.com/gin-gonic/gin"
)

// NewCors creates cors middleware
func NewCors(cfg *cors.Config) gin.HandlerFunc {
	cfg.AllowAllOrigins = true

	if len(cfg.AllowMethods) == 0 {
		cfg.AllowMethods = cors.DefaultConfig().AllowMethods
	}

	if len(cfg.AllowHeaders) == 0 {
		cfg.AllowHeaders = cors.DefaultConfig().AllowHeaders
	}
	// 要 设置允许通过的 header
	cfg.AllowHeaders = append(cfg.AllowHeaders, common.Token)

	return cors.New(*cfg)
}
