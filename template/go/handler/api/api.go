/*
 * @Author: taurus-wsk 861522196@qq.com
 * @Date: 2026-03-25 02:08:33
 * @LastEditors: taurus-wsk 861522196@qq.com
 * @LastEditTime: 2026-03-28 21:16:05
 * @FilePath: /{{ProjectName}}/handler/api/api.go
 * @Description: 这是默认设置,请设置`customMade`, 打开koroFileHeader查看配置 进行设置: https://github.com/OBKoro1/koro1FileHeader/wiki/%E9%85%8D%E7%BD%AE
 */
package api

import (
	"{{ProjectName}}/app/base_service"

	"{{ProjectName}}/infra/pkg/di"
	"{{ProjectName}}/infra/pkg/ehttp"

	"github.com/gin-gonic/gin"
)

// ##############################
// ✅ 你要的：注入 ehttp + app
// ##############################
type ApiHandler struct {
	base *base_service.BaseApp
	*di.BaseComponentNode
}

var HandlerName = "ApiHandler"

func (h *ApiHandler) Build(c *di.Container) any {

	ba, err := di.GetComponent[*base_service.BaseApp](c, base_service.BaseAppData.ComponentID())
	if err != nil {
		return nil
	}
	return &ApiHandler{
		base: ba,
	}
}

func NewApiHandler() *ApiHandler {

	return &ApiHandler{
		BaseComponentNode: di.NewBaseComponentNode(di.NodePresentation, HandlerName),
	}
}

func (h *ApiHandler) Register0(g *gin.Engine) {
	g.POST("/{{ProjectName}}/v1/basic/send_code", ehttp.Wrap(h.base.SendCode))
	g.POST("/{{ProjectName}}/v1/basic/register", ehttp.Wrap(h.base.Register))
	g.POST("/{{ProjectName}}/v1/basic/login", ehttp.Wrap(h.base.Login))
	g.POST("/{{ProjectName}}/v1/basic/update_password", ehttp.Wrap(h.base.UpdatePassWord))
}

func (h *ApiHandler) RegisterUser(g *gin.Engine) {
	// 🔥 这个组里所有路由 自动带 JWTAuth
	g.POST("/{{ProjectName}}/v1/basic/update_name", ehttp.Wrap(h.base.UpdateName))
	g.POST("/{{ProjectName}}/v1/basic/logout", ehttp.Wrap(h.base.Logout))
}

// ##############################
// ✅ 你想拆多少就拆多少
// ##############################
func (h *ApiHandler) RegisterOther() {
	// ... 更多路由
}
