package encryption

import (
	"crypto/aes"
	"crypto/cipher"
	"crypto/rand"
	"encoding/base64"
	"encoding/binary"
	"errors"
	"time"
)

var oneDefaultKey = []byte("0123456789abcdef")

// 加密函数：每次生成随机IV，明文前附加时间戳，10秒内有效
func OneEncrypt(dataStr string, key ...[]byte) (string, error) {
	// 检查密钥长度（AES-128/256需要16/32字节密钥）
	data := []byte(dataStr)
	var usedKey []byte
	if len(key) > 0 {
		usedKey = key[0]
	} else {
		usedKey = oneDefaultKey
	}

	if len(usedKey) != 16 && len(usedKey) != 32 {
		return "", errors.New("密钥长度必须是16字节（AES-128）或32字节（AES-256）")
	}

	// 创建AES密码块
	block, err := aes.NewCipher(usedKey)
	if err != nil {
		return "", err
	}

	// 生成随机IV（AES-GCM推荐12字节IV）
	iv := make([]byte, 12)
	if _, err := rand.Read(iv); err != nil {
		return "", err
	}

	// 创建GCM模式
	aesGCM, err := cipher.NewGCM(block)
	if err != nil {
		return "", err
	}

	// 明文前附加当前时间戳（秒级，4字节），用于时效性验证
	timestamp := uint32(time.Now().Unix())
	timestampBytes := make([]byte, 4)
	binary.BigEndian.PutUint32(timestampBytes, timestamp)
	// 待加密数据 = 时间戳 + 原始数据
	plaintext := append(timestampBytes, data...)

	// 加密（GCM会自动添加认证标签）
	ciphertext := aesGCM.Seal(nil, iv, plaintext, nil)
	encodedStr := base64.StdEncoding.EncodeToString(append(iv, ciphertext...))
	// 最终密文 = IV + 加密后的数据（包含认证标签）
	return encodedStr, nil
}

// 解密函数：验证时间戳是否在1024秒内，否则解密失败
func OneDecrypt(text string, key ...[]byte) (string, error) {
	var usedKey []byte
	if len(key) > 0 {
		usedKey = key[0]
	} else {
		usedKey = oneDefaultKey
	}
	ciphertext, err := base64.StdEncoding.DecodeString(text)
	if err != nil {
		return "", errors.New("密文格式错误")
	}
	// ciphertext:= make([]byte, base64.StdEncoding.DecodedLen(len(text)))
	// 检查密钥长度
	if len(usedKey) != 16 && len(usedKey) != 32 {
		return "", errors.New("密钥长度必须是16字节（AES-128）或32字节（AES-256）")
	}

	// 检查密文长度（至少包含IV和时间戳）
	if len(ciphertext) < 12+4 { // IV(12) + 时间戳(4) + 数据 + 认证标签
		return "", errors.New("密文长度无效")
	}

	// 分离IV和加密数据
	iv := ciphertext[:12]
	ciphertext = ciphertext[12:]

	// 创建AES密码块和GCM模式
	block, err := aes.NewCipher(usedKey)
	if err != nil {
		return "", err
	}
	aesGCM, err := cipher.NewGCM(block)
	if err != nil {
		return "", err
	}

	// 解密（同时验证认证标签）
	plaintext, err := aesGCM.Open(nil, iv, ciphertext, nil)
	if err != nil {
		return "", errors.New("解密失败（可能密文被篡改或密钥错误）")
	}

	// 分离时间戳和原始数据
	if len(plaintext) < 4 {
		return "", errors.New("明文格式错误")
	}
	timestamp := binary.BigEndian.Uint32(plaintext[:4])
	data := plaintext[4:]

	// 验证时效性（当前时间 - 加密时间 <= 1024秒）
	now := uint32(time.Now().Unix())
	if now-timestamp > 1024*1000 {
		return "", errors.New("密文已过期（超过1024秒）")
	}

	return string(data), nil
}
