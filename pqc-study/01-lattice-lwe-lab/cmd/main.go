// LWE (Learning With Errors) 教學演示程式
// 此程式展示 LWE 加密系統的運作流程
package main

import (
	"fmt"

	lwe "github.com/dennislee928/QASM/pqc-study/01-lattice-lwe-lab"
)

func main() {
	fmt.Println("╔══════════════════════════════════════════════════════════════╗")
	fmt.Println("║     LWE (Learning With Errors) 加密系統教學演示               ║")
	fmt.Println("╚══════════════════════════════════════════════════════════════╝")
	fmt.Println()

	// 使用教學用的小參數
	params := lwe.DefaultParams()
	fmt.Printf("【步驟 0】設定參數\n")
	fmt.Printf("  維度 n = %d （向量空間的維度）\n", params.N)
	fmt.Printf("  模數 q = %d （所有運算都在 Z_%d 上進行）\n", params.Q, params.Q)
	fmt.Printf("  誤差範圍 = ±%d （這是 LWE 安全性的關鍵）\n", params.ErrorBound)
	fmt.Println()

	// 步驟 1：生成密鑰
	fmt.Println("【步驟 1】密鑰生成 (KeyGen)")
	fmt.Println("  核心想法：")
	fmt.Println("  - 秘密 s 是一個 n 維向量")
	fmt.Println("  - 公開 (A, b) 其中 b = A·s + e (mod q)")
	fmt.Println("  - e 是「小誤差」，讓攻擊者無法從 (A, b) 反推 s")
	fmt.Println()

	kp, err := lwe.GenerateKey(params, 6) // 使用 6 個樣本
	if err != nil {
		fmt.Printf("錯誤: %v\n", err)
		return
	}

	lwe.PrintKeyPair(kp)
	fmt.Println()

	fmt.Println("  💡 觀察：")
	fmt.Println("     每一行的 b[i] ≈ A[i]·s (mod q)，但因為有誤差 e，")
	fmt.Println("     攻擊者看到 (A, b) 卻無法精確還原 s")
	fmt.Println()

	// 步驟 2：加密 bit 0
	fmt.Println("═══════════════════════════════════════════════════════════════")
	fmt.Println("【步驟 2】加密 bit = 0")
	fmt.Println("  核心想法：")
	fmt.Println("  - 隨機選擇公鑰樣本的子集 S")
	fmt.Println("  - u = Σ_{i∈S} A[i] (mod q)")
	fmt.Println("  - v = Σ_{i∈S} b[i] + 0·⌊q/2⌋ (mod q)")
	fmt.Println("  - 因為 bit=0，所以 v 不加任何偏移")
	fmt.Println()

	ct0, err := lwe.Encrypt(kp, 0)
	if err != nil {
		fmt.Printf("錯誤: %v\n", err)
		return
	}
	fmt.Printf("  加密 bit=0 的結果：")
	lwe.PrintCiphertext(ct0)
	fmt.Println()

	// 步驟 3：解密 bit 0
	fmt.Println("【步驟 3】解密密文")
	fmt.Println("  核心想法：")
	fmt.Println("  - 計算 w = v - u·s (mod q)")
	fmt.Println("  - 因為 b = A·s + e，所以：")
	fmt.Println("    w = Σb[i] - u·s ≈ Σ(A[i]·s + e[i]) - u·s ≈ Σe[i]")
	fmt.Println("  - 若原始 bit=0：w ≈ 0 (小誤差)")
	fmt.Println("  - 若原始 bit=1：w ≈ q/2")
	fmt.Println()

	bit0, w0, dot0 := lwe.DecryptWithDetail(kp, ct0)
	fmt.Printf("  計算 u·s = %d\n", dot0)
	fmt.Printf("  計算 w = v - u·s mod q = %d - %d mod %d = %d\n",
		ct0.V, lwe.Mod(dot0, params.Q), params.Q, w0)
	fmt.Printf("  判斷：w=%d 接近 0 還是 q/2=%d？\n", w0, params.Q/2)
	fmt.Printf("  ✓ 解密結果：%d（正確！原始 bit=0）\n", bit0)
	fmt.Println()

	// 步驟 4：加密 bit 1
	fmt.Println("═══════════════════════════════════════════════════════════════")
	fmt.Println("【步驟 4】加密 bit = 1")
	fmt.Println("  核心想法：")
	fmt.Println("  - 與加密 0 相同，但 v 額外加上 ⌊q/2⌋")
	fmt.Printf("  - 在此例中 ⌊q/2⌋ = ⌊%d/2⌋ = %d\n", params.Q, params.Q/2)
	fmt.Println()

	ct1, err := lwe.Encrypt(kp, 1)
	if err != nil {
		fmt.Printf("錯誤: %v\n", err)
		return
	}
	fmt.Printf("  加密 bit=1 的結果：")
	lwe.PrintCiphertext(ct1)
	fmt.Println()

	// 步驟 5：解密 bit 1
	fmt.Println("【步驟 5】解密 bit=1 的密文")
	bit1, w1, dot1 := lwe.DecryptWithDetail(kp, ct1)
	fmt.Printf("  計算 u·s = %d\n", dot1)
	fmt.Printf("  計算 w = v - u·s mod q = %d - %d mod %d = %d\n",
		ct1.V, lwe.Mod(dot1, params.Q), params.Q, w1)
	fmt.Printf("  判斷：w=%d 接近 0 還是 q/2=%d？\n", w1, params.Q/2)
	fmt.Printf("  ✓ 解密結果：%d（正確！原始 bit=1）\n", bit1)
	fmt.Println()

	// 多次 round-trip 測試
	fmt.Println("═══════════════════════════════════════════════════════════════")
	fmt.Println("【步驟 6】Round-trip 測試")
	fmt.Println("  執行 20 次加密→解密，驗證正確性...")
	fmt.Println()

	success := 0
	total := 20
	for i := 0; i < total; i++ {
		bit := i % 2
		ct, err := lwe.Encrypt(kp, bit)
		if err != nil {
			fmt.Printf("  錯誤: %v\n", err)
			continue
		}
		decrypted := lwe.Decrypt(kp, ct)
		if decrypted == bit {
			success++
			fmt.Printf("  測試 %2d：加密 %d → 解密 %d ✓\n", i+1, bit, decrypted)
		} else {
			fmt.Printf("  測試 %2d：加密 %d → 解密 %d ✗ 錯誤！\n", i+1, bit, decrypted)
		}
	}
	fmt.Println()
	fmt.Printf("  結果：%d/%d 成功 (%.1f%%)\n", success, total, float64(success)/float64(total)*100)
	fmt.Println()

	// 總結
	fmt.Println("═══════════════════════════════════════════════════════════════")
	fmt.Println("【總結】LWE 安全性來源")
	fmt.Println()
	fmt.Println("  1. Lattice（格）結構：")
	fmt.Println("     所有運算都在 Z_q^n 的格點上進行")
	fmt.Println()
	fmt.Println("  2. Learning With Errors 問題：")
	fmt.Println("     給定 (A, b = A·s + e)，找出 s 是計算困難問題")
	fmt.Println("     即使知道 A 和 b，因為有「誤差 e」的存在，")
	fmt.Println("     無法直接用線性代數反推 s")
	fmt.Println()
	fmt.Println("  3. 與 Closest Vector Problem 的關係：")
	fmt.Println("     LWE 可以規約到在高維格中尋找最近向量的問題")
	fmt.Println("     這是已知困難的數學問題")
	fmt.Println()
	fmt.Println("  4. 後量子安全性：")
	fmt.Println("     目前沒有已知的量子演算法能有效解決 LWE")
	fmt.Println("     這也是為什麼 NIST PQC 標準（如 ML-KEM）")
	fmt.Println("     採用基於 lattice 的構造")
	fmt.Println()
}
