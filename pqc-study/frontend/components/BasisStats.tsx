"use client";

import { useMemo, useState } from "react";
import { useI18n } from "@/lib/i18n/I18nProvider";
import { makeRng } from "@/lib/lwe";
import {
  babai, closestPoint, det, dist, hadamardRatio, norm, pairAngles, sameLattice,
  type Basis, type Vec,
} from "@/lib/lattice";

const TRIALS = 200;
const fmt = (x: number, d = 2) => (Number.isInteger(x) ? String(x) : x.toFixed(d));
const pt = (v: Vec | null) => (v ? `(${v.map((x) => fmt(x)).join(", ")})` : "—");

export default function BasisStats({ basis, good }: { basis: Basis; good: Basis }) {
  const { t } = useI18n();
  const [round, setRound] = useState(1);

  const n = basis.length;
  const D = det(basis);
  const same = sameLattice(good, basis);

  const babaiStats = useMemo(() => {
    if (D === 0) return null;
    const rng = makeRng(round * 7919 + n);
    const scale = n === 3 ? 4 : 6; // targets inside the visible window
    let hitGood = 0;
    let hitCur = 0;
    let example: { t: Vec; c: Vec | null; g: Vec | null; b: Vec | null } | null = null;
    for (let i = 0; i < TRIALS; i++) {
      const tgt = Array.from({ length: n }, () => (rng() * 2 - 1) * scale);
      // True closest point: brute force in a reduced basis of the same lattice.
      const ref = same ? good : basis;
      const c = closestPoint(ref, tgt, same ? undefined : n === 3 ? 5 : 12);
      const g = same ? babai(good, tgt) : null;
      const b = babai(basis, tgt);
      if (c && g && dist(c, g) < 1e-9) hitGood++;
      if (c && b && dist(c, b) < 1e-9) hitCur++;
      if (!example && c && b && dist(c, b) > 1e-9) example = { t: tgt, c, g, b };
    }
    return { hitGood, hitCur, example };
  }, [basis, good, same, D, n, round]);

  const lengths = basis.map((v) => fmt(norm(v))).join(", ");
  const angles = pairAngles(basis)
    .map(([i, j, a]) => `∠b${i + 1}b${j + 1} = ${fmt(a, 1)}°`)
    .join(", ");

  const rows: { label: string; value: string; why: string }[] = [
    { label: t("stats.len"), value: lengths, why: t("stats.len.why") },
    { label: t("stats.angle"), value: angles, why: t("stats.angle.why") },
    { label: t(n === 3 ? "stats.det3" : "stats.det"), value: fmt(Math.abs(D)), why: t("stats.det.why") },
    { label: t("stats.hr"), value: fmt(hadamardRatio(basis), 3), why: t("stats.hr.why") },
    { label: t("stats.same"), value: same ? "✓" : "✗", why: t(same ? "stats.same.yes" : "stats.same.no") },
  ];

  const pctGood = babaiStats ? (100 * babaiStats.hitGood) / TRIALS : 0;
  const pctCur = babaiStats ? (100 * babaiStats.hitCur) / TRIALS : 0;
  const ex = babaiStats?.example;

  return (
    <div className="card">
      <h3>{t("stats.h3")}</h3>
      <table className="stats-table">
        <tbody>
          {rows.map((r) => (
            <tr key={r.label}>
              <th>{r.label}</th>
              <td className="num">{r.value}</td>
              <td className="muted">{r.why}</td>
            </tr>
          ))}
        </tbody>
      </table>

      {babaiStats && (
        <>
          <h4>{t("stats.babai.h4")}</h4>
          <p className="muted">{t("stats.babai.desc", { trials: TRIALS })}</p>
          {same && (
            <div className="meter">
              <span>{t("stats.babai.good")}</span>
              <div className="bar good"><div style={{ width: `${pctGood}%` }} /></div>
              <strong>{fmt(pctGood, 1)}%</strong>
            </div>
          )}
          <div className="meter">
            <span>{t("stats.babai.current")}</span>
            <div className="bar"><div style={{ width: `${pctCur}%` }} /></div>
            <strong>{fmt(pctCur, 1)}%</strong>
          </div>
          {ex && same && (
            <p className="muted">
              {t("stats.babai.example", {
                t: pt(ex.t), c: pt(ex.c), g: pt(ex.g), b: pt(ex.b),
                dg: ex.g ? fmt(dist(ex.g, ex.t)) : "—",
                db: ex.b ? fmt(dist(ex.b, ex.t)) : "—",
              })}
            </p>
          )}
          <p>
            {t(
              same
                ? pctCur >= pctGood - 5 ? "stats.babai.verdict.good" : "stats.babai.verdict.bad"
                : pctCur >= 90 ? "stats.babai.verdict.good" : "stats.babai.verdict.other"
            )}
          </p>
          <div className="controls compact">
            <button onClick={() => setRound((r) => r + 1)}>{t("stats.rerun")}</button>
          </div>
        </>
      )}
    </div>
  );
}
