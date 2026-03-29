/*
 * @Author: taurus-wsk 861522196@qq.com
 * @Date: 2024-03-14 18:14:04
 * @LastEditors: taurus-wsk 861522196@qq.com
 * @LastEditTime: 2024-03-15 18:31:15
 * @FilePath: \eckert\infrastructure\common\encryption\rsa.go
 * @Description: 这是默认设置,请设置`customMade`, 打开koroFileHeader查看配置 进行设置: https://github.com/OBKoro1/koro1FileHeader/wiki/%E9%85%8D%E7%BD%AE
 */
package encryption

import (
	"crypto/rand"
	"crypto/rsa"
	"crypto/x509"
	_ "embed"
	"encoding/base64"
	"encoding/pem"
	"errors"
	"fmt"
	"os"
)

func GenRsaKey(bits int, filepath string) error {
	// 生成私钥文件
	privateKey, err := rsa.GenerateKey(rand.Reader, bits)
	if err != nil {
		return err
	}
	derStream := x509.MarshalPKCS1PrivateKey(privateKey)
	block := &pem.Block{
		Type:  "RSA PRIVATE KEY",
		Bytes: derStream,
	}
	err = os.WriteFile(filepath+"/private_key.pem", pem.EncodeToMemory(block), 0644)

	// file, err := os.Create("./doc/private.pem")
	// if err != nil {
	// 	return err
	// }
	// err = pem.Encode(file, block)
	if err != nil {
		return err
	}
	// 生成公钥文件
	publicKey := &privateKey.PublicKey
	derPkix, err := x509.MarshalPKIXPublicKey(publicKey)
	if err != nil {
		return err
	}
	block = &pem.Block{
		Type:  "PUBLIC KEY",
		Bytes: derPkix,
	}
	err = os.WriteFile(filepath+"/public_key.pem", pem.EncodeToMemory(block), 0644)
	// file, err = os.Create("./doc/public.pem")
	// if err != nil {
	// 	return err
	// }
	// err = pem.Encode(file, block)
	if err != nil {
		return err
	}
	return nil
}

var publicKey *rsa.PublicKey

var privateKey *rsa.PrivateKey

//go:embed public_key.pem
var publicKeyPEM []byte

func GetPublicKeyPEM() []byte {
	return publicKeyPEM
}
func GetPublicKey() *rsa.PublicKey {
	if publicKey != nil {
		return publicKey
	}
	var err error
	// publicKeyPEM, err := os.ReadFile("c")
	// if err != nil {
	// 	fmt.Println("Error reading public key PEM file:", err)
	// 	return nil
	// }
	publicKeyBlock, _ := pem.Decode(publicKeyPEM)
	publicKeyAny, err := x509.ParsePKIXPublicKey(publicKeyBlock.Bytes)
	if err != nil {
		fmt.Println("Error parsing public key:", err)
		return nil
	}
	publicKey = publicKeyAny.(*rsa.PublicKey)
	return publicKey
}

//go:embed private_key.pem
var privateKeyPEM []byte

func GetPrivateKeyPEM() []byte {
	return privateKeyPEM
}
func GetPrivateKey() *rsa.PrivateKey {
	if privateKey != nil {
		return privateKey
	}
	var err error
	// Load private key from PEM file
	// privateKeyPEM, err := os.ReadFile("private_key.pem")
	// if err != nil {
	// 	fmt.Println("Error reading private key PEM file:", err)
	// 	return nil
	// }

	privateKeyBlock, _ := pem.Decode(privateKeyPEM)
	privateKey, err = x509.ParsePKCS1PrivateKey(privateKeyBlock.Bytes)
	if err != nil {
		fmt.Println("Error parsing private key:", err)
		return nil
	}
	return privateKey
}

// 公钥加密
func RSAEncryptData(data string) (string, error) {
	publicKey := GetPublicKey()
	if publicKey == nil {
		return "", errors.New("无法获取到公钥")
	}
	encryptedData, err := rsa.EncryptPKCS1v15(rand.Reader, publicKey, []byte(data))
	if err != nil {
		return "", err
	}
	str := base64.StdEncoding.EncodeToString(encryptedData)
	return str, nil
}

// 私钥解密
func RSADecryptData(encryptedData string) (string, error) {
	data_byte, err := base64.StdEncoding.DecodeString(encryptedData)
	if err != nil {
		return "", err
	}
	privateKey := GetPrivateKey()
	if privateKey == nil {
		return "", errors.New("无法获取到私钥")
	}
	decryptedData, err := rsa.DecryptPKCS1v15(rand.Reader, privateKey, data_byte)
	if err != nil {
		return "", err
	}
	// base64.StdEncoding.EncodeToString()
	return string(decryptedData), nil
}
