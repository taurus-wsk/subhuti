package ehttp

import (
	"context"
	"{{ProjectName}}/infra/pkg/elog"
	"{{ProjectName}}/infra/po"
	"time"

	"github.com/gin-gonic/gin"
)

// ===========================
// 🔥 4. 一次性全部注册到 Gin
// ===========================
// ===========================
// 统一返回
// ===========================
type ApiResponse struct {
	RequestId string       `json:"request_id"`
	Code      int          `json:"code"`
	Msg       string       `json:"msg"`
	Time      po.LocalTime `json:"time"`
	Data      any          `json:"data"`
}

func Success(ctx context.Context, data any) ApiResponse {

	return ApiResponse{elog.GetIdFromContext(ctx, elog.RequestIDKey), 200, "ok", po.LocalTime(time.Now()), data}
}
func Fail(ctx context.Context, msg string) ApiResponse {

	return ApiResponse{elog.GetIdFromContext(ctx, elog.RequestIDKey), 500, msg, po.LocalTime(time.Now()), nil}
}

type IRequest interface{ IRequest() }
type IResponse interface{ IResponse() }

type Request struct{}
type Response struct{}

// 给所有结构体“空实现”即可
func (Request) IRequest()   {}
func (Response) IResponse() {}

type HandlerFunc[Req IRequest, Res IResponse] func(ctx context.Context, req *Req) (*Res, error)

// 装饰器函数
func Wrap[Req IRequest, Res IResponse](
	f HandlerFunc[Req, Res],
) gin.HandlerFunc {
	return func(gc *gin.Context) {
		var req Req
		if err := gc.ShouldBind(&req); err != nil {
			gc.JSON(200, Fail(gc, "参数错误："+err.Error()))
			return
		}
		res, err := f(gc.Request.Context(), &req)
		if err != nil {
			gc.JSON(200, Fail(gc.Request.Context(), err.Error()))
			return
		}
		gc.JSON(200, Success(gc.Request.Context(), res))
	}
}
