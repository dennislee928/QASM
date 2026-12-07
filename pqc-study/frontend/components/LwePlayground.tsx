"use client";

import { useMemo, useState } from "react";
import { useI18n } from "@/lib/i18n/I18nProvider";
import type { Key } from "@/lib/i18n/dict";
import { clampParams, failureRate, LWE_LIMITS, runLwe, type LweParams, type LweRun } from "@/lib/lwe";

const PRESETS: { key: Key; p: LweParams }[] = [
  { key: "lwe.preset.default", p: { n: 4, q: 97, E: 2, m: 8 } },
  { key: "lwe.preset.noisy", p: { n: 4, q: 97, E: 12, m: 12 } },
  { key: "lwe.preset.noNoise", p: { n: 4, q: 97, E: 0, m: 8 } },
  { key: "lwe.preset.kyberQ", p: { n: 8, q: 3329, E: 2, m: 16 } },
];

const MC_TRIALS = 1000;

function NumField({
  label,
  help,
  value,
  min,
  max,
  onChange,
}: {
  label: string;
  help?: string;
  value: number;
  min: number;
  max: number;
  onChange: (v: number) => void;
}) {
  // Draft text so typing "3329" isn't clamped to 17 after the first keystroke.
  const [draft, setDraft] = useState<string | null>(null);
  const commit = (s: string) => {
    const v = Number(s);
    if (s.trim() !== "" && Number.isFinite(v)) onChange(v);
    setDraft(null);
  };
  return (
    <label className="field">
      <span className="field-label">{label}</span>
      <div className="field-row">
        <input
          type="range"
          min={min}
          max={max}
          value={value}
          onChange={(e) => onChange(Number(e.target.value))}
        />
        <input
          type="number"
          min={min}
          max={max}
          value={draft ?? value}
          onChange={(e) => {
            const s = e.target.value;
            const v = Number(s);
            if (s !== "" && v >= min && v <= max) {
              onChange(v);
              setDraft(null);
            } else {
              setDraft(s);
            }
          }}
          onBlur={(e) => commit(e.target.value)}
          onKeyDown={(e) => e.key === "Enter" && commit((e.target as HTMLInputElement).value)}
        />
      </div>
      {help && <span className="field-help">{help}</span>}
    </label>
  );
}

/** Z_q drawn as a ring: green arc decodes to 0, purple arc decodes to 1. */
function Ring({ run }: { run: LweRun }) {
  const { t } = useI18n();
  const { q } = run.params;
  const R = 90;
  const C = 110;
  const pt = (x: number, r = R): [number, number] => {
    const a = (2 * Math.PI * x) / q - Math.PI / 2;
    return [C + r * Math.cos(a), C + r * Math.sin(a)];
  };
  const arc = (from: number, to: number) => {
    const [x0, y0] = pt(from);
    const [x1, y1] = pt(to);
    const large = (to - from) / q > 0.5 ? 1 : 0;
    return `M ${x0} ${y0} A ${R} ${R} 0 ${large} 1 ${x1} ${y1}`;
  };
  const th = run.threshold;
  const [wx, wy] = pt(run.w);
  const [ix, iy] = pt(run.ideal);
  const [l0x, l0y] = pt(0, R + 16);
  const [lhx, lhy] = pt(Math.floor(q / 2), R + 16);

  return (
    <figure className="ring">
      <svg viewBox="0 0 220 220" width="100%" style={{ maxWidth: 280 }} role="img" aria-label={t("lwe.ring.title")}>
        <path d={arc(-th - 0.5, th + 0.5)} stroke="#00ff88" strokeWidth={14} fill="none" opacity={0.55} />
        <path d={arc(th + 0.5, q - th - 0.5)} stroke="#a855f7" strokeWidth={14} fill="none" opacity={0.55} />
        <text x={l0x} y={l0y} fill="#aaa" fontSize={10} textAnchor="middle" dominantBaseline="middle">0</text>
        <text x={lhx} y={lhy} fill="#aaa" fontSize={10} textAnchor="middle" dominantBaseline="middle">⌊q/2⌋</text>
        <line x1={C} y1={C} x2={ix} y2={iy} stroke="#ffffff" strokeDasharray="3 3" opacity={0.6} />
        <circle cx={ix} cy={iy} r={6} fill="none" stroke="#ffffff" strokeWidth={2} />
        <line x1={C} y1={C} x2={wx} y2={wy} stroke={run.correct ? "#00d4ff" : "#ff4d4d"} strokeWidth={2} />
        <circle cx={wx} cy={wy} r={5} fill={run.correct ? "#00d4ff" : "#ff4d4d"} />
        <text x={C} y={C - 4} fill="#ededed" fontSize={13} textAnchor="middle">w = {run.w}</text>
        <text x={C} y={C + 14} fill="#aaa" fontSize={10} textAnchor="middle">q = {q}</text>
      </svg>
      <figcaption className="ring-legend">
        <span><i style={{ background: "#00ff88" }} />{t("lwe.ring.zero")}</span>
        <span><i style={{ background: "#a855f7" }} />{t("lwe.ring.one")}</span>
        <span><i className="hollow" />{t("lwe.ring.ideal")}</span>
        <span><i style={{ background: run.correct ? "#00d4ff" : "#ff4d4d" }} />{t("lwe.ring.w")}</span>
      </figcaption>
    </figure>
  );
}

const vec = (v: number[]) => `(${v.join(", ")})`;

export default function LwePlayground() {
  const { t } = useI18n();
  const [params, setParams] = useState<LweParams>(PRESETS[0].p);
  const [bit, setBit] = useState<0 | 1>(1);
  const [seed, setSeed] = useState(42);
  const [mc, setMc] = useState<{ failures: number; trials: number; forKey: string } | null>(null);

  const p = clampParams(params);
  const run = useMemo(() => runLwe(p, bit, seed), [p.n, p.q, p.E, p.m, bit, seed]); // eslint-disable-line react-hooks/exhaustive-deps
  const paramKey = `${p.n}/${p.q}/${p.E}/${p.m}`;
  const mcCurrent = mc && mc.forKey === paramKey ? mc : null;

  const set = (k: keyof LweParams) => (v: number) => setParams((prev) => clampParams({ ...prev, [k]: v }));
  const k = run.selected.filter(Boolean).length;
  const absNoise = Math.abs(run.noiseSum);
  const spaceExp = Math.round(p.n * Math.log10(p.q));

  return (
    <section className="lwe">
      <p>{t("lwe.intro")}</p>
      <div className="note">{t("lwe.secretWarn")}</div>

      <div className="card">
        <div className="controls compact">
          <span className="field-label">{t("lwe.presets")}:</span>
          {PRESETS.map((pr) => (
            <button
              key={pr.key}
              className={paramKey === `${pr.p.n}/${pr.p.q}/${pr.p.E}/${pr.p.m}` ? "active" : ""}
              onClick={() => setParams(pr.p)}
            >
              {t(pr.key)}
            </button>
          ))}
        </div>

        <div className="field-grid">
          <NumField label={t("lwe.n")} help={t("lwe.n.help")} value={p.n} min={LWE_LIMITS.n[0]} max={LWE_LIMITS.n[1]} onChange={set("n")} />
          <NumField label={t("lwe.q")} help={t("lwe.q.help")} value={p.q} min={LWE_LIMITS.q[0]} max={LWE_LIMITS.q[1]} onChange={set("q")} />
          <NumField label={t("lwe.E")} help={t("lwe.E.help")} value={p.E} min={0} max={Math.floor(p.q / 4)} onChange={set("E")} />
          <NumField label={t("lwe.m")} help={t("lwe.m.help")} value={p.m} min={LWE_LIMITS.m[0]} max={LWE_LIMITS.m[1]} onChange={set("m")} />
          <div className="field">
            <span className="field-label">{t("lwe.bit")}</span>
            <div className="controls compact">
              {([0, 1] as const).map((b) => (
                <button key={b} className={bit === b ? "active" : ""} onClick={() => setBit(b)}>
                  {b}
                </button>
              ))}
            </div>
          </div>
          <label className="field">
            <span className="field-label">{t("lwe.seed")}</span>
            <div className="field-row">
              <input
                type="number"
                value={seed}
                onChange={(e) => setSeed(Math.max(0, Math.floor(Number(e.target.value) || 0)))}
              />
              <button className="small-btn" onClick={() => setSeed(Math.floor(Math.random() * 1e6))}>
                {t("lwe.seed.random")}
              </button>
            </div>
          </label>
        </div>

        <div className={run.worstCase > run.threshold ? "note warn" : "note ok"}>
          {t(run.worstCase > run.threshold ? "lwe.warn.bound" : "lwe.ok.bound", {
            wc: run.worstCase,
            th: run.threshold,
          })}
        </div>
      </div>

      <div className="card">
        <h3>{t("lwe.keys.h3")}</h3>
        <p>
          {t("lwe.keys.s")}: <code>s = {vec(run.s)}</code>
        </p>
        <p className="muted">{t("lwe.keys.table")}</p>
        <div className="table-wrap">
          <table className="lwe-table">
            <thead>
              <tr>
                <th>{t("lwe.col.i")}</th>
                <th>{t("lwe.col.A")}</th>
                <th>{t("lwe.col.e")}</th>
                <th>{t("lwe.col.b")}</th>
                <th>{t("lwe.col.sel")}</th>
              </tr>
            </thead>
            <tbody>
              {run.A.map((row, i) => (
                <tr key={i} className={run.selected[i] ? "sel" : ""}>
                  <td>{i}</td>
                  <td><code>{vec(row)}</code></td>
                  <td>{run.e[i] > 0 ? `+${run.e[i]}` : run.e[i]}</td>
                  <td>{run.b[i]}</td>
                  <td>{run.selected[i] ? "✓" : ""}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        <h3>{t("lwe.enc.h3")}</h3>
        <p className="muted">{t("lwe.enc.desc")}</p>
        <p>
          <code>u = {vec(run.u)}</code>, <code>v = {run.v}</code>
        </p>

        <h3>{t("lwe.dec.h3")}</h3>
        <p>
          <code>u·s mod q = {run.us}</code>, <code>w = v − u·s mod q = {run.w}</code>, <code>⌊q/4⌋ = {run.threshold}</code>
        </p>
        <div className={run.correct ? "result ok" : "result bad"}>
          {t(run.correct ? "lwe.result.correct" : "lwe.result.wrong", { d: run.decrypted, bit })}
        </div>
      </div>

      <div className="card explain-grid">
        <div>
          <h3>{t("lwe.ring.title")}</h3>
          <Ring run={run} />
        </div>
        <div>
          <h3>{t("lwe.explain.h3")}</h3>
          <ol className="explain">
            <li>{t("lwe.explain.step1", { v: run.v, us: run.us, w: run.w })}</li>
            <li>{t("lwe.explain.step2", { ideal: run.ideal, ns: run.noiseSum, k })}</li>
            <li>
              {p.E === 0
                ? t("lwe.explain.noNoise")
                : t(run.correct ? "lwe.explain.ok" : "lwe.explain.fail", { abs: absNoise, th: run.threshold })}
            </li>
            <li>{t("lwe.explain.security", { n: p.n, space: `10^${spaceExp}` })}</li>
          </ol>
        </div>
      </div>

      <div className="card">
        <h3>{t("lwe.mc.h3")}</h3>
        <p className="muted">{t("lwe.mc.desc")}</p>
        <div className="controls compact">
          <button
            onClick={() =>
              setMc({ ...failureRate(p, MC_TRIALS, seed), forKey: paramKey })
            }
          >
            {t("lwe.mc.run", { n: MC_TRIALS })}
          </button>
        </div>
        {mcCurrent && (
          <>
            <p>
              <strong>
                {t("lwe.mc.result", {
                  f: mcCurrent.failures,
                  t: mcCurrent.trials,
                  p: ((100 * mcCurrent.failures) / mcCurrent.trials).toFixed(1),
                })}
              </strong>
            </p>
            <div className="bar">
              <div style={{ width: `${(100 * mcCurrent.failures) / mcCurrent.trials}%` }} />
            </div>
            <p className="muted">{t(mcCurrent.failures === 0 ? "lwe.mc.zero" : "lwe.mc.some")}</p>
          </>
        )}
      </div>
    </section>
  );
}
