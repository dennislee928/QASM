// NSA CNSA 2.0 PQC 協定演示
// FIPS 203 (ML-KEM), FIPS 204 (ML-DSA), FIPS 205 (SLH-DSA)
package main

import (
	"fmt"
	"os"

	"github.com/dennislee928/QASM/pqc-study/03-nsa-cnsa2-pqc/mlkem"
	"github.com/dennislee928/QASM/pqc-study/03-nsa-cnsa2-pqc/mldsa"
	"github.com/dennislee928/QASM/pqc-study/03-nsa-cnsa2-pqc/slhdsa"
)

func main() {
	fmt.Println("╔══════════════════════════════════════════════════════════════╗")
	fmt.Println("║          NSA CNSA 2.0 後量子密碼學協定演示                     ║")
	fmt.Println("║          FIPS 203 / FIPS 204 / FIPS 205                       ║")
	fmt.Println("╚══════════════════════════════════════════════════════════════╝")
	fmt.Println()

	printCNSA2Overview()
	fmt.Println()

	// 執行各協定演示
	fmt.Println("═══════════════════════════════════════════════════════════════")
	fmt.Println()
	if err := mlkem.Demo(); err != nil {
		fmt.Fprintf(os.Stderr, "ML-KEM 演示失敗: %v\n", err)
		os.Exit(1)
	}
	fmt.Println()

	fmt.Println("═══════════════════════════════════════════════════════════════")
	fmt.Println()
	if err := mldsa.Demo(); err != nil {
		fmt.Fprintf(os.Stderr, "ML-DSA 演示失敗: %v\n", err)
		os.Exit(1)
	}
	fmt.Println()

	fmt.Println("═══════════════════════════════════════════════════════════════")
	fmt.Println()
	if err := slhdsa.Demo(); err != nil {
		fmt.Fprintf(os.Stderr, "SLH-DSA 演示失敗: %v\n", err)
		os.Exit(1)
	}
	fmt.Println()

	// 大小比較總表
	printComparisonTable()

	// CNSA 2.0 遷移建議
	printMigrationGuidance()
}

func printCNSA2Overview() {
	fmt.Println("【NSA CNSA 2.0 與 NIST PQC 標準對應】")
	fmt.Println()
	fmt.Println("┌─────────────────────────────────────────────────────────────────┐")
	fmt.Println("│ NIST 標準    │ 原名              │ 用途         │ 數學基礎      │")
	fmt.Println("├─────────────────────────────────────────────────────────────────┤")
	fmt.Println("│ FIPS 203     │ CRYSTALS-Kyber    │ 金鑰封裝 KEM │ Module-LWE   │")
	fmt.Println("│ ML-KEM       │                   │              │ (Lattice)    │")
	fmt.Println("├─────────────────────────────────────────────────────────────────┤")
	fmt.Println("│ FIPS 204     │ CRYSTALS-Dilithium│ 數位簽章     │ Module-LWE   │")
	fmt.Println("│ ML-DSA       │                   │ (主要)       │ (Lattice)    │")
	fmt.Println("├─────────────────────────────────────────────────────────────────┤")
	fmt.Println("│ FIPS 205     │ SPHINCS+          │ 數位簽章     │ Hash-based   │")
	fmt.Println("│ SLH-DSA      │                   │ (備援)       │              │")
	fmt.Println("└─────────────────────────────────────────────────────────────────┘")
	fmt.Println()
	fmt.Println("💡 關鍵概念：")
	fmt.Println("   - ML-KEM 和 ML-DSA 都基於 lattice 問題")
	fmt.Println("   - SLH-DSA 基於 hash functions，提供不同數學基礎的備援")
	fmt.Println("   - 若 lattice 問題有弱點，仍可用 SLH-DSA 作為簽章方案")
}

func printComparisonTable() {
	fmt.Println("═══════════════════════════════════════════════════════════════")
	fmt.Println()
	fmt.Println("【三協定大小比較】")
	fmt.Println()

	mlkemPK, mlkemSK, mlkemCT, mlkemSS := mlkem.GetSizes()
	mldsaPK, mldsaSK, mldsaSig := mldsa.GetSizes()
	slhdsaPK, slhdsaSK, slhdsaSig := slhdsa.GetSizes()

	fmt.Println("┌─────────────────┬────────────┬────────────┬────────────┬────────────┐")
	fmt.Println("│ 協定            │ 公鑰       │ 私鑰       │ 密文/簽章  │ 備註       │")
	fmt.Println("│                 │ (bytes)    │ (bytes)    │ (bytes)    │            │")
	fmt.Println("├─────────────────┼────────────┼────────────┼────────────┼────────────┤")
	fmt.Printf("│ ML-KEM-768      │ %10d │ %10d │ %10d │ KEM        │\n",
		mlkemPK, mlkemSK, mlkemCT)
	fmt.Printf("│ (共享秘密大小)  │            │            │ (%8d) │            │\n",
		mlkemSS)
	fmt.Println("├─────────────────┼────────────┼────────────┼────────────┼────────────┤")
	fmt.Printf("│ ML-DSA-65       │ %10d │ %10d │ %10d │ 簽章(主要) │\n",
		mldsaPK, mldsaSK, mldsaSig)
	fmt.Println("├─────────────────┼────────────┼────────────┼────────────┼────────────┤")
	fmt.Printf("│ SLH-DSA-128s    │ %10d │ %10d │ %10d │ 簽章(備援) │\n",
		slhdsaPK, slhdsaSK, slhdsaSig)
	fmt.Println("└─────────────────┴────────────┴────────────┴────────────┴────────────┘")

	fmt.Println()
	fmt.Println("💡 比較觀察：")
	fmt.Println("   - ML-KEM/ML-DSA：金鑰和簽章都在 KB 級")
	fmt.Println("   - SLH-DSA：金鑰非常小（bytes），但簽章很大（KB 級）")
	fmt.Println("   - 傳統 RSA-3072：公鑰 384 B，簽章 384 B")
	fmt.Println("   - 傳統 ECDSA P-256：公鑰 65 B，簽章 64 B")
	fmt.Println()
	fmt.Println("   PQC 的金鑰和簽章明顯比傳統方案大，")
	fmt.Println("   這是量子安全的「代價」，但對現代網路仍可接受。")
}

func printMigrationGuidance() {
	fmt.Println()
	fmt.Println("═══════════════════════════════════════════════════════════════")
	fmt.Println()
	fmt.Println("【CNSA 2.0 遷移指引】")
	fmt.Println()
	fmt.Println("┌─────────────────────────────────────────────────────────────────┐")
	fmt.Println("│ 用途                   │ 傳統方案      │ CNSA 2.0 方案          │")
	fmt.Println("├─────────────────────────────────────────────────────────────────┤")
	fmt.Println("│ 金鑰交換/封裝          │ RSA, ECDH     │ ML-KEM                 │")
	fmt.Println("│ 數位簽章 (一般)        │ RSA, ECDSA    │ ML-DSA                 │")
	fmt.Println("│ 數位簽章 (備援)        │ -             │ SLH-DSA                │")
	fmt.Println("│ 憑證 (TLS/PKI)        │ RSA, ECDSA    │ ML-DSA (或 SLH-DSA)    │")
	fmt.Println("└─────────────────────────────────────────────────────────────────┘")
	fmt.Println()
	fmt.Println("時間線：")
	fmt.Println("  - 2025 年：開始採用 PQC 演算法")
	fmt.Println("  - 2030 年：金鑰建立全面遷移完成")
	fmt.Println("  - 2033 年：數位簽章全面遷移完成")
	fmt.Println()
	fmt.Println("混合模式建議：")
	fmt.Println("  - 過渡期可使用混合模式（如 ECDH + ML-KEM）")
	fmt.Println("  - 確保即使 PQC 有問題，傳統方案仍提供保護")
	fmt.Println("  - 完全遷移後可移除傳統方案")
}
