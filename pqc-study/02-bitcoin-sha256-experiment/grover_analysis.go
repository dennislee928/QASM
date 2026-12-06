// Package sha256exp 包含 Grover 演算法對 SHA-256 影響的理論分析
package sha256exp

import (
	"fmt"
	"math"
)

// GroverAnalysis 分析 Grover 演算法對雜湊函數的影響
type GroverAnalysis struct {
	HashName          string
	OriginalBits      int
	ClassicalSecurity int     // log₂(classical attacks)
	QuantumSecurity   float64 // log₂(quantum attacks with Grover)
}

// AnalyzeGroverImpact 計算 Grover 對各種雜湊函數的影響
func AnalyzeGroverImpact() []GroverAnalysis {
	hashes := []struct {
		name string
		bits int
	}{
		{"SHA-256", 256},
		{"SHA-384", 384},
		{"SHA-512", 512},
		{"SHA3-256", 256},
		{"RIPEMD-160", 160},
		{"MD5 (已廢棄)", 128},
	}

	results := make([]GroverAnalysis, len(hashes))
	for i, h := range hashes {
		results[i] = GroverAnalysis{
			HashName:          h.name,
			OriginalBits:      h.bits,
			ClassicalSecurity: h.bits,                          // 前像攻擊需 2^n
			QuantumSecurity:   float64(h.bits) / 2.0,           // Grover 提供平方根加速
		}
	}
	return results
}

// PrintGroverAnalysis 印出 Grover 分析結果
func PrintGroverAnalysis() {
	fmt.Println("\n╔══════════════════════════════════════════════════════════════╗")
	fmt.Println("║     Grover 演算法對 SHA-256 的理論影響分析                     ║")
	fmt.Println("╚══════════════════════════════════════════════════════════════╝")

	fmt.Println("\n【Grover 演算法簡介】")
	fmt.Println("  Grover's algorithm 是量子搜尋演算法，可以在")
	fmt.Println("  O(√N) 時間內搜尋 N 個元素的無結構資料集。")
	fmt.Println()
	fmt.Println("  對於 n-bit 的雜湊函數前像攻擊：")
	fmt.Println("  - 經典攻擊：需要 O(2^n) 次 hash 運算")
	fmt.Println("  - Grover 攻擊：需要 O(2^(n/2)) 次量子 hash oracle")
	fmt.Println()
	fmt.Println("  這是「平方根加速」，不是指數級突破！")

	fmt.Println("\n【雜湊函數安全性對比】")
	fmt.Println("┌─────────────────┬──────────┬───────────────┬───────────────┐")
	fmt.Println("│ 雜湊函數         │ 輸出位元  │ 經典安全性     │ 量子安全性     │")
	fmt.Println("│                 │          │ (前像攻擊)     │ (Grover)      │")
	fmt.Println("├─────────────────┼──────────┼───────────────┼───────────────┤")

	analyses := AnalyzeGroverImpact()
	for _, a := range analyses {
		fmt.Printf("│ %-15s │ %3d bits │ 2^%-3d ≈ %4d-bit │ 2^%-5.0f ≈ %3.0f-bit │\n",
			a.HashName,
			a.OriginalBits,
			a.ClassicalSecurity, a.ClassicalSecurity,
			a.QuantumSecurity, a.QuantumSecurity)
	}
	fmt.Println("└─────────────────┴──────────┴───────────────┴───────────────┘")

	fmt.Println("\n【SHA-256 在量子攻擊下的安全性】")
	fmt.Println()
	fmt.Printf("  SHA-256 output: 256 bits\n")
	fmt.Printf("  經典前像攻擊複雜度: 2^256\n")
	fmt.Printf("  Grover 前像攻擊複雜度: 2^128\n")
	fmt.Println()
	fmt.Println("  💡 128-bit 安全性意味著什麼？")
	fmt.Println()

	// 計算 2^128 的規模
	log2_128 := 128.0
	attempts := math.Pow(2, log2_128)

	// 假設理想量子電腦每秒 10^9 次 oracle query（非常樂觀的估計）
	quantumOraclePerSec := 1e9
	seconds := attempts / quantumOraclePerSec
	years := seconds / (365.25 * 24 * 3600)

	fmt.Printf("  2^128 ≈ %.2e\n", attempts)
	fmt.Printf("  假設量子電腦每秒 10^9 次 oracle query（極度樂觀）：\n")
	fmt.Printf("  所需時間 ≈ %.2e 秒 ≈ %.2e 年\n", seconds, years)
	fmt.Printf("  這是宇宙年齡 (1.38×10^10 年) 的 %.2e 倍\n", years/1.38e10)

	fmt.Println("\n【結論】")
	fmt.Println("  ✓ SHA-256 在 Grover 攻擊下等效約 128-bit 安全性")
	fmt.Println("  ✓ 128-bit 仍然是天文數字級別的安全性")
	fmt.Println("  ✓ 即使有大型量子電腦，SHA-256 前像攻擊仍不可行")
	fmt.Println("  ✓ 比特幣的 PoW 挖礦機制不受量子威脅")
	fmt.Println()
	fmt.Println("  ⚠️  真正的量子威脅來自 Shor 演算法對 ECDSA 的攻擊")
	fmt.Println("     但這需要尚不存在的大型容錯量子電腦")

	// 計算比特幣目標難度的參考
	fmt.Println("\n【比特幣挖礦參考】")
	fmt.Println("  比特幣 PoW 目標約 70+ leading zero bits (2024 年)")
	fmt.Printf("  這相當於找一個 2^70 ≈ %.2e 分之一的 hash\n", math.Pow(2, 70))
	fmt.Println("  全網算力約 500 EH/s = 5×10^20 H/s")
	fmt.Printf("  平均區塊時間 10 分鐘 = 600 秒\n")
	fmt.Printf("  每區塊約 5×10^20 × 600 = 3×10^23 次 hash\n")
	fmt.Println()
	fmt.Println("  Grover 對挖礦的影響：")
	fmt.Println("  - 若能用 Grover 加速挖礦，只獲得 √ 倍加速")
	fmt.Println("  - 且量子電腦執行成本遠高於 ASIC")
	fmt.Println("  - 經濟上不可行，不改變挖礦安全性")
}

// PrintQuantumComputerStatus 印出量子電腦現狀
func PrintQuantumComputerStatus() {
	fmt.Println("\n╔══════════════════════════════════════════════════════════════╗")
	fmt.Println("║            量子電腦現狀與比特幣威脅評估                        ║")
	fmt.Println("╚══════════════════════════════════════════════════════════════╝")

	fmt.Println("\n【破解 ECDSA 需要多少量子位元？】")
	fmt.Println()
	fmt.Println("  根據研究估計（包括 Google Quantum AI 2026-03 的分析）：")
	fmt.Println("  - 破解 secp256k1 ECDSA 需要約 2,000-4,000 個「邏輯」量子位元")
	fmt.Println("  - 由於量子錯誤校正需求，這對應約 500,000 個「物理」量子位元以下")
	fmt.Println("    （此為估計值，實際需求依技術發展而異）")
	fmt.Println()
	fmt.Println("  目前的量子電腦：")
	fmt.Println("  - IBM Osprey: ~1,000 物理量子位元 (2022)")
	fmt.Println("  - Google Sycamore: ~70 物理量子位元 (2019)")
	fmt.Println("  - 距離 500,000 物理量子位元仍有很長的路")
	fmt.Println()
	fmt.Println("  💡 物理量子位元 vs 邏輯量子位元：")
	fmt.Println("     - 物理量子位元有錯誤")
	fmt.Println("     - 需要多個物理量子位元做錯誤校正來得到 1 個邏輯量子位元")
	fmt.Println("     - 比例可能是 100:1 到 1000:1")

	fmt.Println("\n【時間線估計】")
	fmt.Println()
	fmt.Println("  保守估計（密碼學社群主流看法）：")
	fmt.Println("  - 10-15 年內不太可能出現威脅 ECDSA 的量子電腦")
	fmt.Println("  - 但應開始準備 post-quantum 遷移")
	fmt.Println()
	fmt.Println("  這就是為什麼：")
	fmt.Println("  - NIST 已發布 PQC 標準（FIPS 203/204/205）")
	fmt.Println("  - NSA/CISA 要求聯邦機構加速遷移")
	fmt.Println("  - 比特幣社群正在討論 post-quantum 簽章升級方案")

	fmt.Println("\n【結論】")
	fmt.Println()
	fmt.Println("  目前的情況：")
	fmt.Println("  ❌ SHA-256 沒有被攻破，也不會因量子電腦被攻破")
	fmt.Println("  ❌ ECDSA 目前沒有被攻破")
	fmt.Println("  ⚠️  ECDSA 長期有量子威脅，但不是今天")
	fmt.Println("  ✓  比特幣有時間做 post-quantum 遷移")
}
