/*
 * @Author: taurus-wsk 861522196@qq.com
 * @Date: 2026-03-24 22:40:58
 * @LastEditors: taurus-wsk 861522196@qq.com
 * @LastEditTime: 2026-03-28 22:27:19
 * @FilePath: /{{ProjectName}}/domain/base/aggregate/base.go
 * @Description: 这是默认设置,请设置`customMade`, 打开koroFileHeader查看配置 进行设置: https://github.com/OBKoro1/koro1FileHeader/wiki/%E9%85%8D%E7%BD%AE
 */
package aggregate

import (
	"{{ProjectName}}/infra/common/encryption"
	"errors"
)

// Base 聚合根（全部大写公开）
type Base struct {
	Id           uint64 // 内部ID
	UserId       string `json:"user_id"`   // 对外暴露唯一ID（永不改变）
	UserName     string `json:"user_name"` // 可修改昵称
	Email        string `json:"email"`
	Password     string `json:"password"` // 哈希密码
	DataPassword string // 临时明文密码
	JwtToken     string `json:"jwt_token"` // 临时token，不存DB
	Code         string `json:"code"`      // 验证码
}

// ##############################
// 领域业务方法（游戏用户基础功能）
// ##############################

// SetUsername 修改昵称（业务规则）
func (b *Base) SetUsername(name string) {
	b.UserName = name
}

// SetPassword 加密密码
func (b *Base) SetPassword(pwd string) error {

	AesDecrypt16, err := encryption.BcrypHash(pwd)
	if err != nil {
		return errors.New("密码加密失败")
	}
	b.Password = AesDecrypt16
	return nil
}

// SetJwt 设置临时Token
func (b *Base) SetJwt(token string) {
	b.JwtToken = token
}

// SetCode 设置验证码
func (b *Base) SetCode(code string) {
	b.Code = code
}

// CheckPassword 校验密码
func (b *Base) CheckPassword(input string) bool {
	AesDecrypt16, err := encryption.BcrypHash(input)
	if err != nil {
		return false
	}
	return b.Password == AesDecrypt16
}

// CheckCode 校验验证码
func (b *Base) CheckCode(input string) bool {
	return b.Code == input
}
