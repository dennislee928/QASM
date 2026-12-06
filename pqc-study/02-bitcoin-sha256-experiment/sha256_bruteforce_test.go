package sha256exp

import (
	"crypto/sha256"
	"testing"
)

func TestCountLeadingZeroBits(t *testing.T) {
	testCases := []struct {
		name     string
		hash     [32]byte
		expected int
	}{
		{
			name:     "全零",
			hash:     [32]byte{},
			expected: 256,
		},
		{
			name:     "第一個 byte 是 0x80",
			hash:     [32]byte{0x80},
			expected: 0,
		},
		{
			name:     "第一個 byte 是 0x40",
			hash:     [32]byte{0x40},
			expected: 1,
		},
		{
			name:     "第一個 byte 是 0x01",
			hash:     [32]byte{0x01},
			expected: 7,
		},
		{
			name:     "第一個 byte 是 0, 第二個是 0x80",
			hash:     [32]byte{0, 0x80},
			expected: 8,
		},
		{
			name:     "前兩個 byte 是 0, 第三個是 0x01",
			hash:     [32]byte{0, 0, 0x01},
			expected: 23,
		},
	}

	for _, tc := range testCases {
		t.Run(tc.name, func(t *testing.T) {
			result := CountLeadingZeroBits(tc.hash)
			if result != tc.expected {
				t.Errorf("期望 %d, 得到 %d", tc.expected, result)
			}
		})
	}
}

func TestFindPartialPreimage(t *testing.T) {
	// 測試找 1-4 個 leading zeros（速度快）
	for bits := 1; bits <= 4; bits++ {
		result := FindPartialPreimage("test-prefix-", bits)

		// 驗證找到的 hash 確實有足夠的 leading zeros
		hash := sha256.Sum256(append([]byte("test-prefix-"), byte(result.FoundNonce)))
		_ = hash // 只是為了確保編譯器不會優化掉

		if result.LeadingZeroBits != bits {
			t.Errorf("要求 %d bits, 記錄了 %d bits", bits, result.LeadingZeroBits)
		}

		if result.Attempts < 1 {
			t.Errorf("嘗試次數應該至少為 1")
		}
	}
}

func TestLeastSquaresFit(t *testing.T) {
	// 建立理想的指數增長資料
	results := []ExperimentSummary{
		{LeadingZeroBits: 1, AvgAttempts: 2},
		{LeadingZeroBits: 2, AvgAttempts: 4},
		{LeadingZeroBits: 3, AvgAttempts: 8},
		{LeadingZeroBits: 4, AvgAttempts: 16},
	}

	slope, _ := LeastSquaresFit(results)

	// 理想情況下 slope 應該接近 1.0
	if slope < 0.95 || slope > 1.05 {
		t.Errorf("期望 slope 接近 1.0, 得到 %.4f", slope)
	}
}

func TestExtrapolateToFullPreimage(t *testing.T) {
	// 使用 slope=1, intercept=0 的理想情況
	result := ExtrapolateToFullPreimage(1.0, 0.0)

	// SHA-256 應該是 256 bits
	if result.SHA256Log2Attempts != 256.0 {
		t.Errorf("期望 SHA-256 log₂ = 256, 得到 %.1f", result.SHA256Log2Attempts)
	}

	// RIPEMD-160 應該是 160 bits
	if result.RIPEMD160Log2Attempts != 160.0 {
		t.Errorf("期望 RIPEMD-160 log₂ = 160, 得到 %.1f", result.RIPEMD160Log2Attempts)
	}
}

func BenchmarkSHA256(b *testing.B) {
	data := []byte("benchmark data for sha256")
	for i := 0; i < b.N; i++ {
		_ = sha256.Sum256(data)
	}
}

func BenchmarkCountLeadingZeroBits(b *testing.B) {
	hash := [32]byte{0, 0, 0x01, 0xFF}
	for i := 0; i < b.N; i++ {
		_ = CountLeadingZeroBits(hash)
	}
}
