// middleware/logger.go
package mid

import (
	"{{ProjectName}}/infra/pkg/elog"

	"github.com/gin-gonic/gin"
)

func Logger() gin.HandlerFunc {
	return func(c *gin.Context) {
		// 1. 获取或生成 trace_id
		reqID := c.GetHeader("X-Request-ID")
		if reqID == "" {
			reqID = elog.GenerateRequestID()
		}

		// 2. 存入 ctx
		ctx := elog.WithRequestIDKey(c.Request.Context(), reqID)
		c.Request = c.Request.WithContext(ctx)

		// 3. 回传前端
		c.Writer.Header().Set("X-Request-ID", reqID)

		// 4. 继续请求
		c.Next()
	}
}
