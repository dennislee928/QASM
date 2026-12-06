// Package slhdsa 演示 SLH-DSA (FIPS 205) 數位簽章
package slhdsa

import (
	"crypto/rand"
	"fmt"

	"github.com/cloudflare/circl/sign/slhdsa"
)

// Demo 執行 SLH-DSA 演示
func Demo() error {
	fmt.Println("╔══════════════════════════════════════════════════════════════╗")
	fmt.Println("║          SLH-DSA-SHA2-128s (FIPS 205) 演示                    ║")
	fmt.Println("╚══════════════════════════════════════════════════════════════╝")
	fmt.Println()

	// 使用 SHA2-128s 參數集（小簽章變體）
	paramID := slhdsa.SHA2_128s

	// 步驟 1：生成密鑰對
	fmt.Println("【步驟 1】生成密鑰對")
	pk, sk, err := slhdsa.GenerateKey(rand.Reader, paramID)
	if err != nil {
		return fmt.Errorf("生成密鑰對失敗: %w", err)
	}

	pkBytes, _ := pk.MarshalBinary()
	skBytes, _ := sk.MarshalBinary()

	fmt.Printf("  參數集: %s\n", paramID)
	fmt.Printf("  公鑰大小: %d bytes\n", len(pkBytes))
	fmt.Printf("  私鑰大小: %d bytes\n", len(skBytes))
	fmt.Println()

	// 步驟 2：簽署訊息
	fmt.Println("【步驟 2】簽署訊息")
	message := []byte("Hello, Post-Quantum World! 這是 SLH-DSA 測試訊息。")
	fmt.Printf("  訊息: %s\n", string(message))
	fmt.Printf("  訊息長度: %d bytes\n", len(message))

	signature, err := slhdsa.SignRandomized(&sk, rand.Reader, slhdsa.NewMessage(message), nil)
	if err != nil {
		return fmt.Errorf("簽署失敗: %w", err)
	}

	fmt.Printf("  簽章大小: %d bytes (%.2f KB)\n", len(signature), float64(len(signature))/1024)
	fmt.Printf("  簽章 (hex, 前 32 bytes): %x\n", signature[:32])
	fmt.Println()

	// 步驟 3：驗證簽章
	fmt.Println("【步驟 3】驗證簽章")
	valid := slhdsa.Verify(&pk, slhdsa.NewMessage(message), signature, nil)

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
	tamperedValid := slhdsa.Verify(&pk, slhdsa.NewMessage(tamperedMessage), signature, nil)

	if !tamperedValid {
		fmt.Println("  ✓ 正確偵測到訊息被竄改！")
	} else {
		fmt.Println("  ✗ 未能偵測竄改！")
	}
	fmt.Println()

	// 大小摘要
	fmt.Println("【大小摘要】SLH-DSA-SHA2-128s")
	fmt.Println("┌────────────────┬────────────────┐")
	fmt.Println("│ 項目           │ 大小 (bytes)   │")
	fmt.Println("├────────────────┼────────────────┤")
	fmt.Printf("│ 公鑰           │ %14d │\n", len(pkBytes))
	fmt.Printf("│ 私鑰           │ %14d │\n", len(skBytes))
	fmt.Printf("│ 簽章           │ %14d │\n", len(signature))
	fmt.Println("└────────────────┴────────────────┘")

	fmt.Println()
	fmt.Println("💡 注意：SLH-DSA 的簽章比 ML-DSA 大很多，但金鑰很小。")
	fmt.Println("   這是因為 SLH-DSA 基於 hash functions，不需要存儲")
	fmt.Println("   複雜的 lattice 結構。")

	return nil
}

// GetSizes 返回 SLH-DSA-SHA2-128s 的各項大小
// 注意：SLH-DSA 的大小取決於參數集
// 根據 FIPS 205 規格，SHA2-128s 的大小為：
//   - 公鑰：32 bytes (n=16, 2n)
//   - 私鑰：64 bytes (n=16, 4n)
//   - 簽章：7856 bytes
func GetSizes() (publicKey, privateKey, signature int) {
	return 32, 64, 7856
}
