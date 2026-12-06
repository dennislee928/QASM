// gen_fixtures.go — 前端 r3f 視覺化的「確定性資料來源」
//
// 紅線（QA/Security）：LWE/加解密數字不手刻第二套，一律呼叫分支上 package lwe 的
// 可注入亂源變體（GenerateKeyWith/EncryptWith），餵 seed 42 的確定性 io.Reader；
// lab 自己的 crypto/rand production 路徑不動。零後端、純 build 階段跑、不用 Python。
//
// TODO（落檔前對齊）：lwe 的 import path 以 QASM repo 實際 module path 為準；
// GenerateKeyWith/EncryptWith 於 lwe.go 以 additive 方式新增後，這裡解除註解。
package main

import (
	"crypto/sha256"
	"encoding/json"
	"fmt"
	"log"
	"math/rand"
	"os"
	// lwe "github.com/dennislee928/QASM/pqc-study/01-lattice-lwe-lab" // TODO 對齊實際 module path
)

const Seed int64 = 42 // 與 Lab 0 / CI 一致，確保可重現

type Fixtures struct {
	Version    string      `json:"version"`
	Seed       int64       `json:"seed"`
	Disclaimer string      `json:"disclaimer"` // 強制中英並陳「示意／not production crypto」
	SourceRepo string      `json:"source_repo"` // 回連本 repo，前端 footer 單一來源渲染
	Lattice2D  LatticeView `json:"lattice2d"`
	LWE        LWEInstance `json:"lwe"`
}

type LatticeView struct {
	GoodBasis [][]float64 `json:"good_basis"` // (2,1),(-1,3) det=7（講義 Ch2）
	BadBasis  [][]float64 `json:"bad_basis"`  // (7,14),(4,9) det=7，同格
	Unimodular [][]int    `json:"unimodular_U"` // U=[[5,3],[3,2]] det=1
	Target    []float64   `json:"target"`
	Closest   []float64   `json:"closest"` // Babai rounding（由 lab 算）
}

type LWEInstance struct {
	Q          int64   `json:"q"`
	SampleCount int    `json:"sample_count_m"`     // 樣本數 m（上界 11）
	NoiseBound int64   `json:"noise_abs_bound_E"`  // |E| 上界（≤23 保證正確）
	Secret     []int64 `json:"secret_toy"`         // 教學用 toy 私鑰（UI 須標 educational/toy secret）
	PlainBit   int     `json:"plain_bit"`
	Decrypted  int     `json:"decrypted"`
	W          int64   `json:"w"`
	MarginOK   bool    `json:"decrypt_margin_ok"`  // m<=11 且 |E|<=23
}

func writeOnce(path string) {
	rng := rand.New(rand.NewSource(Seed)) // 確定性亂源，注入 lab 的 ...With 變體
	_ = rng

	fx := Fixtures{
		Version:    "0.1.0",
		Seed:       Seed,
		Disclaimer: "示意：n<=3 toy，非真實參數，實際安全性來自高維 / educational demo, not production crypto",
		SourceRepo: "https://github.com/dennislee928/QASM",
		Lattice2D: LatticeView{
			GoodBasis:  [][]float64{{2, 1}, {-1, 3}}, // det=7
			BadBasis:   [][]float64{{7, 14}, {4, 9}},  // det=7，同一格
			Unimodular: [][]int{{5, 3}, {3, 2}},        // det=1
			// Target/Closest 落檔時由 lab 的 Babai 算，勿手刻
		},
		// LWE 由 lab 的注入變體產：
		// kp, err := lwe.GenerateKeyWith(rng, lwe.DefaultParams(), 6); fatal(err)
		// ct, err := lwe.EncryptWith(rng, kp, 1); fatal(err)
		// bit, w, _ := lwe.DecryptWithDetail(kp, ct)
		// m := len(kp.PK.B)
		// fx.LWE = LWEInstance{ Q: kp.Params.Q, SampleCount: m, NoiseBound: 23,
		//   Secret: kp.SK.S, PlainBit: 1, Decrypted: bit, W: w,
		//   MarginOK: m <= 11 }   // m 上界與 |E| 上界分開，勿混用
	}

	out, err := json.MarshalIndent(fx, "", "  ")
	if err != nil {
		log.Fatalf("marshal: %v", err)
	}
	if err := os.WriteFile(path, out, 0o644); err != nil {
		log.Fatalf("write %s: %v", path, err)
	}
}

func main() {
	// 主產物
	writeOnce("lattice-fixtures.json")
	// 可重現自檢：再產一份到另一檔名，比 sha256（未追蹤檔用 git diff 檢查無效）
	writeOnce("lattice-fixtures.repro.json")
	a, _ := os.ReadFile("lattice-fixtures.json")
	b, _ := os.ReadFile("lattice-fixtures.repro.json")
	if sha256.Sum256(a) != sha256.Sum256(b) {
		log.Fatal("non-deterministic output: sha256 mismatch")
	}
	os.Remove("lattice-fixtures.repro.json")
	fmt.Println("fixtures OK (deterministic, seed 42)")
}
