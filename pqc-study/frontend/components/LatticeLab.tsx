"use client";

import { useState } from "react";
import dynamic from "next/dynamic";
import { useI18n } from "@/lib/i18n/I18nProvider";
import { applyUnimodular, BAD3, det, GOOD3, U2, U3, VECTOR_COLORS, type Basis } from "@/lib/lattice";
import BasisStats from "./BasisStats";

const LatticeScene = dynamic(() => import("./LatticeScene"), {
  ssr: false,
  loading: () => <SceneLoading />,
});

function SceneLoading() {
  const { t } = useI18n();
  return <div className="scene-loading">{t("loading3d")}</div>;
}

type Mode = "good" | "bad" | "custom";
type Dim = 2 | 3;

const AXES = ["x", "y", "z"];

function IntInput({ value, onChange, label }: { value: number; onChange: (v: number) => void; label: string }) {
  return (
    <input
      type="number"
      className="int-input"
      aria-label={label}
      value={value}
      step={1}
      onChange={(e) => {
        const v = Math.round(Number(e.target.value));
        if (Number.isFinite(v) && Math.abs(v) <= 50) onChange(v);
      }}
    />
  );
}

const setCell = (B: Basis, r: number, c: number, v: number): Basis =>
  B.map((row, i) => (i === r ? row.map((x, j) => (j === c ? v : x)) : [...row]));

export default function LatticeLab({ good2, bad2 }: { good2: Basis; bad2: Basis }) {
  const { t } = useI18n();
  const [dim, setDim] = useState<Dim>(2);
  const [mode, setMode] = useState<Mode>("good");
  const [custom, setCustom] = useState<Record<Dim, Basis>>({ 2: bad2, 3: BAD3 });
  const [U, setU] = useState<Record<Dim, Basis>>({ 2: U2, 3: U3 });

  const good = dim === 2 ? good2 : GOOD3;
  const bad = dim === 2 ? bad2 : BAD3;
  const basis = mode === "good" ? good : mode === "bad" ? bad : custom[dim];
  const degenerate = det(basis) === 0;
  const detU = det(U[dim]);

  return (
    <>
      <div className="controls">
        <div className="seg" role="group" aria-label={t("lat.dim.label")}>
          {([2, 3] as Dim[]).map((d) => (
            <button key={d} className={dim === d ? "active" : ""} aria-pressed={dim === d} onClick={() => setDim(d)}>
              {t(d === 2 ? "lat.dim.2" : "lat.dim.3")}
            </button>
          ))}
        </div>
        {(["good", "bad", "custom"] as Mode[]).map((m) => (
          <button key={m} className={mode === m ? "active" : ""} onClick={() => setMode(m)}>
            {t(`lat.mode.${m}`)}
          </button>
        ))}
      </div>

      {mode === "custom" && (
        <div className="card custom-basis">
          <p className="muted">{t("lat.custom.hint")}</p>
          <div className="matrix-row">
            <div className="vec-input">
              {custom[dim].map((row, r) => (
                <div key={r} className="vec-line">
                  <span style={{ color: VECTOR_COLORS[r], fontWeight: 600, minWidth: "1.8rem" }}>b{r + 1}</span>
                  {row.map((x, c) => (
                    <IntInput
                      key={c}
                      label={`b${r + 1}${AXES[c]}`}
                      value={x}
                      onChange={(v) => setCustom({ ...custom, [dim]: setCell(custom[dim], r, c, v) })}
                    />
                  ))}
                </div>
              ))}
            </div>
            <div className="vec-input">
              <span>{t("lat.custom.U", { n: dim })}</span>
              <div className="u-grid" style={{ gridTemplateColumns: `repeat(${dim}, 4rem)` }}>
                {U[dim].flatMap((row, r) =>
                  row.map((x, c) => (
                    <IntInput
                      key={`${r}${c}`}
                      label={`U${r}${c}`}
                      value={x}
                      onChange={(v) => setU({ ...U, [dim]: setCell(U[dim], r, c, v) })}
                    />
                  ))
                )}
              </div>
              <button className="small-btn" onClick={() => setCustom({ ...custom, [dim]: applyUnimodular(U[dim], good) })}>
                {t("lat.custom.applyU")}
              </button>
            </div>
          </div>
          {Math.abs(detU) !== 1 && <div className="note warn">{t("lat.custom.Ubad", { d: detU })}</div>}
          {degenerate && <div className="note warn">{t("lat.custom.degenerate")}</div>}
        </div>
      )}

      <div className="legend">
        {basis.map((_, i) => (
          <div key={i} className="legend-item">
            <div className="legend-color" style={{ background: VECTOR_COLORS[i] }} />
            <span>{t("lat.legend.vec", { i: i + 1 })}</span>
          </div>
        ))}
        <div className="legend-item"><div className="legend-color" style={{ background: "#ffffff" }} /><span>{t("lat.legend.points")}</span></div>
        <div className="legend-item"><div className="legend-color" style={{ background: "rgba(0,212,255,0.3)" }} /><span>{t("lat.legend.para")}</span></div>
      </div>

      {dim === 3 && <p className="muted">{t("lat.dim.hint3")}</p>}

      <div className="scene-container">
        {!degenerate && <LatticeScene basis={basis} highlightBad={mode !== "good"} />}
      </div>

      <div className="caption">{t("lat.caption")}</div>

      {!degenerate && <BasisStats basis={basis} good={good} />}

      <div className="card">
        <h3 className="card-h">{t("why.h3")}</h3>
        <p>{t(dim === 2 ? "why.p1" : "why.p1_3")}</p>
        <p>{t(dim === 2 ? "why.p2" : "why.p2_3")}</p>
      </div>
    </>
  );
}
