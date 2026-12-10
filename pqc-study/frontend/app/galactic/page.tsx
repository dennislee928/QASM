"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import LangToggle from "@/components/LangToggle";
import BarChart, { type Bar } from "@/components/BarChart";
import Donut from "@/components/Donut";
import Gauge from "@/components/Gauge";
import { useI18n } from "@/lib/i18n/I18nProvider";

interface Fixture {
  job_id: string;
  backend: string;
  status: string;
  total_shots: number;
  distinct_bitstrings: number;
  informative_shots: number;
  subgroup_order: number;
  candidate_k: number;
  secret_k: number;
  k_votes: Record<string, number>;
  test: {
    verdict: string;
    p_value: number;
    success_rate: number;
    ideal_signal: number;
    bit_order: string;
  };
  scale: {
    logical_qubits_needed: number;
    toffoli_gates_needed: number;
    device_physical_qubits: number;
    device_logical_qubits: number;
    reference: string;
  };
  links: { source: string; recovery: string; report_md: string };
}

const VOTE_COLORS = ["#00d4ff", "#a855f7", "#ffcc00", "#22c55e"];

export default function GalacticDashboard() {
  const { pick } = useI18n();
  const [d, setD] = useState<Fixture | null>(null);

  useEffect(() => {
    fetch("/galactic-recovery.json")
      .then((r) => r.json())
      .then(setD)
      .catch((err) => console.error("Failed to load galactic fixture:", err));
  }, []);

  if (!d) {
    return (
      <main>
        <p>{pick({ zh: "載入資料…", en: "Loading data…" })}</p>
      </main>
    );
  }

  const order = d.subgroup_order;
  const votes = Object.entries(d.k_votes)
    .map(([k, n]) => ({ k: Number(k), n }))
    .sort((a, b) => a.k - b.k);
  const baseline = d.informative_shots / order;
  const infPct = (d.informative_shots / d.total_shots) * 100;

  const voteBars: Bar[] = votes.map((v) => ({
    label: `k=${v.k}`,
    value: v.n,
    color: VOTE_COLORS[v.k % VOTE_COLORS.length],
    sub: `${((v.n / d.informative_shots) * 100).toFixed(1)}%`,
  }));

  const pipeline = pick({
    zh: [
      "示範曲線 y²=x³+7 / F₁₁，秘密 k=3",
      "映射為 Z₄ 隱藏子群問題",
      "QASM 電路 ecdlp_toy_z4",
      "Rigetti 108Q · 256 次量測",
      "古典解碼 k = v·u⁻¹ mod 4",
      "對均勻分布做雜訊檢定",
      "結論：secp256k1 未被破解",
    ],
    en: [
      "Toy curve y²=x³+7 / F₁₁, secret k=3",
      "Map to Z₄ hidden-subgroup problem",
      "QASM circuit ecdlp_toy_z4",
      "Rigetti 108Q · 256 shots",
      "Classical decode k = v·u⁻¹ mod 4",
      "Noise test vs uniform",
      "Verdict: secp256k1 NOT broken",
    ],
  });

  const metrics: { label: string; value: string; mean: string }[] = [
    {
      label: pick({ zh: "候選值 vs 真實示範金鑰", en: "Candidate vs true toy key" }),
      value: `${d.candidate_k} / ${d.secret_k}`,
      mean: pick({
        zh: "兩者相符——但先看下方檢定，才知是否有意義。",
        en: "They match — but read the test below before drawing a conclusion.",
      }),
    },
    {
      label: pick({ zh: "有用量測 / 票數", en: "Informative shots / votes" }),
      value: `${d.informative_shots}; ${votes.map((v) => `${v.k}→${v.n}`).join(", ")}`,
      mean: pick({ zh: "接近均勻 → 未集中於任何金鑰。", en: "Near-uniform → no key stands out." }),
    },
    {
      label: pick({ zh: "均勻雜訊檢定", en: "Test vs uniform noise" }),
      value: `${d.test.verdict}; p = ${d.test.p_value.toPrecision(12)}`,
      mean: pick({
        zh: "p ≈ 1：資料與純雜訊完全相容，未偵測到訊號。",
        en: "p ≈ 1: fully consistent with pure noise; no signal detected.",
      }),
    },
    {
      label: pick({ zh: "訊號比例（實測 vs 理想）", en: "Signal share (measured vs ideal)" }),
      value: `${(d.test.success_rate * 100).toFixed(2)}% / ${(d.test.ideal_signal * 100).toFixed(0)}%`,
      mean: pick({ zh: "甚至低於均勻比例；預期尖峰未形成。", en: "Below even the uniform rate; no peak formed." }),
    },
    {
      label: pick({ zh: "位元順序標記", en: "Bit-order marker" }),
      value: d.test.bit_order,
      mean: pick({ zh: "無法判定——訊號未通過硬體雜訊。", en: "Unresolved — the signal did not survive the hardware." }),
    },
  ];

  return (
    <main>
      <header className="page-header">
        <h1>{pick({ zh: "銀河級格演算法能破解比特幣嗎？", en: "Can the Galactic lattice algorithm crack Bitcoin?" })}</h1>
        <LangToggle />
      </header>
      <p className="subtitle">
        {pick({ zh: "量子硬體結果回收儀表板", en: "Recovered quantum-hardware results dashboard" })} ·{" "}
        <Link href="/">← {pick({ zh: "返回教學實驗室", en: "back to the teaching lab" })}</Link>
      </p>

      <div className="verdict-banner">
        <div className="verdict-badge">🔒 {pick({ zh: "結論", en: "Verdict" })}</div>
        <strong>{pick({ zh: "否。secp256k1 未被破解。", en: "No. secp256k1 is NOT broken." })}</strong>
        <ol>
          <li>
            {pick({
              zh: "銀河級演算法加速的是「格（最短向量）」問題，不是支撐 secp256k1 的橢圓曲線離散對數（ECDLP）。兩者沒有歸約。",
              en: "The Galactic algorithm speeds up lattice (shortest-vector) problems — not the elliptic-curve discrete log (ECDLP) that secures secp256k1. No reduction connects them.",
            })}
          </li>
          <li>
            {pick({
              zh: `破解真正的 secp256k1 約需 ${d.scale.logical_qubits_needed} 個容錯邏輯量子位元；本裝置只有 ${d.scale.device_physical_qubits} 個含雜訊物理量子位元、0 個邏輯量子位元。`,
              en: `Breaking real secp256k1 needs ≈${d.scale.logical_qubits_needed} error-corrected logical qubits; this device has ${d.scale.device_physical_qubits} noisy physical qubits and 0 logical qubits.`,
            })}
          </li>
        </ol>
      </div>

      <div className="banner">
        ⚠️ {pick({ zh: "教學示範，非正式加密實作（Educational demo, not production crypto）", en: "Educational demo, not production crypto" })}
      </div>

      <h2>{pick({ zh: "實驗流程", en: "The experiment pipeline" })}</h2>
      <div className="pipeline">
        {pipeline.map((step, i) => (
          <div className="pipeline-step" key={i}>
            <span className="pipeline-num">{i + 1}</span>
            <span>{step}</span>
          </div>
        ))}
      </div>

      <div className="stat-row">
        <div className="stat">
          <div className="stat-num">{d.total_shots}</div>
          <div className="stat-label">{pick({ zh: "量測次數", en: "measured shots" })}</div>
        </div>
        <div className="stat">
          <div className="stat-num">{d.distinct_bitstrings}</div>
          <div className="stat-label">{pick({ zh: "不同位元字串", en: "distinct bitstrings" })}</div>
        </div>
        <div className="stat">
          <div className="stat-num">{d.informative_shots}</div>
          <div className="stat-label">{pick({ zh: `有用量測（${infPct.toFixed(1)}%）`, en: `informative (${infPct.toFixed(1)}%)` })}</div>
        </div>
        <div className="stat">
          <div className="stat-num stat-mono">{d.status}</div>
          <div className="stat-label">{d.backend}</div>
        </div>
      </div>

      <h2>{pick({ zh: "結果與圖表", en: "Results, with charts" })}</h2>
      <p>
        {pick({
          zh: "每筆有用量測都為一個候選金鑰投票。若有真正的量子訊號，票數會集中在單一金鑰；雜訊則讓票數平均分散。",
          en: "Each informative shot votes for a candidate key. A real quantum signal piles votes onto one key; noise spreads them evenly.",
        })}
      </p>
      <div className="chart-grid">
        <div className="card chart-card">
          <h3>{pick({ zh: "候選金鑰票數", en: "Candidate-key votes" })}</h3>
          <BarChart bars={voteBars} baseline={{ value: baseline, label: pick({ zh: "均勻基準", en: "uniform baseline" }) }} />
          <p className="caption">
            {pick({
              zh: `票數基本持平並貼著均勻基準（${baseline.toFixed(1)}/金鑰）→ 與雜訊無法區分。`,
              en: `Votes hug the uniform baseline (${baseline.toFixed(1)}/key) → indistinguishable from noise.`,
            })}
          </p>
        </div>
        <div className="card chart-card">
          <h3>{pick({ zh: "票數分布", en: "Vote split" })}</h3>
          <Donut
            segments={votes.map((v) => ({ label: `k=${v.k}`, value: v.n, color: VOTE_COLORS[v.k % VOTE_COLORS.length] }))}
            centerTop={String(d.informative_shots)}
            centerBottom={pick({ zh: "票", en: "votes" })}
          />
          <p className="caption">{pick({ zh: "近乎相等的四等分 = 均勻 = 雜訊。", en: "Four near-equal quarters = uniform = noise." })}</p>
        </div>
      </div>

      <div className="card chart-card">
        <h3>{pick({ zh: "訊號比例：實測 vs 理想（無雜訊）", en: "Signal share: measured vs ideal (noise-free)" })}</h3>
        <Gauge
          value={d.test.success_rate}
          ideal={d.test.ideal_signal}
          valueLabel={pick({ zh: `實測 ${(d.test.success_rate * 100).toFixed(2)}%`, en: `measured ${(d.test.success_rate * 100).toFixed(2)}%` })}
          idealLabel={pick({ zh: `理想 ${(d.test.ideal_signal * 100).toFixed(0)}%`, en: `ideal ${(d.test.ideal_signal * 100).toFixed(0)}%` })}
        />
        <p className="caption">
          {pick({
            zh: "落在目標「訊號」樣式的量測比例甚至低於均勻比例——預期尖峰從未出現。",
            en: "The share of shots in the target signal pattern is below even the uniform rate — the expected peak never appeared.",
          })}
        </p>
      </div>

      <table className="metrics">
        <thead>
          <tr>
            <th>{pick({ zh: "量測項目", en: "Measurement" })}</th>
            <th>{pick({ zh: "結果", en: "Result" })}</th>
            <th>{pick({ zh: "代表意義", en: "What it means" })}</th>
          </tr>
        </thead>
        <tbody>
          {metrics.map((m) => (
            <tr key={m.label}>
              <td>{m.label}</td>
              <td className="stat-mono">{m.value}</td>
              <td>{m.mean}</td>
            </tr>
          ))}
        </tbody>
      </table>

      <h2>{pick({ zh: "為什麼金鑰相符不等於破解", en: "Why a key match is not a break" })}</h2>
      <p>
        {pick({
          zh: `在票數接近均勻時，四個候選值總會有一個因隨機略微領先；這次剛好是 ${d.secret_k}。事前設定的檢定正是用來防止把這種巧合當真，而它判定為「${d.test.verdict}」。`,
          en: `With near-uniform votes, one of the four candidates is bound to edge ahead by chance; here it was ${d.secret_k}. The prespecified test guards against reading meaning into that coincidence, and it reported "${d.test.verdict}".`,
        })}
      </p>

      <h2>{pick({ zh: "與真實曲線的規模差距", en: "Scale gap to the real curve" })}</h2>
      <div className="scale-grid">
        <div className="scale-card">
          <div className="scale-head">{pick({ zh: "本次示範", en: "this toy run" })}</div>
          <div className="scale-row"><span>{pick({ zh: "群階", en: "group order" })}</span><b>4 (2 bit)</b></div>
          <div className="scale-row"><span>{pick({ zh: "量子位元", en: "qubits" })}</span><b>7 {pick({ zh: "物理", en: "physical" })}</b></div>
          <div className="scale-row"><span>Toffoli</span><b>≈ 16</b></div>
        </div>
        <div className="scale-vs">≪</div>
        <div className="scale-card danger">
          <div className="scale-head">secp256k1 (Bitcoin)</div>
          <div className="scale-row"><span>{pick({ zh: "群階", en: "group order" })}</span><b>≈ 2²⁵⁶</b></div>
          <div className="scale-row"><span>{pick({ zh: "量子位元", en: "qubits" })}</span><b>≈ {d.scale.logical_qubits_needed} {pick({ zh: "邏輯", en: "logical" })}</b></div>
          <div className="scale-row"><span>Toffoli</span><b>≈ {d.scale.toffoli_gates_needed.toExponential(0)}</b></div>
        </div>
      </div>
      <p className="caption">{pick({ zh: "規模估算依據", en: "Scale estimate" })}: {d.scale.reference}.</p>

      <footer className="footer">
        <p>
          <a href={d.links.report_md} target="_blank" rel="noopener noreferrer">{pick({ zh: "完整報告 (Markdown)", en: "Full report (Markdown)" })}</a>
          {" · "}
          <a href={d.links.source} target="_blank" rel="noopener noreferrer">{pick({ zh: "原始提交", en: "original submission" })}</a>
          {" · "}
          <a href={d.links.recovery} target="_blank" rel="noopener noreferrer">{pick({ zh: "回收執行紀錄", en: "recovery run" })}</a>
        </p>
        <p className="job-id">{pick({ zh: "硬體工作", en: "hardware job" })}: <code>{d.job_id}</code></p>
      </footer>
    </main>
  );
}
