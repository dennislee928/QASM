package main

import "testing"

func det2(m [][]float64) float64 { return m[0][0]*m[1][1] - m[0][1]*m[1][0] }
func det2i(m [][]int) int        { return m[0][0]*m[1][1] - m[0][1]*m[1][0] }

// good/bad basis 必須同格：|det| 相等；U 必須 unimodular（|det|=1）
func TestBasisSameLattice(t *testing.T) {
	good := [][]float64{{2, 1}, {-1, 3}}
	bad := [][]float64{{7, 14}, {4, 9}}
	U := [][]int{{5, 3}, {3, 2}}
	if det2(good) != 7 {
		t.Fatalf("good det=%v want 7", det2(good))
	}
	if det2(bad) != 7 {
		t.Fatalf("bad det=%v want 7", det2(bad))
	}
	if d := det2i(U); d != 1 && d != -1 {
		t.Fatalf("U det=%d not unimodular", d)
	}
}

// TODO 落檔後補：對照講義練習 4 邊界——m=12、每 eᵢ=-2 時解密應失敗（用 lwe.DecryptWithDetail 驗）
