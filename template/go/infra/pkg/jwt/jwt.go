package jwt

import (
	"crypto/rsa"
	"{{ProjectName}}/infra/common/encryption"
	"errors"
	"log"
	"sync"

	"time"

	"github.com/dgrijalva/jwt-go"

	_ "embed"
)

var (
	ErrTokenExpired     = errors.New("token is expired")
	ErrTokenNotValidYet = errors.New("token not active yet")
	ErrTokenMalformed   = errors.New("that's not even a token")
	ErrTokenInvalid     = errors.New("couldn't handle this token")
)

// JWT 结构体 完整定义
type JWT struct {
	privateKey *rsa.PrivateKey
	publicKey  *rsa.PublicKey
}

// 单例控制
var (
	_jwt *JWT
	once sync.Once
)

// InitJWT 单例初始化（并发安全）
func InitJWT() *JWT {
	once.Do(func() {
		// 加载私钥
		priKeyBytes := encryption.GetPrivateKeyPEM()
		priKey, err := jwt.ParseRSAPrivateKeyFromPEM(priKeyBytes)
		if err != nil {
			log.Fatalf("JWT 私钥加载失败: %v", err)
		}

		// 加载公钥
		pubKeyBytes := encryption.GetPublicKeyPEM()
		pubKey, err := jwt.ParseRSAPublicKeyFromPEM(pubKeyBytes)
		if err != nil {
			log.Fatalf("JWT 公钥加载失败: %v", err)
		}

		_jwt = &JWT{
			privateKey: priKey,
			publicKey:  pubKey,
		}
	})

	return _jwt
}

// GetJWT 全局获取单例（推荐使用）
func GetJWT() *JWT {
	return InitJWT()
}

// 创建一个token
func CreateToken(claims *CustomClaims) (string, error) {
	j := GetJWT()
	token := jwt.NewWithClaims(jwt.SigningMethodRS256, claims)

	return token.SignedString(j.privateKey)
}

// 解析 token
func ParseToken(tokenString string) (*CustomClaims, error) {
	j := GetJWT()
	token, err := jwt.ParseWithClaims(tokenString, &CustomClaims{}, func(token *jwt.Token) (i interface{}, e error) {
		return j.publicKey, nil
	})
	if err != nil {
		if ve, ok := err.(*jwt.ValidationError); ok {
			if ve.Errors&jwt.ValidationErrorMalformed != 0 {
				return nil, ErrTokenMalformed
			} else if ve.Errors&jwt.ValidationErrorExpired != 0 {
				// Token is expired
				return nil, ErrTokenExpired
			} else if ve.Errors&jwt.ValidationErrorNotValidYet != 0 {
				return nil, ErrTokenNotValidYet
			} else {
				return nil, ErrTokenInvalid
			}
		}
	}
	if token != nil {
		if claims, ok := token.Claims.(*CustomClaims); ok && token.Valid {
			return claims, nil
		}
		return nil, ErrTokenInvalid

	} else {
		return nil, ErrTokenInvalid

	}

}

// func NewStandardClaims() jwt.StandardClaims {
// 	return jwt.StandardClaims{
// 		NotBefore: time.Now().Unix(),            // 签名生效时间
// 		ExpiresAt: time.Now().Unix() + 60*60*25, // 过期时间 7天  配置文件
// 		Issuer:    "{{ProjectName}}",                     // 签名的发行者
// 	}
// }

type CustomClaims struct {
	ID          string `json:"id,omitempty"`
	Email       string `json:"email,omitempty"`
	NickName    string `json:"nick_name,omitempty"`
	AuthorityId string `json:"authoriy_id,omitempty"`
	// BufferTime  int64 //缓存时间
	jwt.StandardClaims
}

func NewCustomClaims() *CustomClaims {
	return &CustomClaims{
		AuthorityId: "0000445996",
		// BufferTime:  time.Now().Unix() + 60*60*24,
		StandardClaims: jwt.StandardClaims{
			IssuedAt:  time.Now().Unix(),              // 签名生效时间
			ExpiresAt: time.Now().Unix() + 60*60*24*7, // 过期时间 7天  配置文件
			Issuer:    "{{ProjectName}}",                       // 签名的发行者
		},
	}

}
