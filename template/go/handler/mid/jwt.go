/*
 * @Author: taurus-wsk 861522196@qq.com
 * @Date: 2026-03-28 16:52:44
 * @LastEditors: taurus-wsk 861522196@qq.com
 * @LastEditTime: 2026-03-28 17:09:36
 * @FilePath: /{{ProjectName}}/handler/mid/jwt.go
 * @Description: 这是默认设置,请设置`customMade`, 打开koroFileHeader查看配置 进行设置: https://github.com/OBKoro1/koro1FileHeader/wiki/%E9%85%8D%E7%BD%AE
 */
package mid

import (
	"{{ProjectName}}/infra/common"
	"{{ProjectName}}/infra/pkg/di"
	"{{ProjectName}}/infra/pkg/elog"
	"{{ProjectName}}/infra/pkg/jwt"
	"net/http"
	"strconv"

	"github.com/gin-gonic/gin"
)

// import "github.com/gin-gonic/gin"
func JWTAuth() gin.HandlerFunc {
	return func(c *gin.Context) {
		token := c.Request.Header.Get(common.Token)
		if token == "" {
			c.JSON(http.StatusUnauthorized, gin.H{
				"code":    http.StatusUnauthorized,
				"message": "拦截报错：没有jwt",
			})
			c.Abort()
			return
		}

		// 1. 解析 token
		claims, err := jwt.ParseToken(token)
		if err != nil {
			c.JSON(http.StatusUnauthorized, gin.H{
				"code":    http.StatusUnauthorized,
				"message": "拦截报错：token 无效或已过期",
			})
			c.Abort()
			return
		}

		// 🔥 🔥 🔥 从 Gin Context 获取 DI 容器
		diContainer, exists := c.Get("dic")
		if !exists {
			c.JSON(http.StatusInternalServerError, gin.H{"message": "拦截报错：DI 容器不存在"})
			c.Abort()
			return
		}
		container := diContainer.(*di.Container)

		// 🔥 从 DI 容器里拿缓存（完全符合你的架构！）
		cache := container.Cache()

		// 2. 验证 Redis 里的登录状态
		timeStr := cache.Get(claims.ID)
		if timeStr == "" {
			c.JSON(http.StatusUnauthorized, gin.H{"message": "拦截报错：用户已退出登录"})
			c.Abort()
			return
		}

		// 3. 验证 token 签发时间（防止重复使用旧 token）
		result, _ := strconv.ParseInt(timeStr, 10, 64)
		if result > claims.StandardClaims.IssuedAt {
			c.JSON(http.StatusUnauthorized, gin.H{"message": "拦截报错：token 已失效"})
			c.Abort()
			return
		}

		// 4. 存入上下文
		// c.Request.Context().("claims", claims)
		ctx := elog.WithUserId(c.Request.Context(), claims.ID)
		c.Request = c.Request.WithContext(ctx)
		c.Next()
	}
}
