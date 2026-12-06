package mlkem

import (
	"testing"

	"github.com/cloudflare/circl/kem/mlkem/mlkem768"
)

func TestKeyGeneration(t *testing.T) {
	pk, sk, err := mlkem768.GenerateKeyPair(nil)
	if err != nil {
		t.Fatalf("生成密鑰對失敗: %v", err)
	}

	pkBytes, _ := pk.MarshalBinary()
	skBytes, _ := sk.MarshalBinary()

	if len(pkBytes) != mlkem768.PublicKeySize {
		t.Errorf("公鑰大小錯誤: 期望 %d, 得到 %d", mlkem768.PublicKeySize, len(pkBytes))
	}

	if len(skBytes) != mlkem768.PrivateKeySize {
		t.Errorf("私鑰大小錯誤: 期望 %d, 得到 %d", mlkem768.PrivateKeySize, len(skBytes))
	}
}

func TestEncapsulateDecapsulate(t *testing.T) {
	// 多次測試 round-trip
	for i := 0; i < 10; i++ {
		pk, sk, err := mlkem768.GenerateKeyPair(nil)
		if err != nil {
			t.Fatalf("生成密鑰對失敗: %v", err)
		}

		ct := make([]byte, mlkem768.CiphertextSize)
		ss1 := make([]byte, mlkem768.SharedKeySize)
		pk.EncapsulateTo(ct, ss1, nil)

		ss2 := make([]byte, mlkem768.SharedKeySize)
		sk.DecapsulateTo(ss2, ct)

		for j := range ss1 {
			if ss1[j] != ss2[j] {
				t.Errorf("測試 %d: 共享秘密不匹配", i)
				break
			}
		}
	}
}

func TestSizes(t *testing.T) {
	expectedPK := 1184
	expectedSK := 2400
	expectedCT := 1088
	expectedSS := 32

	pk, sk, ct, ss := GetSizes()

	if pk != expectedPK {
		t.Errorf("公鑰大小錯誤: 期望 %d, 得到 %d", expectedPK, pk)
	}
	if sk != expectedSK {
		t.Errorf("私鑰大小錯誤: 期望 %d, 得到 %d", expectedSK, sk)
	}
	if ct != expectedCT {
		t.Errorf("密文大小錯誤: 期望 %d, 得到 %d", expectedCT, ct)
	}
	if ss != expectedSS {
		t.Errorf("共享秘密大小錯誤: 期望 %d, 得到 %d", expectedSS, ss)
	}
}

func BenchmarkKeyGen(b *testing.B) {
	for i := 0; i < b.N; i++ {
		_, _, _ = mlkem768.GenerateKeyPair(nil)
	}
}

func BenchmarkEncapsulate(b *testing.B) {
	pk, _, _ := mlkem768.GenerateKeyPair(nil)
	ct := make([]byte, mlkem768.CiphertextSize)
	ss := make([]byte, mlkem768.SharedKeySize)

	b.ResetTimer()
	for i := 0; i < b.N; i++ {
		pk.EncapsulateTo(ct, ss, nil)
	}
}

func BenchmarkDecapsulate(b *testing.B) {
	pk, sk, _ := mlkem768.GenerateKeyPair(nil)
	ct := make([]byte, mlkem768.CiphertextSize)
	ss := make([]byte, mlkem768.SharedKeySize)
	pk.EncapsulateTo(ct, ss, nil)

	ss2 := make([]byte, mlkem768.SharedKeySize)
	b.ResetTimer()
	for i := 0; i < b.N; i++ {
		sk.DecapsulateTo(ss2, ct)
	}
}
