package mid

import (
	"{{ProjectName}}/infra/pkg/elog"
	"fmt"
	"runtime/debug"

	"github.com/gin-gonic/gin"
)

func RecoveryMiddleware() gin.HandlerFunc {
	return func(c *gin.Context) {
		defer func() {
			if err := recover(); err != nil {
				// 获取【完整调用栈】
				stackInfo := string(debug.Stack())
				// 拼接完整错误
				msg := fmt.Sprintf("panic 异常: %v\n调用栈:\n%s", err, stackInfo)

				// 打印到日志（这行会输出 【哪个文件.哪一行.什么函数】 全部信息）
				elog.GlobalLogger.Info(msg)

				// 返回给前端
				c.JSON(500, gin.H{
					"status": "fail",
					"msg":    "服务器内部错误",
				})
				c.Abort()
			}
		}()

		c.Next()
	}
}
