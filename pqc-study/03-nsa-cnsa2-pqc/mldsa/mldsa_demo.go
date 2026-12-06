// Package mldsa 演示 ML-DSA (FIPS 204) 數位簽章
package mldsa

import (
	"fmt"

	"github.com/cloudflare/circl/sign/mldsa/mldsa65"
)

// Demo 執行 ML-DSA 演示
func Demo() error {
	fmt.Println("╔══════════════════════════════════════════════════════════════╗")
	fmt.Println("║          ML-DSA-65 (FIPS 204) 演示                            ║")
	fmt.Println("╚══════════════════════════════════════════════════════════════╝")
	fmt.Println()

	// 步驟 1：生成密鑰對
	fmt.Println("【步驟 1】生成密鑰對")
	pk, sk, err := mldsa65.GenerateKey(nil)
	if err != nil {
		return fmt.Errorf("生成密鑰對失敗: %w", err)
	}

	pkBytes := pk.Bytes()
	skBytes := sk.Bytes()

	fmt.Printf("  公鑰大小: %d bytes\n", len(pkBytes))
	fmt.Printf("  私鑰大小: %d bytes\n", len(skBytes))
	fmt.Println()

	// 步驟 2：簽署訊息
	fmt.Println("【步驟 2】簽署訊息")
	message := []byte("Hello, Post-Quantum World! 這是一個測試訊息。")
	fmt.Printf("  訊息: %s\n", string(message))
	fmt.Printf("  訊息長度: %d bytes\n", len(message))

	signature := make([]byte, mldsa65.SignatureSize)
	err = mldsa65.SignTo(sk, message, nil, false, signature)
	if err != nil {
		return fmt.Errorf("簽署失敗: %w", err)
	}

	fmt.Printf("  簽章大小: %d bytes\n", len(signature))
	fmt.Printf("  簽章 (hex, 前 32 bytes): %x\n", signature[:32])
	fmt.Println()

	// 步驟 3：驗證簽章
	fmt.Println("【步驟 3】驗證簽章")
	valid := mldsa65.Verify(pk, message, nil, signature)

	if valid {
		fmt.Println("  ✓ 簽章驗證成功！")
	} else {
		fmt.Println("  ✗ 簽章驗證失敗！")
		return fmt.Errorf("簽章驗證失敗")
	}
	fmt.Println()

	// 步驟 4：測試竄改偵測
	fmt.Println("【步驟 4】測試竄改偵測")
	tamperedMessage := []byte("Hello, Post-Quantum World! 這是被竄改的訊息。")
	tamperedValid := mldsa65.Verify(pk, tamperedMessage, nil, signature)

	if !tamperedValid {
		fmt.Println("  ✓ 正確偵測到訊息被竄改！")
	} else {
		fmt.Println("  ✗ 未能偵測竄改！")
	}
	fmt.Println()

	// 大小摘要
	fmt.Println("【大小摘要】ML-DSA-65")
	fmt.Println("┌────────────────┬────────────────┐")
	fmt.Println("│ 項目           │ 大小 (bytes)   │")
	fmt.Println("├────────────────┼────────────────┤")
	fmt.Printf("│ 公鑰           │ %14d │\n", len(pkBytes))
	fmt.Printf("│ 私鑰           │ %14d │\n", len(skBytes))
	fmt.Printf("│ 簽章           │ %14d │\n", len(signature))
	fmt.Println("└────────────────┴────────────────┘")

	return nil
}

// GetSizes 返回 ML-DSA-65 的各項大小
func GetSizes() (publicKey, privateKey, signature int) {
	return mldsa65.PublicKeySize, mldsa65.PrivateKeySize, mldsa65.SignatureSize
}
