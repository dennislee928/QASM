package slhdsa

import (
	"crypto/rand"
	"testing"

	"github.com/cloudflare/circl/sign/slhdsa"
)

func TestKeyGeneration(t *testing.T) {
	paramID := slhdsa.SHA2_128s
	pk, sk, err := slhdsa.GenerateKey(rand.Reader, paramID)
	if err != nil {
		t.Fatalf("生成密鑰對失敗: %v", err)
	}

	pkBytes, _ := pk.MarshalBinary()
	skBytes, _ := sk.MarshalBinary()

	// 根據 FIPS 205 規格，SHA2-128s 的大小為：
	expectedPK := 32 // n=16, 2n
	expectedSK := 64 // n=16, 4n

	if len(pkBytes) != expectedPK {
		t.Errorf("公鑰大小錯誤: 期望 %d, 得到 %d", expectedPK, len(pkBytes))
	}

	if len(skBytes) != expectedSK {
		t.Errorf("私鑰大小錯誤: 期望 %d, 得到 %d", expectedSK, len(skBytes))
	}
}

func TestSignVerify(t *testing.T) {
	paramID := slhdsa.SHA2_128s
	pk, sk, err := slhdsa.GenerateKey(rand.Reader, paramID)
	if err != nil {
		t.Fatalf("生成密鑰對失敗: %v", err)
	}

	messages := [][]byte{
		[]byte("test message 1"),
		[]byte("另一個測試訊息"),
		[]byte(""),
		make([]byte, 100),
	}

	for i, msg := range messages {
		signature, err := slhdsa.SignRandomized(&sk, rand.Reader, slhdsa.NewMessage(msg), nil)
		if err != nil {
			t.Fatalf("測試 %d: 簽署失敗: %v", i, err)
		}

		valid := slhdsa.Verify(&pk, slhdsa.NewMessage(msg), signature, nil)
		if !valid {
			t.Errorf("測試 %d: 簽章驗證失敗", i)
		}
	}
}

func TestTamperDetection(t *testing.T) {
	paramID := slhdsa.SHA2_128s
	pk, sk, err := slhdsa.GenerateKey(rand.Reader, paramID)
	if err != nil {
		t.Fatalf("生成密鑰對失敗: %v", err)
	}

	message := []byte("original message")
	signature, err := slhdsa.SignRandomized(&sk, rand.Reader, slhdsa.NewMessage(message), nil)
	if err != nil {
		t.Fatalf("簽署失敗: %v", err)
	}

	// 測試竄改訊息
	tamperedMessage := []byte("tampered message")
	valid := slhdsa.Verify(&pk, slhdsa.NewMessage(tamperedMessage), signature, nil)
	if valid {
		t.Error("應該偵測到訊息被竄改")
	}

	// 測試竄改簽章
	tamperedSig := make([]byte, len(signature))
	copy(tamperedSig, signature)
	tamperedSig[0] ^= 0xFF
	valid = slhdsa.Verify(&pk, slhdsa.NewMessage(message), tamperedSig, nil)
	if valid {
		t.Error("應該偵測到簽章被竄改")
	}
}

func TestSizes(t *testing.T) {
	// 根據 FIPS 205 規格，SHA2-128s 的大小為：
	expectedPK := 32   // n=16, 2n
	expectedSK := 64   // n=16, 4n
	expectedSig := 7856

	pk, sk, sig := GetSizes()

	if pk != expectedPK {
		t.Errorf("公鑰大小錯誤: 期望 %d, 得到 %d", expectedPK, pk)
	}
	if sk != expectedSK {
		t.Errorf("私鑰大小錯誤: 期望 %d, 得到 %d", expectedSK, sk)
	}
	if sig != expectedSig {
		t.Errorf("簽章大小錯誤: 期望 %d, 得到 %d", expectedSig, sig)
	}
}

func BenchmarkKeyGen(b *testing.B) {
	paramID := slhdsa.SHA2_128s
	for i := 0; i < b.N; i++ {
		_, _, _ = slhdsa.GenerateKey(rand.Reader, paramID)
	}
}

func BenchmarkSign(b *testing.B) {
	paramID := slhdsa.SHA2_128s
	_, sk, _ := slhdsa.GenerateKey(rand.Reader, paramID)
	message := slhdsa.NewMessage([]byte("benchmark message"))

	b.ResetTimer()
	for i := 0; i < b.N; i++ {
		_, _ = slhdsa.SignRandomized(&sk, rand.Reader, message, nil)
	}
}

func BenchmarkVerify(b *testing.B) {
	paramID := slhdsa.SHA2_128s
	pk, sk, _ := slhdsa.GenerateKey(rand.Reader, paramID)
	message := slhdsa.NewMessage([]byte("benchmark message"))
	signature, _ := slhdsa.SignRandomized(&sk, rand.Reader, message, nil)

	b.ResetTimer()
	for i := 0; i < b.N; i++ {
		_ = slhdsa.Verify(&pk, message, signature, nil)
	}
}
