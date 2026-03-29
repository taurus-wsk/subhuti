/*
 * @Author: taurus-wsk 861522196@qq.com
 * @Date: 2026-03-24 22:50:47
 * @LastEditors: taurus-wsk 861522196@qq.com
 * @LastEditTime: 2026-03-28 23:00:54
 * @FilePath: /{{ProjectName}}/domain/base/dto/base.go
 * @Description: 这是默认设置,请设置`customMade`, 打开koroFileHeader查看配置 进行设置: https://github.com/OBKoro1/koro1FileHeader/wiki/%E9%85%8D%E7%BD%AE
 */
package dto

import "{{ProjectName}}/infra/pkg/ehttp"

// 注册
type RegisterReq struct {
	Email    string `json:"email"`
	UserName string `json:"user_name"`
	Password string `json:"password"`
	Code     string `json:"code"`
	*ehttp.Request
}
type RegisterRes struct {
	Email    string `json:"email"`
	UserName string `json:"user_name"`
	*ehttp.Response
}

// 登录
type LoginReq struct {
	Email    string `json:"email"`
	Password string `json:"password"`
	*ehttp.Request
}
type LoginRes struct {
	Email    string `json:"email"`
	JWT      string `json:"jwt_token"`
	UserName string `json:"user_name"`
	*ehttp.Response
}

// 发送验证码
type SendCodeReq struct {
	Email string `json:"email"`
	*ehttp.Request
}
type SendCodeRes struct {
	Code string `json:"code"`
	*ehttp.Response
}

// 修改昵称
type UpdateNameReq struct {
	UserId   string `json:"user_id"`
	UserName string `json:"user_name"`
	*ehttp.Request
}

type UpdateNameRes struct {
	UserName string `json:"user_name"`
	*ehttp.Response
}

// 修改密码 无返回
type UpdatePassWordReq struct {
	Email    string `json:"email"`
	Code     string `json:"code"`
	PassWord string `json:"pass_word"`
	*ehttp.Request
}

type UpdatePassWordRes struct {
	*ehttp.Response
}

// 退出登录
type LogoutReq struct {
	UserName string `json:"user_name"`
	UserId   string `json:"user_id"`
	*ehttp.Request
}

type LogoutRes struct {
	UserName string `json:"user_name"`
	UserId   string `json:"user_id"`
	*ehttp.Response
}
