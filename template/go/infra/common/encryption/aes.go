package encryption

import (
	"bytes"
	"crypto/aes"
	"crypto/cipher"
	"crypto/rand"
	"encoding/base64"
	"fmt"
	"strings"

	"io"
)

// 32 字节 = AES-256（最安全）
var defaultKey = []byte("example key 1234example key 1234")

// Encrypt AES-CBC 加密
func Encrypt(text string, key ...[]byte) string {
	usedKey := defaultKey
	if len(key) > 0 && len(key[0]) == 32 {
		usedKey = key[0]
	}

	plaintext := []byte(text)
	block, err := aes.NewCipher(usedKey)
	if err != nil {
		panic(err)
	}

	// PKCS7 填充（CBC 必须）
	plaintext = pkcs7Pad(plaintext, aes.BlockSize)

	// 生成随机 IV
	ciphertext := make([]byte, aes.BlockSize+len(plaintext))
	iv := ciphertext[:aes.BlockSize]
	if _, err := io.ReadFull(rand.Reader, iv); err != nil {
		panic(err)
	}

	// CBC 加密（你要的新版）
	mode := cipher.NewCBCEncrypter(block, iv)
	mode.CryptBlocks(ciphertext[aes.BlockSize:], plaintext)

	return base64.StdEncoding.EncodeToString(ciphertext)
}

// Decrypt AES-CBC 解密
func Decrypt(cipherText string, key ...[]byte) string {
	usedKey := defaultKey
	if len(key) > 0 && len(key[0]) == 32 {
		usedKey = key[0]
	}

	ciphertext, err := base64.StdEncoding.DecodeString(cipherText)
	if err != nil {
		return ""
	}

	block, err := aes.NewCipher(usedKey)
	if err != nil {
		return ""
	}

	if len(ciphertext) < aes.BlockSize {
		return ""
	}

	iv := ciphertext[:aes.BlockSize]
	ciphertext = ciphertext[aes.BlockSize:]

	if len(ciphertext)%aes.BlockSize != 0 {
		return ""
	}

	// CBC 解密
	mode := cipher.NewCBCDecrypter(block, iv)
	mode.CryptBlocks(ciphertext, ciphertext)

	// 去除填充
	ciphertext = pkcs7Unpad(ciphertext)
	return string(ciphertext)
}

// PKCS7 填充（CBC 必需）
func pkcs7Pad(data []byte, blockSize int) []byte {
	padding := blockSize - len(data)%blockSize
	padText := bytes.Repeat([]byte{byte(padding)}, padding)
	return append(data, padText...)
}

// PKCS7 去填充
func pkcs7Unpad(data []byte) []byte {
	length := len(data)
	unpadding := int(data[length-1])
	if unpadding < 1 || unpadding > aes.BlockSize {
		return nil
	}
	return data[:length-unpadding]
}

// 使用示例
// FlutterAesDecrypt 解密Flutter的AES-CFB64（64位段大小）加密数据
func FlutterAesDecrypt(encryptedBase64 string, key string) (string, error) {
	// 1. 密钥处理（与Flutter完全一致）
	// key := "my32secretkey1234567890abcdefghi"
	processedKey := padRight(key, 32, '0')
	if len(processedKey) > 32 {
		processedKey = processedKey[:32]
	}
	keyBytes := []byte(processedKey)
	if len(keyBytes) != 32 {
		return "", fmt.Errorf("密钥处理后必须32字节，实际%d字节", len(keyBytes))
	}

	// 2. Base64解码
	encryptedBytes, err := base64.StdEncoding.DecodeString(encryptedBase64)
	if err != nil {
		return "", fmt.Errorf("base64解码失败: %v", err)
	}
	if len(encryptedBytes) < 17 {
		return "", fmt.Errorf("密文太短（至少17字节），实际%d字节", len(encryptedBytes))
	}

	// 3. 提取IV（16字节）和密文
	iv := encryptedBytes[:16]
	cipherText := encryptedBytes[16:]

	// 4. 初始化AES-CFB-64模式（关键：段大小64位）
	block, err := aes.NewCipher(keyBytes)
	if err != nil {
		return "", err
	}

	// 手动实现CFB-64模式（因为Golang标准库默认是8位，需适配64位）
	decrypted := make([]byte, len(cipherText))
	cfb64Decrypt(block, iv, cipherText, decrypted)
	r := filterControlChars(string(decrypted))
	// 5. 过滤控制字符
	return r, nil
}

// 手动实现CFB-64模式解密（段大小64位，匹配Flutter的CFB64）
func cfb64Decrypt(block cipher.Block, iv, cipherText, decrypted []byte) {
	blockSize := block.BlockSize() // AES块大小固定16字节
	if len(iv) != blockSize {
		panic("IV长度必须等于块大小（16字节）")
	}
	if len(cipherText) != len(decrypted) {
		panic("密文和解密结果长度必须一致")
	}

	// CFB-64的段大小是8字节（64位）
	segmentSize := 8
	if blockSize < segmentSize {
		panic("块大小必须大于等于段大小")
	}

	// 初始化反馈寄存器
	feedback := make([]byte, blockSize)
	copy(feedback, iv)

	for i := 0; i < len(cipherText); i += segmentSize {
		// 加密反馈寄存器，得到密钥流
		keyStream := make([]byte, blockSize)
		block.Encrypt(keyStream, feedback)

		// 计算当前段的长度（最后一段可能不足8字节）
		segmentLen := segmentSize
		if i+segmentLen > len(cipherText) {
			segmentLen = len(cipherText) - i
		}

		// 密钥流与密文异或，得到明文
		for j := 0; j < segmentLen; j++ {
			decrypted[i+j] = cipherText[i+j] ^ keyStream[j]
		}

		// 更新反馈寄存器（左移8字节，尾部补充当前密文段）
		copy(feedback, feedback[segmentSize:])
		copy(feedback[blockSize-segmentSize:], cipherText[i:i+segmentLen])
	}
}

// 辅助函数：字符串补右（与Flutter padRight一致）
func padRight(s string, targetLen int, pad rune) string {
	if len(s) >= targetLen {
		return s
	}
	return s + strings.Repeat(string(pad), targetLen-len(s))
}

// 过滤控制字符（与Flutter一致）
func filterControlChars(s string) string {
	var builder strings.Builder
	for _, r := range s {
		if r >= 32 && r <= 126 {
			builder.WriteRune(r)
		}
	}
	return builder.String()
}
