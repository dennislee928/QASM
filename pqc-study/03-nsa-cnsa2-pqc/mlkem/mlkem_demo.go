// Package mlkem 演示 ML-KEM (FIPS 203) 金鑰封裝
package mlkem

import (
	"fmt"

	"github.com/cloudflare/circl/kem/mlkem/mlkem768"
)

// Demo 執行 ML-KEM 演示
func Demo() error {
	fmt.Println("╔══════════════════════════════════════════════════════════════╗")
	fmt.Println("║          ML-KEM-768 (FIPS 203) 演示                           ║")
	fmt.Println("╚══════════════════════════════════════════════════════════════╝")
	fmt.Println()

	// 步驟 1：生成密鑰對
	fmt.Println("【步驟 1】生成密鑰對")
	pk, sk, err := mlkem768.GenerateKeyPair(nil)
	if err != nil {
		return fmt.Errorf("生成密鑰對失敗: %w", err)
	}

	pkBytes, _ := pk.MarshalBinary()
	skBytes, _ := sk.MarshalBinary()

	fmt.Printf("  公鑰大小: %d bytes\n", len(pkBytes))
	fmt.Printf("  私鑰大小: %d bytes\n", len(skBytes))
	fmt.Println()

	// 步驟 2：封裝 (Encapsulate)
	fmt.Println("【步驟 2】封裝 (Encapsulate)")
	fmt.Println("  發送方使用接收方的公鑰封裝一個共享秘密")

	ct := make([]byte, mlkem768.CiphertextSize)
	ss1 := make([]byte, mlkem768.SharedKeySize)
	pk.EncapsulateTo(ct, ss1, nil)

	fmt.Printf("  密文大小: %d bytes\n", len(ct))
	fmt.Printf("  共享秘密大小: %d bytes\n", len(ss1))
	fmt.Printf("  共享秘密 (hex, 前 16 bytes): %x\n", ss1[:16])
	fmt.Println()

	// 步驟 3：解封裝 (Decapsulate)
	fmt.Println("【步驟 3】解封裝 (Decapsulate)")
	fmt.Println("  接收方使用私鑰解封裝得到相同的共享秘密")

	ss2 := make([]byte, mlkem768.SharedKeySize)
	sk.DecapsulateTo(ss2, ct)

	fmt.Printf("  解封裝後的共享秘密 (hex, 前 16 bytes): %x\n", ss2[:16])

	// 驗證
	match := true
	for i := range ss1 {
		if ss1[i] != ss2[i] {
			match = false
			break
		}
	}

	if match {
		fmt.Println("  ✓ 共享秘密匹配！")
	} else {
		fmt.Println("  ✗ 共享秘密不匹配！")
		return fmt.Errorf("共享秘密不匹配")
	}
	fmt.Println()

	// 大小摘要
	fmt.Println("【大小摘要】ML-KEM-768")
	fmt.Println("┌────────────────┬────────────────┐")
	fmt.Println("│ 項目           │ 大小 (bytes)   │")
	fmt.Println("├────────────────┼────────────────┤")
	fmt.Printf("│ 公鑰           │ %14d │\n", len(pkBytes))
	fmt.Printf("│ 私鑰           │ %14d │\n", len(skBytes))
	fmt.Printf("│ 密文           │ %14d │\n", len(ct))
	fmt.Printf("│ 共享秘密       │ %14d │\n", len(ss1))
	fmt.Println("└────────────────┴────────────────┘")

	return nil
}

// GetSizes 返回 ML-KEM-768 的各項大小
func GetSizes() (publicKey, privateKey, ciphertext, sharedKey int) {
	return mlkem768.PublicKeySize, mlkem768.PrivateKeySize,
		mlkem768.CiphertextSize, mlkem768.SharedKeySize
}
