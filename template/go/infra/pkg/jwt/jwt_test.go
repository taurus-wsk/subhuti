package jwt

import (
	"testing"
)

func TestMyFunction(t *testing.T) {
	// Test logic here

	// c := CustomClaims{

	// 	ID:             123,
	// 	NickName:       "123",
	// 	Email:       "23",
	// 	AuthorityId:    "23",
	// 	BufferTime:     60 * 60 * 24, // 缓冲时间1天 缓冲时间内会获得新的token刷新令牌 此时一个用户会存在两个有效令牌 但是前端只留一个 另一个会丢失
	// 	StandardClaims: NewStandardClaims(),
	// }

	jt := InitJWT()
	print(jt)
	// s, e := jt.CreateToken(c)
	// if e == nil {
	// 	print(s)
	// }
}
