// gen_fixtures.go — 前端 r3f 視覺化的「確定性資料來源」
//
// 紅線（QA/Security）：LWE/加解密數字不手刻第二套，一律呼叫分支上 package lwe 的
// 可注入亂源變體（GenerateKeyWith/EncryptWith），餵 seed 42 的確定性 io.Reader；
// lab 自己的 crypto/rand production 路徑不動。零後端、純 build 階段跑、不用 Python。
package main

import (
	"crypto/sha256"
	"encoding/json"
	"fmt"
	"io"
	"log"
	"os"

	lwe "github.com/dennislee928/QASM/pqc-study/01-lattice-lwe-lab"
)

const Seed int64 = 42 // 與 Lab 0 / CI 一致，確保可重現

type Fixtures struct {
	Version    string      `json:"version"`
	Seed       int64       `json:"seed"`
	Disclaimer string      `json:"disclaimer"`
	SourceRepo string      `json:"source_repo"`
	Lattice2D  LatticeView `json:"lattice2d"`
	LWE        LWEInstance `json:"lwe"`
}

type LatticeView struct {
	GoodBasis  [][]float64 `json:"good_basis"`
	BadBasis   [][]float64 `json:"bad_basis"`
	Unimodular [][]int     `json:"unimodular_U"`
	Target     []float64   `json:"target"`
	Closest    []float64   `json:"closest"`
}

type LWEInstance struct {
	Q           int64   `json:"q"`
	SampleCount int     `json:"sample_count_m"`
	NoiseBound  int64   `json:"noise_abs_bound_E"`
	Secret      []int64 `json:"secret_toy"`
	PlainBit    int     `json:"plain_bit"`
	Decrypted   int     `json:"decrypted"`
	W           int64   `json:"w"`
	MarginOK    bool    `json:"decrypt_margin_ok"`
}

// deterministicReader 是確定性 io.Reader，使用線性同餘產生器
type deterministicReader struct {
	seed int64
}

func newDeterministicReader(seed int64) *deterministicReader {
	return &deterministicReader{seed: seed}
}

func (d *deterministicReader) Read(p []byte) (n int, err error) {
	for i := range p {
		d.seed = (d.seed*1103515245 + 12345) & 0x7fffffff
		p[i] = byte(d.seed)
	}
	return len(p), nil
}

func writeOnce(path string) {
	rng := newDeterministicReader(Seed)

	params := lwe.DefaultParams()
	numSamples := 6

	kp, err := lwe.GenerateKeyWith(rng, params, numSamples)
	if err != nil {
		log.Fatalf("GenerateKeyWith: %v", err)
	}

	ct, err := lwe.EncryptWith(rng, kp, 1)
	if err != nil {
		log.Fatalf("EncryptWith: %v", err)
	}

	bit, w, _ := lwe.DecryptWithDetail(kp, ct)
	m := len(kp.PK.B)

	fx := Fixtures{
		Version:    "0.1.0",
		Seed:       Seed,
		Disclaimer: "示意：n<=3 toy，非真實參數，實際安全性來自高維 / educational demo, not production crypto",
		SourceRepo: "https://github.com/dennislee928/QASM",
		Lattice2D: LatticeView{
			GoodBasis:  [][]float64{{2, 1}, {-1, 3}},
			BadBasis:   [][]float64{{7, 14}, {4, 9}},
			Unimodular: [][]int{{5, 3}, {3, 2}},
			Target:     []float64{3.5, 2.5},
			Closest:    []float64{4, 2},
		},
		LWE: LWEInstance{
			Q:           params.Q,
			SampleCount: m,
			NoiseBound:  params.ErrorBound,
			Secret:      kp.SK.S,
			PlainBit:    1,
			Decrypted:   bit,
			W:           w,
			MarginOK:    m <= 11,
		},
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
	writeOnce("lattice-fixtures.json")
	writeOnce("lattice-fixtures.repro.json")
	a, _ := os.ReadFile("lattice-fixtures.json")
	b, _ := os.ReadFile("lattice-fixtures.repro.json")
	if sha256.Sum256(a) != sha256.Sum256(b) {
		log.Fatal("non-deterministic output: sha256 mismatch")
	}
	os.Remove("lattice-fixtures.repro.json")
	fmt.Println("fixtures OK (deterministic, seed 42)")
}

var _ io.Reader = (*deterministicReader)(nil)
