// Package sha256exp 實驗 SHA-256 的暴力破解成本
package sha256exp

import (
	"crypto/sha256"
	"encoding/binary"
	"encoding/csv"
	"fmt"
	"math"
	"os"
	"time"
)

// BruteForceResult 記錄單一實驗的結果
type BruteForceResult struct {
	LeadingZeroBits int           // 目標的 leading zero bits 數量
	Attempts        int64         // 嘗試次數
	Duration        time.Duration // 花費時間
	FoundHash       string        // 找到的 hash（hex）
	FoundNonce      uint64        // 找到的 nonce
}

// CountLeadingZeroBits 計算 hash 開頭有多少個 0 bits
func CountLeadingZeroBits(hash [32]byte) int {
	count := 0
	for _, b := range hash {
		if b == 0 {
			count += 8
		} else {
			// 計算這個 byte 的 leading zeros
			for i := 7; i >= 0; i-- {
				if (b>>i)&1 == 0 {
					count++
				} else {
					return count
				}
			}
		}
	}
	return count
}

// FindPartialPreimage 尋找有指定數量 leading zero bits 的 hash
// prefix 是固定的前綴字串，透過改變 nonce 來尋找
func FindPartialPreimage(prefix string, targetZeroBits int) BruteForceResult {
	start := time.Now()
	var attempts int64 = 0

	// 準備 buffer：prefix + nonce (8 bytes)
	prefixBytes := []byte(prefix)
	buffer := make([]byte, len(prefixBytes)+8)
	copy(buffer, prefixBytes)

	var nonce uint64 = 0
	for {
		binary.LittleEndian.PutUint64(buffer[len(prefixBytes):], nonce)
		hash := sha256.Sum256(buffer)
		attempts++

		if CountLeadingZeroBits(hash) >= targetZeroBits {
			return BruteForceResult{
				LeadingZeroBits: targetZeroBits,
				Attempts:        attempts,
				Duration:        time.Since(start),
				FoundHash:       fmt.Sprintf("%x", hash),
				FoundNonce:      nonce,
			}
		}

		nonce++
	}
}

// RunExperiment 執行一系列實驗，從 1 到 maxBits 個 leading zeros
// 每個級別執行 trials 次取平均
func RunExperiment(maxBits int, trials int) []ExperimentSummary {
	results := make([]ExperimentSummary, 0, maxBits)

	for bits := 1; bits <= maxBits; bits++ {
		fmt.Printf("測試 %d leading zero bits (%d 次試驗)...\n", bits, trials)

		var totalAttempts int64 = 0
		var totalDuration time.Duration = 0

		for t := 0; t < trials; t++ {
			prefix := fmt.Sprintf("test-prefix-%d-%d-", bits, t)
			result := FindPartialPreimage(prefix, bits)
			totalAttempts += result.Attempts
			totalDuration += result.Duration
		}

		avgAttempts := float64(totalAttempts) / float64(trials)
		avgDuration := totalDuration / time.Duration(trials)
		theoreticalAttempts := math.Pow(2, float64(bits))

		summary := ExperimentSummary{
			LeadingZeroBits:     bits,
			AvgAttempts:         avgAttempts,
			AvgDuration:         avgDuration,
			TheoreticalAttempts: theoreticalAttempts,
			Ratio:               avgAttempts / theoreticalAttempts,
		}

		results = append(results, summary)
		fmt.Printf("  完成：平均 %.1f 次嘗試，理論 %.0f 次，比率 %.3f\n",
			avgAttempts, theoreticalAttempts, summary.Ratio)
	}

	return results
}

// ExperimentSummary 實驗摘要
type ExperimentSummary struct {
	LeadingZeroBits     int
	AvgAttempts         float64
	AvgDuration         time.Duration
	TheoreticalAttempts float64
	Ratio               float64 // 實際 / 理論
}

// ExportCSV 將結果輸出為 CSV
func ExportCSV(results []ExperimentSummary, filename string) error {
	file, err := os.Create(filename)
	if err != nil {
		return err
	}
	defer file.Close()

	writer := csv.NewWriter(file)
	defer writer.Flush()

	// Header
	writer.Write([]string{
		"leading_zero_bits",
		"avg_attempts",
		"theoretical_attempts",
		"ratio",
		"avg_duration_ms",
	})

	for _, r := range results {
		writer.Write([]string{
			fmt.Sprintf("%d", r.LeadingZeroBits),
			fmt.Sprintf("%.1f", r.AvgAttempts),
			fmt.Sprintf("%.0f", r.TheoreticalAttempts),
			fmt.Sprintf("%.4f", r.Ratio),
			fmt.Sprintf("%.3f", float64(r.AvgDuration.Microseconds())/1000.0),
		})
	}

	return nil
}

// LeastSquaresFit 對 log2(attempts) vs bits 做最小平方擬合
// 返回 slope 和 intercept：log2(attempts) ≈ slope * bits + intercept
func LeastSquaresFit(results []ExperimentSummary) (slope, intercept float64) {
	n := float64(len(results))
	var sumX, sumY, sumXY, sumX2 float64

	for _, r := range results {
		x := float64(r.LeadingZeroBits)
		y := math.Log2(r.AvgAttempts)
		sumX += x
		sumY += y
		sumXY += x * y
		sumX2 += x * x
	}

	slope = (n*sumXY - sumX*sumY) / (n*sumX2 - sumX*sumX)
	intercept = (sumY - slope*sumX) / n
	return
}

// ExtrapolateToFullPreimage 外推到完整前像攻擊所需的嘗試次數
func ExtrapolateToFullPreimage(slope, intercept float64) ExtrapolationResult {
	// SHA-256：256 bits
	sha256Bits := 256
	sha256Log2Attempts := slope*float64(sha256Bits) + intercept
	sha256Attempts := math.Pow(2, sha256Log2Attempts)

	// RIPEMD-160（比特幣地址用）：160 bits
	ripemd160Bits := 160
	ripemd160Log2Attempts := slope*float64(ripemd160Bits) + intercept
	ripemd160Attempts := math.Pow(2, ripemd160Log2Attempts)

	// secp256k1 私鑰空間：256 bits（但只用 ~128 bits 有效安全性 for ECDLP）
	// 這裡我們保守用 256
	ecdsaBits := 256
	ecdsaLog2Attempts := slope*float64(ecdsaBits) + intercept
	ecdsaAttempts := math.Pow(2, ecdsaLog2Attempts)

	return ExtrapolationResult{
		Slope:              slope,
		Intercept:          intercept,
		SHA256Bits:         sha256Bits,
		SHA256Log2Attempts: sha256Log2Attempts,
		SHA256Attempts:     sha256Attempts,
		RIPEMD160Bits:         ripemd160Bits,
		RIPEMD160Log2Attempts: ripemd160Log2Attempts,
		RIPEMD160Attempts:     ripemd160Attempts,
		ECDSABits:          ecdsaBits,
		ECDSALog2Attempts:  ecdsaLog2Attempts,
		ECDSAAttempts:      ecdsaAttempts,
	}
}

// ExtrapolationResult 外推結果
type ExtrapolationResult struct {
	Slope, Intercept float64

	SHA256Bits         int
	SHA256Log2Attempts float64
	SHA256Attempts     float64

	RIPEMD160Bits         int
	RIPEMD160Log2Attempts float64
	RIPEMD160Attempts     float64

	ECDSABits         int
	ECDSALog2Attempts float64
	ECDSAAttempts     float64
}

// PrintExtrapolation 印出外推結果
func PrintExtrapolation(r ExtrapolationResult) {
	fmt.Println("\n╔══════════════════════════════════════════════════════════════╗")
	fmt.Println("║          成本外推：為什麼 Brute-Force 不可行                   ║")
	fmt.Println("╚══════════════════════════════════════════════════════════════╝")

	fmt.Printf("\n線性擬合結果：log₂(嘗試次數) ≈ %.4f × bits + %.4f\n", r.Slope, r.Intercept)
	fmt.Printf("（理論上 slope 應接近 1.0，因為每增加 1 bit 成本翻倍）\n")

	fmt.Println("\n外推到完整攻擊：")
	fmt.Println("─────────────────────────────────────────────────────")

	fmt.Printf("\n【SHA-256 前像攻擊】\n")
	fmt.Printf("  目標：找到 input 使得 SHA256(input) = target_hash\n")
	fmt.Printf("  bits = %d\n", r.SHA256Bits)
	fmt.Printf("  估計 log₂(嘗試次數) ≈ %.1f\n", r.SHA256Log2Attempts)
	fmt.Printf("  估計嘗試次數 ≈ 2^%.0f\n", r.SHA256Log2Attempts)
	printAstronomicalScale(r.SHA256Log2Attempts)

	fmt.Printf("\n【RIPEMD-160 前像攻擊】（比特幣地址）\n")
	fmt.Printf("  目標：找到某個值使得 RIPEMD160(SHA256(x)) = address\n")
	fmt.Printf("  bits = %d\n", r.RIPEMD160Bits)
	fmt.Printf("  估計 log₂(嘗試次數) ≈ %.1f\n", r.RIPEMD160Log2Attempts)
	fmt.Printf("  估計嘗試次數 ≈ 2^%.0f\n", r.RIPEMD160Log2Attempts)
	printAstronomicalScale(r.RIPEMD160Log2Attempts)

	fmt.Printf("\n【ECDSA 私鑰空間】\n")
	fmt.Printf("  注意：這裡的「brute-force」不同於實際的 ECDLP\n")
	fmt.Printf("  bits = %d\n", r.ECDSABits)
	fmt.Printf("  估計 log₂(嘗試次數) ≈ %.1f\n", r.ECDSALog2Attempts)
	printAstronomicalScale(r.ECDSALog2Attempts)
}

func printAstronomicalScale(log2 float64) {
	attempts := math.Pow(2, log2)

	// 假設每秒 10^12 次 hash（1 TH/s，高階 ASIC 礦機）
	hashesPerSecond := 1e12
	seconds := attempts / hashesPerSecond
	years := seconds / (365.25 * 24 * 3600)

	fmt.Printf("\n  天文數字對比：\n")
	if years > 1e100 {
		fmt.Printf("    - 以 1 TH/s (10^12 hash/s) 計算：超過 10^%.0f 年\n", math.Log10(years))
	} else if years > 1e20 {
		fmt.Printf("    - 以 1 TH/s (10^12 hash/s) 計算：約 %.1e 年\n", years)
	} else {
		fmt.Printf("    - 以 1 TH/s (10^12 hash/s) 計算：約 %.0f 年\n", years)
	}

	// 宇宙年齡約 138 億年 = 1.38 × 10^10 年
	universeAge := 1.38e10
	if years > universeAge {
		fmt.Printf("    - 這是宇宙年齡的 %.1e 倍\n", years/universeAge)
	}

	// 全球比特幣算力約 500 EH/s = 5 × 10^20 H/s (2024 年估計)
	globalHashRate := 5e20
	yearsWithGlobal := attempts / globalHashRate / (365.25 * 24 * 3600)
	if yearsWithGlobal > 1e10 {
		fmt.Printf("    - 即使用全球比特幣算力 (500 EH/s)：仍需 %.1e 年\n", yearsWithGlobal)
	}
}
