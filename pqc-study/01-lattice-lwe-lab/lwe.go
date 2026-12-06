// Package lwe 實作教學用的 toy LWE (Learning With Errors) 加密系統
// 此實作僅供學習用途，參數設定為易於理解而非實際安全
package lwe

import (
	"crypto/rand"
	"fmt"
	"io"
	"math/big"
)

// Params 定義 LWE 系統的參數
type Params struct {
	N int   // 向量維度（lattice dimension）
	Q int64 // 模數（modulus）
	// error 分布的範圍：誤差 e 在 [-ErrorBound, ErrorBound] 之間
	ErrorBound int64
}

// DefaultParams 返回教學用的小參數
// 這些參數是為了易於理解，不適合實際使用
func DefaultParams() Params {
	return Params{
		N:          4,   // 4 維向量，方便手動驗算
		Q:          97,  // 小質數，運算結果易於觀察
		ErrorBound: 2,   // 誤差範圍 [-2, 2]
	}
}

// SecretKey 是 LWE 的私鑰，一個在 Z_q 上的 n 維向量
type SecretKey struct {
	S []int64 // 秘密向量 s ∈ Z_q^n
}

// PublicKey 是 LWE 的公鑰，包含矩陣 A 和向量 b
type PublicKey struct {
	A [][]int64 // m × n 的矩陣 A，每一行是一個樣本
	B []int64   // m 維向量 b = A·s + e (mod q)
}

// KeyPair 包含公私鑰對
type KeyPair struct {
	Params Params
	SK     SecretKey
	PK     PublicKey
}

// Ciphertext 是加密後的密文
type Ciphertext struct {
	U []int64 // 向量 u = Σ(選中的 A 行) mod q
	V int64   // 純量 v = Σ(選中的 b 元素) + ⌊q/2⌋·m mod q
}

// Mod 計算正確的模運算（確保結果非負）
// 此函數已 export 供教學演示用
func Mod(a, q int64) int64 {
	r := a % q
	if r < 0 {
		r += q
	}
	return r
}

// mod 是 Mod 的內部別名
func mod(a, q int64) int64 {
	return Mod(a, q)
}

// randIntWith 生成 [0, max) 範圍內的隨機整數，使用指定的 io.Reader
func randIntWith(r io.Reader, max int64) (int64, error) {
	n, err := rand.Int(r, big.NewInt(max))
	if err != nil {
		return 0, err
	}
	return n.Int64(), nil
}

// randInt 生成 [0, max) 範圍內的隨機整數（使用 crypto/rand）
func randInt(max int64) (int64, error) {
	return randIntWith(rand.Reader, max)
}

// randErrorWith 生成 [-bound, bound] 範圍內的隨機誤差，使用指定的 io.Reader
func randErrorWith(r io.Reader, bound int64) (int64, error) {
	n, err := randIntWith(r, 2*bound+1)
	if err != nil {
		return 0, err
	}
	return n - bound, nil
}

// randError 生成 [-bound, bound] 範圍內的隨機誤差（使用 crypto/rand）
func randError(bound int64) (int64, error) {
	return randErrorWith(rand.Reader, bound)
}

// GenerateKeyWith 生成 LWE 密鑰對，使用指定的 io.Reader 作為亂源
// 步驟：
// 1. 隨機選擇秘密向量 s ∈ Z_q^n
// 2. 隨機生成矩陣 A ∈ Z_q^{m×n}
// 3. 計算 b = A·s + e (mod q)，其中 e 是小誤差向量
func GenerateKeyWith(r io.Reader, p Params, numSamples int) (*KeyPair, error) {
	if numSamples < 1 {
		numSamples = p.N * 2 // 預設樣本數
	}

	// 步驟 1：生成秘密向量 s
	s := make([]int64, p.N)
	for i := 0; i < p.N; i++ {
		val, err := randIntWith(r, p.Q)
		if err != nil {
			return nil, fmt.Errorf("生成秘密向量失敗: %w", err)
		}
		s[i] = val
	}

	// 步驟 2：生成隨機矩陣 A
	A := make([][]int64, numSamples)
	for i := 0; i < numSamples; i++ {
		A[i] = make([]int64, p.N)
		for j := 0; j < p.N; j++ {
			val, err := randIntWith(r, p.Q)
			if err != nil {
				return nil, fmt.Errorf("生成矩陣 A 失敗: %w", err)
			}
			A[i][j] = val
		}
	}

	// 步驟 3：計算 b = A·s + e (mod q)
	b := make([]int64, numSamples)
	for i := 0; i < numSamples; i++ {
		// 計算內積 A[i] · s
		var dot int64
		for j := 0; j < p.N; j++ {
			dot += A[i][j] * s[j]
		}
		// 加上小誤差 e
		e, err := randErrorWith(r, p.ErrorBound)
		if err != nil {
			return nil, fmt.Errorf("生成誤差失敗: %w", err)
		}
		b[i] = mod(dot+e, p.Q)
	}

	return &KeyPair{
		Params: p,
		SK:     SecretKey{S: s},
		PK:     PublicKey{A: A, B: b},
	}, nil
}

// GenerateKey 生成 LWE 密鑰對（使用 crypto/rand）
// 步驟：
// 1. 隨機選擇秘密向量 s ∈ Z_q^n
// 2. 隨機生成矩陣 A ∈ Z_q^{m×n}
// 3. 計算 b = A·s + e (mod q)，其中 e 是小誤差向量
func GenerateKey(p Params, numSamples int) (*KeyPair, error) {
	return GenerateKeyWith(rand.Reader, p, numSamples)
}

// EncryptWith 加密單一個 bit (0 或 1)，使用指定的 io.Reader 作為亂源
// 步驟：
// 1. 隨機選擇公鑰樣本的子集 S
// 2. 計算 u = Σ_{i∈S} A[i] (mod q)
// 3. 計算 v = Σ_{i∈S} b[i] + m·⌊q/2⌋ (mod q)
//
//	其中 m 是要加密的 bit
func EncryptWith(r io.Reader, kp *KeyPair, bit int) (*Ciphertext, error) {
	if bit != 0 && bit != 1 {
		return nil, fmt.Errorf("只能加密 0 或 1，收到 %d", bit)
	}

	p := kp.Params
	pk := kp.PK
	m := len(pk.B) // 樣本數量

	// 隨機選擇樣本子集（每個樣本有 50% 機率被選中）
	selected := make([]bool, m)
	count := 0
	for i := 0; i < m; i++ {
		rv, err := randIntWith(r, 2)
		if err != nil {
			return nil, err
		}
		selected[i] = rv == 1
		if selected[i] {
			count++
		}
	}

	// 確保至少選中一個樣本
	if count == 0 {
		selected[0] = true
	}

	// 計算 u = Σ_{i∈S} A[i] (mod q)
	u := make([]int64, p.N)
	for i := 0; i < m; i++ {
		if selected[i] {
			for j := 0; j < p.N; j++ {
				u[j] = mod(u[j]+pk.A[i][j], p.Q)
			}
		}
	}

	// 計算 v = Σ_{i∈S} b[i] + bit·⌊q/2⌋ (mod q)
	var v int64
	for i := 0; i < m; i++ {
		if selected[i] {
			v = mod(v+pk.B[i], p.Q)
		}
	}
	// 如果 bit = 1，加上 q/2（這是關鍵的編碼步驟）
	if bit == 1 {
		v = mod(v+p.Q/2, p.Q)
	}

	return &Ciphertext{U: u, V: v}, nil
}

// Encrypt 加密單一個 bit (0 或 1)（使用 crypto/rand）
// 步驟：
// 1. 隨機選擇公鑰樣本的子集 S
// 2. 計算 u = Σ_{i∈S} A[i] (mod q)
// 3. 計算 v = Σ_{i∈S} b[i] + m·⌊q/2⌋ (mod q)
//
//	其中 m 是要加密的 bit
func Encrypt(kp *KeyPair, bit int) (*Ciphertext, error) {
	return EncryptWith(rand.Reader, kp, bit)
}

// Decrypt 解密密文還原 bit
// 步驟：
// 1. 計算 w = v - u·s (mod q)
// 2. 判斷 w 更接近 0 還是 q/2
//   - 若接近 0：返回 0
//   - 若接近 q/2：返回 1
func Decrypt(kp *KeyPair, ct *Ciphertext) int {
	p := kp.Params
	sk := kp.SK

	// 計算 u·s
	var dot int64
	for i := 0; i < p.N; i++ {
		dot += ct.U[i] * sk.S[i]
	}

	// w = v - u·s (mod q)
	w := mod(ct.V-dot, p.Q)

	// 判斷 w 更接近 0 還是 q/2
	// 若 w ∈ [0, q/4] ∪ [3q/4, q)，則原始 bit 是 0
	// 若 w ∈ [q/4, 3q/4]，則原始 bit 是 1
	threshold := p.Q / 4
	if w <= threshold || w >= p.Q-threshold {
		return 0
	}
	return 1
}

// DecryptWithDetail 解密並返回詳細的中間計算結果（供教學演示用）
func DecryptWithDetail(kp *KeyPair, ct *Ciphertext) (bit int, w int64, dot int64) {
	p := kp.Params
	sk := kp.SK

	for i := 0; i < p.N; i++ {
		dot += ct.U[i] * sk.S[i]
	}

	w = mod(ct.V-dot, p.Q)

	threshold := p.Q / 4
	if w <= threshold || w >= p.Q-threshold {
		bit = 0
	} else {
		bit = 1
	}
	return
}

// PrintKeyPair 印出密鑰對的詳細資訊（供教學演示用）
func PrintKeyPair(kp *KeyPair) {
	fmt.Printf("=== LWE 密鑰對 ===\n")
	fmt.Printf("參數: n=%d, q=%d, 誤差範圍=±%d\n", kp.Params.N, kp.Params.Q, kp.Params.ErrorBound)
	fmt.Printf("\n私鑰 s = %v\n", kp.SK.S)
	fmt.Printf("\n公鑰矩陣 A 和向量 b:\n")
	for i := 0; i < len(kp.PK.A); i++ {
		fmt.Printf("  A[%d] = %v, b[%d] = %d\n", i, kp.PK.A[i], i, kp.PK.B[i])
	}
}

// PrintCiphertext 印出密文詳細資訊（供教學演示用）
func PrintCiphertext(ct *Ciphertext) {
	fmt.Printf("密文: u = %v, v = %d\n", ct.U, ct.V)
}
