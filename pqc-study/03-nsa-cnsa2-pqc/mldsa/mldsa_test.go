package mldsa

import (
	"testing"

	"github.com/cloudflare/circl/sign/mldsa/mldsa65"
)

func TestKeyGeneration(t *testing.T) {
	pk, sk, err := mldsa65.GenerateKey(nil)
	if err != nil {
		t.Fatalf("生成密鑰對失敗: %v", err)
	}

	pkBytes := pk.Bytes()
	skBytes := sk.Bytes()

	if len(pkBytes) != mldsa65.PublicKeySize {
		t.Errorf("公鑰大小錯誤: 期望 %d, 得到 %d", mldsa65.PublicKeySize, len(pkBytes))
	}

	if len(skBytes) != mldsa65.PrivateKeySize {
		t.Errorf("私鑰大小錯誤: 期望 %d, 得到 %d", mldsa65.PrivateKeySize, len(skBytes))
	}
}

func TestSignVerify(t *testing.T) {
	pk, sk, err := mldsa65.GenerateKey(nil)
	if err != nil {
		t.Fatalf("生成密鑰對失敗: %v", err)
	}

	messages := [][]byte{
		[]byte("test message 1"),
		[]byte("另一個測試訊息"),
		[]byte(""),
		make([]byte, 1000),
	}

	for i, msg := range messages {
		signature := make([]byte, mldsa65.SignatureSize)
		err := mldsa65.SignTo(sk, msg, nil, false, signature)
		if err != nil {
			t.Fatalf("測試 %d: 簽署失敗: %v", i, err)
		}

		valid := mldsa65.Verify(pk, msg, nil, signature)
		if !valid {
			t.Errorf("測試 %d: 簽章驗證失敗", i)
		}
	}
}

func TestTamperDetection(t *testing.T) {
	pk, sk, err := mldsa65.GenerateKey(nil)
	if err != nil {
		t.Fatalf("生成密鑰對失敗: %v", err)
	}

	message := []byte("original message")
	signature := make([]byte, mldsa65.SignatureSize)
	err = mldsa65.SignTo(sk, message, nil, false, signature)
	if err != nil {
		t.Fatalf("簽署失敗: %v", err)
	}

	// 測試竄改訊息
	tamperedMessage := []byte("tampered message")
	valid := mldsa65.Verify(pk, tamperedMessage, nil, signature)
	if valid {
		t.Error("應該偵測到訊息被竄改")
	}

	// 測試竄改簽章
	tamperedSig := make([]byte, len(signature))
	copy(tamperedSig, signature)
	tamperedSig[0] ^= 0xFF
	valid = mldsa65.Verify(pk, message, nil, tamperedSig)
	if valid {
		t.Error("應該偵測到簽章被竄改")
	}
}

func TestMultipleKeyPairs(t *testing.T) {
	for i := 0; i < 5; i++ {
		pk, sk, err := mldsa65.GenerateKey(nil)
		if err != nil {
			t.Fatalf("生成密鑰對 %d 失敗: %v", i, err)
		}

		message := []byte("test message")
		signature := make([]byte, mldsa65.SignatureSize)
		err = mldsa65.SignTo(sk, message, nil, false, signature)
		if err != nil {
			t.Fatalf("密鑰對 %d 簽署失敗: %v", i, err)
		}

		valid := mldsa65.Verify(pk, message, nil, signature)
		if !valid {
			t.Errorf("密鑰對 %d 驗證失敗", i)
		}
	}
}

func TestSizes(t *testing.T) {
	expectedPK := 1952
	expectedSK := 4032
	expectedSig := 3309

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
	for i := 0; i < b.N; i++ {
		_, _, _ = mldsa65.GenerateKey(nil)
	}
}

func BenchmarkSign(b *testing.B) {
	_, sk, _ := mldsa65.GenerateKey(nil)
	message := []byte("benchmark message")
	signature := make([]byte, mldsa65.SignatureSize)

	b.ResetTimer()
	for i := 0; i < b.N; i++ {
		_ = mldsa65.SignTo(sk, message, nil, false, signature)
	}
}

func BenchmarkVerify(b *testing.B) {
	pk, sk, _ := mldsa65.GenerateKey(nil)
	message := []byte("benchmark message")
	signature := make([]byte, mldsa65.SignatureSize)
	_ = mldsa65.SignTo(sk, message, nil, false, signature)

	b.ResetTimer()
	for i := 0; i < b.N; i++ {
		_ = mldsa65.Verify(pk, message, nil, signature)
	}
}
