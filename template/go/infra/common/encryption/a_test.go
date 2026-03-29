/*
 * @Author: taurus-wsk 861522196@qq.com
 * @Date: 2024-03-14 19:07:03
 * @LastEditors: taurus-wsk 861522196@qq.com
 * @LastEditTime: 2024-03-15 16:56:16
 * @FilePath: \eckert\infrastructure\common\encryption\a_test.go
 * @Description: 这是默认设置,请设置`customMade`, 打开koroFileHeader查看配置 进行设置: https://github.com/OBKoro1/koro1FileHeader/wiki/%E9%85%8D%E7%BD%AE
 */
package encryption

import (
	"fmt"
	"testing"
)

func TestAA(t *testing.T) {
	GenRsaKey(1024, "./")
}

func TestRSA(t *testing.T) {

	// Encrypt data with public key
	originalData := "123456"
	encryptedData, err := RSAEncryptData(originalData)
	if err != nil {
		fmt.Println("Error encrypting data:", err)
		return
	}
	fmt.Println("Original data:", originalData)
	// fmt.Println("Encrypted data:", base64.StdEncoding.EncodeToString(encryptedData))
	fmt.Println("Encrypted data:", encryptedData)
	// Decrypt data with private key
	decryptedData, err := RSADecryptData(encryptedData)
	if err != nil {
		fmt.Println("Error decrypting data:", err)
		return
	}

	fmt.Println("Decrypted data:", string(decryptedData))
}

func TestAA4(t *testing.T) {
	// const key = "my32secretkey1234567890abcdefghi"   // 和Flutter一致的32位密钥
	// encryptedBase64 := "nq6nfEw1E6XV9/BLZ69FTmD7jdJHnrFTMTc2NDg3MDE3Nzg4NQ==" // 替换成Flutter实际输出的加密串

	// plaintext, err := AesDecrypt16(encryptedBase64)
	// if err != nil {
	// 	fmt.Printf("解密失败: %v\n", err)
	// 	return
	// }
	// fmt.Println("解密成功:", plaintext) // 输出：需要加密的内容

}

func TestAA5(t *testing.T) {
	// const key = "my32secretkey1234567890abcdefghi"   // 和Flutter一致的32位密钥
	res := Encrypt("123456", nil)
	fmt.Println("加密成功:", string(res))
	res2 := Decrypt(res, nil)
	fmt.Println("解密成功:", string(res2)) // 输出：需要加密的内容

}
