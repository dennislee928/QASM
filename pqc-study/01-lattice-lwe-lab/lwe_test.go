package lwe

import (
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
