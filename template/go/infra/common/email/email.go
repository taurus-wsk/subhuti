package email

import (
	"bytes"
	"crypto/tls"
	"html/template"

	_ "embed"

	"gopkg.in/gomail.v2"
)

func CreatDialer() *gomail.Dialer {
	dialer := gomail.NewDialer("smtp.qq.com", 465, "861522196@qq.com", "vwnpudunasfcbdbb") //AuthCode为邮箱的授权码(填自己的)
	dialer.TLSConfig = &tls.Config{InsecureSkipVerify: true}
	return dialer
}

//go:embed code.html
var code_html string

// 发送邮件函数,+邮箱可用性验证
func SendCodeEmail(qqEmail string, code string) error {
	dialer := CreatDialer()
	// 发送邮件的QQ邮箱地址
	// qqEmail = "861522196@qq.com"

	// 检查电子邮件地址是否可用

	// if err != nil {
	// 	return fmt.Errorf("email address %s is not available: %s", to, err.Error())
	// }
	// 创建邮件消息

	t, err := template.New("code_html").Parse(code_html)
	if err != nil {
		return err
	}
	var tpl bytes.Buffer
	data := map[string]string{
		"code": code,
	}
	if err := t.Execute(&tpl, data); err != nil {

		return err
	}
	message := gomail.NewMessage()
	message.SetHeader("From", qqEmail)
	message.SetHeader("To", qqEmail)
	message.SetHeader("Subject", "验证码")
	message.SetBody("text/html", tpl.String())

	if err := dialer.DialAndSend(message); err != nil {
		return err
	}
	return nil
}
