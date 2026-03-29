package encryption

import (
	"golang.org/x/crypto/bcrypt"
)

// 让密码不是明文存入数据库
func BcrypHash(password string) (string, error) {
	hashedPassword, err := bcrypt.GenerateFromPassword([]byte(password), bcrypt.DefaultCost)
	if err != nil {
		return "", err
	}
	return string(hashedPassword), nil
	// return str, nil
}

func BcrypCheck(password string, hashed string) bool {
	err := bcrypt.CompareHashAndPassword([]byte(hashed), []byte(password))
	return err == nil
}
