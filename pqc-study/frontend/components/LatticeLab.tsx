"use client";

import { useState } from "react";
import dynamic from "next/dynamic";
import { useI18n } from "@/lib/i18n/I18nProvider";
import { applyUnimodular, det, type Basis2 } from "@/lib/lattice";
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

export default function LatticeLab({ good, bad }: { good: Basis2; bad: Basis2 }) {
  const { t } = useI18n();
  const [mode, setMode] = useState<Mode>("good");
  const [custom, setCustom] = useState<Basis2>(bad);
  const [U, setU] = useState<Basis2>([[5, 3], [3, 2]]);

  const basis: Basis2 = mode === "good" ? good : mode === "bad" ? bad : custom;
  const degenerate = det(basis) === 0;
  const detU = det(U);

  const setCell = (B: Basis2, r: 0 | 1, c: 0 | 1, v: number): Basis2 => {
    const next: Basis2 = [[...B[0]], [...B[1]]];
    next[r][c] = v;
    return next;
  };

  return (
    <>
      <div className="controls">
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
            {([0, 1] as const).map((r) => (
              <div key={r} className="vec-input">
                <span className={r === 0 ? "c-b1" : "c-b2"}>{t(r === 0 ? "lat.custom.b1" : "lat.custom.b2")}</span>
                <IntInput label={`b${r + 1}x`} value={custom[r][0]} onChange={(v) => setCustom(setCell(custom, r, 0, v))} />
                <IntInput label={`b${r + 1}y`} value={custom[r][1]} onChange={(v) => setCustom(setCell(custom, r, 1, v))} />
              </div>
            ))}
            <div className="vec-input">
              <span>{t("lat.custom.U")}</span>
              <div className="u-grid">
                {([0, 1] as const).flatMap((r) =>
                  ([0, 1] as const).map((c) => (
                    <IntInput key={`${r}${c}`} label={`U${r}${c}`} value={U[r][c]} onChange={(v) => setU(setCell(U, r, c, v))} />
                  ))
                )}
              </div>
              <button className="small-btn" onClick={() => setCustom(applyUnimodular(U, good))}>
                {t("lat.custom.applyU")}
              </button>
            </div>
          </div>
          {Math.abs(detU) !== 1 && <div className="note warn">{t("lat.custom.Ubad", { d: detU })}</div>}
          {degenerate && <div className="note warn">{t("lat.custom.degenerate")}</div>}
        </div>
      )}

      <div className="legend">
        <div className="legend-item"><div className="legend-color" style={{ background: "#00ff88" }} /><span>{t("lat.legend.b1")}</span></div>
        <div className="legend-item"><div className="legend-color" style={{ background: "#ff6600" }} /><span>{t("lat.legend.b2")}</span></div>
        <div className="legend-item"><div className="legend-color" style={{ background: "#ffffff" }} /><span>{t("lat.legend.points")}</span></div>
        <div className="legend-item"><div className="legend-color" style={{ background: "rgba(0,212,255,0.3)" }} /><span>{t("lat.legend.para")}</span></div>
      </div>

      <div className="scene-container">
        {!degenerate && <LatticeScene basis={basis} highlightBad={mode !== "good"} />}
      </div>

      <div className="caption">{t("lat.caption")}</div>

      {!degenerate && <BasisStats basis={basis} good={good} />}

      <div className="card">
        <h3 className="card-h">{t("why.h3")}</h3>
        <p>{t("why.p1")}</p>
        <p>{t("why.p2")}</p>
      </div>
    </>
  );
}
