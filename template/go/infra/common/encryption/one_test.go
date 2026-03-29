/*
 * @Author: taurus-wsk 861522196@qq.com
 * @Date: 2025-08-09 18:51:11
 * @LastEditors: taurus-wsk 861522196@qq.com
 * @LastEditTime: 2026-03-28 21:37:56
 * @FilePath: /eckert/infra/common/encryption/one_test.go
 * @Description: 这是默认设置,请设置`customMade`, 打开koroFileHeader查看配置 进行设置: https://github.com/OBKoro1/koro1FileHeader/wiki/%E9%85%8D%E7%BD%AE
 */
package encryption

import (
	"fmt"
	"testing"
	"time"
)

func TestBcrypt(t *testing.T) {
	// key := []byte("0123456789abcdef")
	AesDecrypt16, err := BcrypHash("123456")
	if err != nil {
		panic("dd")
	}
	// JDJhJDEwJHlvRmpWeDduUWZRbDdDcTdyZXFCTE9hZE9zVTJIbWdmd2J1MW9JV2RORXZ1Y2dBVi5SdUVl
	println("sss:" + AesDecrypt16)
	// 示例密钥，生产环境需随机生成
}

func TestOne(t *testing.T) {
	key := []byte("0123456789abcdef") // 示例密钥，生产环境需随机生成

	// 原始数据
	data := "123456"
	fmt.Println("原始数据:", string(data))

	// 加密
	ciphertext, err := OneEncrypt(data, key)
	if err != nil {
		panic(err)
	}
	fmt.Printf("加密结果: %s\n", ciphertext)

	// 立即解密（有效）
	oneDecrypted, err := OneDecrypt(ciphertext, key)
	if err != nil {
		fmt.Println("解密失败:", err)
	} else {
		fmt.Println("解密成功（有效时间内）:", string(oneDecrypted))
	}

	// 等待11秒后解密（过期）
	fmt.Println("等待4秒后尝试解密...")
	time.Sleep(4 * time.Second)
	oneDecrypted, err = OneDecrypt(ciphertext, key)
	if err != nil {
		fmt.Println("解密失败:", err) // 应输出“密文已过期”
	} else {
		fmt.Println("解密结果:", string(oneDecrypted))
	}
}
