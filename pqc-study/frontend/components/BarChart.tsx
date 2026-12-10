"use client";

export interface Bar {
  label: string;
  value: number;
  color?: string;
  /** Optional caption under the value (e.g. a percentage). */
  sub?: string;
}

interface Props {
  bars: Bar[];
  /** Optional dashed reference line (e.g. the uniform-noise baseline). */
  baseline?: { value: number; label: string };
  height?: number;
  /** Format the value printed above each bar. */
  format?: (v: number) => string;
}

/**
 * A minimal, dependency-free vertical bar chart drawn as inline SVG.
 * Bars scale to the largest value (or the baseline, whichever is larger).
 */
export default function BarChart({ bars, baseline, height = 220, format = String }: Props) {
  const pad = { top: 24, bottom: 36, left: 8, right: 8 };
  const w = 100; // viewBox units per bar slot, so total width scales with bar count
  const slot = w;
  const totalW = bars.length * slot;
  const plotH = height - pad.top - pad.bottom;
  const max = Math.max(...bars.map((b) => b.value), baseline?.value ?? 0, 1);
  const y = (v: number) => pad.top + plotH * (1 - v / max);
  const barW = slot * 0.56;

  return (
    <svg
      className="chart"
      viewBox={`0 0 ${totalW} ${height}`}
      role="img"
      aria-label={"Bar chart: " + bars.map((b) => `${b.label} ${format(b.value)}`).join(", ")}
    >
      {baseline && (
        <g>
          <line
            x1={0}
            x2={totalW}
            y1={y(baseline.value)}
            y2={y(baseline.value)}
            className="chart-baseline"
          />
          <text x={2} y={pad.top - 10} className="chart-baseline-label" textAnchor="start">
            ┄ {baseline.label}
          </text>
        </g>
      )}
      {bars.map((b, i) => {
        const cx = i * slot + slot / 2;
        const top = y(b.value);
        return (
          <g key={b.label}>
            <rect
              x={cx - barW / 2}
              y={top}
              width={barW}
              height={pad.top + plotH - top}
              rx={4}
              fill={b.color ?? "var(--accent)"}
            />
            <text x={cx} y={top - 7} className="chart-value" textAnchor="middle">
              {format(b.value)}
            </text>
            <text x={cx} y={height - 16} className="chart-label" textAnchor="middle">
              {b.label}
            </text>
            {b.sub && (
              <text x={cx} y={height - 3} className="chart-sub" textAnchor="middle">
                {b.sub}
              </text>
            )}
          </g>
        );
      })}
    </svg>
  );
}
