// SHA-256 暴力破解成本實驗
// 此程式實測 partial preimage 的難度，證明 brute-force 不可行
package main

import (
	"flag"
	"fmt"
	"os"

	sha256exp "github.com/dennislee928/QASM/pqc-study/02-bitcoin-sha256-experiment"
)

func main() {
	maxBits := flag.Int("max-bits", 20, "測試的最大 leading zero bits 數（CI 環境建議 ≤20）")
	trials := flag.Int("trials", 3, "每個級別的試驗次數")
	csvOut := flag.String("csv", "", "輸出 CSV 檔案路徑（選填）")
	groverOnly := flag.Bool("grover-only", false, "只執行 Grover 理論分析")
	flag.Parse()

	fmt.Println("╔══════════════════════════════════════════════════════════════╗")
	fmt.Println("║   SHA-256 暴力破解成本實驗：證明 Brute-Force 不可行           ║")
	fmt.Println("╚══════════════════════════════════════════════════════════════╝")
	fmt.Println()

	if *groverOnly {
		sha256exp.PrintGroverAnalysis()
		sha256exp.PrintQuantumComputerStatus()
		return
	}

	fmt.Println("【實驗 A】SHA-256 Partial Preimage 難度測試")
	fmt.Println()
	fmt.Println("  目標：找到一個輸入，使其 SHA-256 hash 有 n 個 leading zero bits")
	fmt.Println("  這模擬了比特幣挖礦的「工作量證明」機制")
	fmt.Println()
	fmt.Printf("  測試範圍：1 到 %d 個 leading zero bits\n", *maxBits)
	fmt.Printf("  每個級別執行 %d 次試驗取平均\n", *trials)
	fmt.Println()
	fmt.Println("─────────────────────────────────────────────────────")

	results := sha256exp.RunExperiment(*maxBits, *trials)

	// 輸出結果表格
	fmt.Println("\n【實驗結果】")
	fmt.Println("┌───────────────┬───────────────┬───────────────┬──────────┬──────────────┐")
	fmt.Println("│ Leading Zeros │ 平均嘗試次數   │ 理論值 (2^n)   │ 比率     │ 平均耗時      │")
	fmt.Println("├───────────────┼───────────────┼───────────────┼──────────┼──────────────┤")
	for _, r := range results {
		fmt.Printf("│ %13d │ %13.1f │ %13.0f │ %8.4f │ %12v │\n",
			r.LeadingZeroBits,
			r.AvgAttempts,
			r.TheoreticalAttempts,
			r.Ratio,
			r.AvgDuration)
	}
	fmt.Println("└───────────────┴───────────────┴───────────────┴──────────┴──────────────┘")

	// 最小平方擬合
	slope, intercept := sha256exp.LeastSquaresFit(results)
	fmt.Printf("\n【最小平方擬合】\n")
	fmt.Printf("  log₂(嘗試次數) ≈ %.4f × bits + %.4f\n", slope, intercept)
	fmt.Printf("  理論 slope = 1.0（每增加 1 bit，成本翻倍）\n")
	fmt.Printf("  實測 slope ≈ %.2f（符合指數成長）\n", slope)

	// 外推到完整攻擊
	extrapolation := sha256exp.ExtrapolateToFullPreimage(slope, intercept)
	sha256exp.PrintExtrapolation(extrapolation)

	// 輸出 CSV
	if *csvOut != "" {
		if err := sha256exp.ExportCSV(results, *csvOut); err != nil {
			fmt.Fprintf(os.Stderr, "寫入 CSV 失敗: %v\n", err)
		} else {
			fmt.Printf("\n結果已輸出到 %s\n", *csvOut)
		}
	}

	// Grover 分析
	sha256exp.PrintGroverAnalysis()
	sha256exp.PrintQuantumComputerStatus()

	fmt.Println("\n╔══════════════════════════════════════════════════════════════╗")
	fmt.Println("║                      實驗結論                                 ║")
	fmt.Println("╚══════════════════════════════════════════════════════════════╝")
	fmt.Println()
	fmt.Println("  1. ✓ 實測確認：SHA-256 partial preimage 成本呈指數成長")
	fmt.Println("  2. ✓ 外推證明：完整 256-bit 前像攻擊在物理上不可能")
	fmt.Println("  3. ✓ Grover 分析：即使量子電腦只獲得平方根加速")
	fmt.Println("  4. ✓ 128-bit 等效安全性仍超過任何實務攻擊能力")
	fmt.Println()
	fmt.Println("  → SHA-256 沒有被攻破，也不會因為量子電腦被攻破")
	fmt.Println("  → 比特幣的真正量子威脅來自 Shor 對 ECDSA 的攻擊")
	fmt.Println("  → 但這需要尚不存在的大型容錯量子電腦")
}
