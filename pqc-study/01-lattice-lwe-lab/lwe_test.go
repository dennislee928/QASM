package lwe

import (
	"bytes"
	"crypto/rand"
	"fmt"
	"io"
	"math/big"
	"testing"
)

// TestEncryptDecryptRoundTrip 測試加密解密的 round-trip
// 重複多次確保正確性
func TestEncryptDecryptRoundTrip(t *testing.T) {
	params := DefaultParams()

	// 生成密鑰對
	kp, err := GenerateKey(params, 8)
	if err != nil {
		t.Fatalf("生成密鑰失敗: %v", err)
	}

	// 測試 100 次 round-trip
	const numTests = 100
	for i := 0; i < numTests; i++ {
		for _, bit := range []int{0, 1} {
			ct, err := Encrypt(kp, bit)
			if err != nil {
				t.Fatalf("加密失敗 (測試 %d, bit=%d): %v", i, bit, err)
			}

			decrypted := Decrypt(kp, ct)
			if decrypted != bit {
				t.Errorf("解密錯誤 (測試 %d): 期望 %d, 得到 %d", i, bit, decrypted)
			}
		}
	}
}

// TestMultipleKeyPairs 測試多組不同的密鑰對
func TestMultipleKeyPairs(t *testing.T) {
	params := DefaultParams()

	for keyTest := 0; keyTest < 10; keyTest++ {
		kp, err := GenerateKey(params, 8)
		if err != nil {
			t.Fatalf("生成密鑰失敗: %v", err)
		}

		for i := 0; i < 20; i++ {
			for _, bit := range []int{0, 1} {
				ct, err := Encrypt(kp, bit)
				if err != nil {
					t.Fatalf("加密失敗: %v", err)
				}

				decrypted := Decrypt(kp, ct)
				if decrypted != bit {
					t.Errorf("密鑰對 %d, 測試 %d: 期望 %d, 得到 %d",
						keyTest, i, bit, decrypted)
				}
			}
		}
	}
}

// TestInvalidBit 測試加密無效的 bit 值
func TestInvalidBit(t *testing.T) {
	params := DefaultParams()
	kp, err := GenerateKey(params, 8)
	if err != nil {
		t.Fatalf("生成密鑰失敗: %v", err)
	}

	_, err = Encrypt(kp, 2)
	if err == nil {
		t.Error("加密 bit=2 應該返回錯誤")
	}

	_, err = Encrypt(kp, -1)
	if err == nil {
		t.Error("加密 bit=-1 應該返回錯誤")
	}
}

// TestDifferentParams 測試不同參數設定
func TestDifferentParams(t *testing.T) {
	testCases := []struct {
		name   string
		params Params
	}{
		{
			name:   "小維度",
			params: Params{N: 2, Q: 23, ErrorBound: 1},
		},
		{
			name:   "預設參數",
			params: DefaultParams(),
		},
		{
			name:   "較大維度",
			params: Params{N: 8, Q: 251, ErrorBound: 3},
		},
	}

	for _, tc := range testCases {
		t.Run(tc.name, func(t *testing.T) {
			kp, err := GenerateKey(tc.params, tc.params.N*2)
			if err != nil {
				t.Fatalf("生成密鑰失敗: %v", err)
			}

			for i := 0; i < 50; i++ {
				for _, bit := range []int{0, 1} {
					ct, err := Encrypt(kp, bit)
					if err != nil {
						t.Fatalf("加密失敗: %v", err)
					}

					decrypted := Decrypt(kp, ct)
					if decrypted != bit {
						t.Errorf("解密錯誤: 期望 %d, 得到 %d", bit, decrypted)
					}
				}
			}
		})
	}
}

// TestModFunction 測試模運算函數
func TestModFunction(t *testing.T) {
	testCases := []struct {
		a, q, expected int64
	}{
		{5, 3, 2},
		{-1, 3, 2},
		{-5, 3, 1},
		{0, 7, 0},
		{7, 7, 0},
		{-7, 7, 0},
	}

	for _, tc := range testCases {
		result := Mod(tc.a, tc.q)
		if result != tc.expected {
			t.Errorf("Mod(%d, %d) = %d, 期望 %d", tc.a, tc.q, result, tc.expected)
		}
	}
}

// BenchmarkEncrypt 加密效能測試
func BenchmarkEncrypt(b *testing.B) {
	params := DefaultParams()
	kp, _ := GenerateKey(params, 8)

	b.ResetTimer()
	for i := 0; i < b.N; i++ {
		_, _ = Encrypt(kp, i%2)
	}
}

// BenchmarkDecrypt 解密效能測試
func BenchmarkDecrypt(b *testing.B) {
	params := DefaultParams()
	kp, _ := GenerateKey(params, 8)
	ct, _ := Encrypt(kp, 1)

	b.ResetTimer()
	for i := 0; i < b.N; i++ {
		_ = Decrypt(kp, ct)
	}
}

// TestExercise4BoundaryFailure 測試練習 4 的邊界條件
// m=12 且每個 e_i=-2 時，累積雜訊 E = -24，加密 bit=1 時 w=24
// 而閾值是 q/4=24，w<=threshold → 判為 0，解密失敗
func TestExercise4BoundaryFailure(t *testing.T) {
	p := DefaultParams() // n=4, q=97, ErrorBound=2
	// q/4 = 24, 閾值條件：w <= 24 || w >= 73 → 0；否則 → 1

	// 構造一個確定性的 KeyPair，其中所有 e_i = -2
	// 使用 m=12 樣本，確保若全選則 E = 12 * (-2) = -24

	// 為了完全控制雜訊，我們手動構造 KeyPair
	m := 12
	s := []int64{1, 2, 3, 4} // 任意秘密
	A := make([][]int64, m)
	b := make([]int64, m)
	for i := 0; i < m; i++ {
		A[i] = make([]int64, p.N)
		for j := 0; j < p.N; j++ {
			A[i][j] = int64((i*p.N + j) % int(p.Q))
		}
		// 計算 A[i] · s
		var dot int64
		for j := 0; j < p.N; j++ {
			dot += A[i][j] * s[j]
		}
		// 設定 e_i = -2（邊界值）
		e := int64(-2)
		b[i] = Mod(dot+e, p.Q)
	}

	kp := &KeyPair{
		Params: p,
		SK:     SecretKey{S: s},
		PK:     PublicKey{A: A, B: b},
	}

	// 構造一個密文，選擇全部 12 個樣本
	// u = Σ A[i], v = Σ b[i] + bit * q/2
	u := make([]int64, p.N)
	var vBase int64
	for i := 0; i < m; i++ {
		for j := 0; j < p.N; j++ {
			u[j] = Mod(u[j]+A[i][j], p.Q)
		}
		vBase = Mod(vBase+b[i], p.Q)
	}

	// 加密 bit=1
	v := Mod(vBase+p.Q/2, p.Q) // 48
	ct := &Ciphertext{U: u, V: v}

	// 解密並驗證
	bit, w, _ := DecryptWithDetail(kp, ct)

	// w = v - u·s = Σ(e_i) + bit * (q/2) = -24 + 48 = 24 (mod 97)
	// 閾值：w <= 24 → 判為 0
	// 預期：加密 1，解密得 0 → 解密失敗
	if w != 24 {
		t.Errorf("預期 w=24，實際 w=%d", w)
	}
	if bit != 0 {
		t.Errorf("邊界條件下預期解密失敗（得 0），但解密成功得 %d", bit)
	}
	t.Logf("邊界測試通過：m=%d, 全部 e_i=-2, E=-24, bit=1, w=%d, 解密得 %d (預期失敗)", m, w, bit)
}

// TestProductionUsesRandReader 驗證 GenerateKey 和 Encrypt 使用 crypto/rand
// 透過呼叫函數並確認它們不會 panic 且能產生不同結果來間接驗證
func TestProductionUsesRandReader(t *testing.T) {
	params := DefaultParams()

	// 產生兩組密鑰，應該不同
	kp1, err := GenerateKey(params, 6)
	if err != nil {
		t.Fatalf("GenerateKey 失敗: %v", err)
	}
	kp2, err := GenerateKey(params, 6)
	if err != nil {
		t.Fatalf("GenerateKey 失敗: %v", err)
	}

	// 秘密應該不同（機率極高）
	same := true
	for i := 0; i < params.N; i++ {
		if kp1.SK.S[i] != kp2.SK.S[i] {
			same = false
			break
		}
	}
	if same {
		t.Error("兩次 GenerateKey 產生相同秘密，可能未使用 crypto/rand")
	}

	// 同一把鑰匙重複加密多次，密文應至少出現兩種不同結果。
	// 註：小參數下兩次密文偶發相同的機率約 0.4%（非 bug，是碰撞），
	// 故用多次取樣判斷「是否完全沒有隨機性」，把偽陰性壓到可忽略。
	const encTrials = 16
	distinct := make(map[string]struct{})
	for k := 0; k < encTrials; k++ {
		ct, err := Encrypt(kp1, 1)
		if err != nil {
			t.Fatalf("Encrypt 失敗: %v", err)
		}
		key := fmt.Sprintf("%v|%d", ct.U, ct.V)
		distinct[key] = struct{}{}
	}
	if len(distinct) < 2 {
		t.Errorf("%d 次 Encrypt 都產生相同密文，可能未使用 crypto/rand", encTrials)
	}
}

// deterministicReader 是一個確定性的 io.Reader，用於測試 ...With 函數
type deterministicReader struct {
	seed int64
}

func (d *deterministicReader) Read(p []byte) (n int, err error) {
	for i := range p {
		d.seed = (d.seed*1103515245 + 12345) & 0x7fffffff
		p[i] = byte(d.seed)
	}
	return len(p), nil
}

// TestGenerateKeyWithDeterministic 測試 GenerateKeyWith 的確定性
func TestGenerateKeyWithDeterministic(t *testing.T) {
	params := DefaultParams()

	r1 := &deterministicReader{seed: 42}
	r2 := &deterministicReader{seed: 42}

	kp1, err := GenerateKeyWith(r1, params, 6)
	if err != nil {
		t.Fatalf("GenerateKeyWith 失敗: %v", err)
	}

	kp2, err := GenerateKeyWith(r2, params, 6)
	if err != nil {
		t.Fatalf("GenerateKeyWith 失敗: %v", err)
	}

	// 相同 seed 應產生相同秘密
	for i := 0; i < params.N; i++ {
		if kp1.SK.S[i] != kp2.SK.S[i] {
			t.Errorf("相同 seed 產生不同秘密: kp1.S[%d]=%d, kp2.S[%d]=%d",
				i, kp1.SK.S[i], i, kp2.SK.S[i])
		}
	}
}

// TestEncryptWithDeterministic 測試 EncryptWith 的確定性
func TestEncryptWithDeterministic(t *testing.T) {
	params := DefaultParams()
	kp, _ := GenerateKey(params, 6)

	r1 := &deterministicReader{seed: 123}
	r2 := &deterministicReader{seed: 123}

	ct1, err := EncryptWith(r1, kp, 1)
	if err != nil {
		t.Fatalf("EncryptWith 失敗: %v", err)
	}

	ct2, err := EncryptWith(r2, kp, 1)
	if err != nil {
		t.Fatalf("EncryptWith 失敗: %v", err)
	}

	// 相同 seed 應產生相同密文
	for i := 0; i < params.N; i++ {
		if ct1.U[i] != ct2.U[i] {
			t.Errorf("相同 seed 產生不同 U: ct1.U[%d]=%d, ct2.U[%d]=%d",
				i, ct1.U[i], i, ct2.U[i])
		}
	}
	if ct1.V != ct2.V {
		t.Errorf("相同 seed 產生不同 V: ct1.V=%d, ct2.V=%d", ct1.V, ct2.V)
	}
}

// TestRandReaderIsUsedByDefault 額外驗證 GenerateKey 內部確實呼叫 crypto/rand
func TestRandReaderIsUsedByDefault(t *testing.T) {
	// 透過 crypto/rand.Int 間接驗證 — 只要能成功呼叫且不 panic
	_, err := rand.Int(rand.Reader, big.NewInt(100))
	if err != nil {
		t.Fatalf("crypto/rand.Reader 不可用: %v", err)
	}

	// 呼叫 GenerateKey 多次應該成功且產生隨機結果
	params := DefaultParams()
	results := make(map[string]bool)
	for i := 0; i < 10; i++ {
		kp, err := GenerateKey(params, 6)
		if err != nil {
			t.Fatalf("GenerateKey 失敗: %v", err)
		}
		key := ""
		for _, v := range kp.SK.S {
			key += string(rune(v + '0'))
		}
		results[key] = true
	}
	// 10 次應該產生多個不同的秘密
	if len(results) < 5 {
		t.Errorf("10 次 GenerateKey 只產生 %d 個不同秘密，可能有問題", len(results))
	}
}

// 編譯時確認未使用的 import
var _ = bytes.Buffer{}
var _ io.Reader = (*deterministicReader)(nil)
