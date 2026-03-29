package util

import (
	"errors"
	"regexp"
)

func ValidateEmail(email string) error {
	// 正则表达式模式
	pattern := `^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$`

	// 编译正则表达式
	reg := regexp.MustCompile(pattern)

	// 匹配邮箱
	if reg.MatchString(email) {
		return nil
	} else {
		return errors.New("无效的邮箱格式")
	}
}
