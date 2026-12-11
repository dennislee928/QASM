"use client";

interface Props {
  /** Measured fraction in [0, 1]. */
  value: number;
  /** Ideal / reference fraction in [0, 1], drawn as a tick. */
  ideal: number;
  valueLabel: string;
  idealLabel: string;
}

/**
 * A horizontal 0–100% comparison bar: a filled track for the measured value and
 * a tick marking the ideal (noise-free) value. Inline SVG, no dependency.
 */
export default function Gauge({ value, ideal, valueLabel, idealLabel }: Props) {
  const W = 400;
  const H = 64;
  const trackY = 22;
  const trackH = 18;
  const x = (f: number) => Math.max(0, Math.min(1, f)) * W;

  return (
    <svg
      className="chart gauge"
      viewBox={`0 0 ${W} ${H}`}
      role="img"
      aria-label={`Measured ${(value * 100).toFixed(2)} percent versus ideal ${(ideal * 100).toFixed(0)} percent`}
    >
      <rect x={0} y={trackY} width={W} height={trackH} rx={9} fill="var(--border)" />
      <rect x={0} y={trackY} width={x(value)} height={trackH} rx={9} fill="var(--accent)" />
      {/* ideal marker */}
      <line x1={x(ideal)} x2={x(ideal)} y1={trackY - 8} y2={trackY + trackH + 8} className="gauge-tick" />
      <text x={Math.min(Math.max(x(ideal), 28), W - 28)} y={trackY - 11} className="chart-sub" textAnchor="middle">
        {idealLabel}
      </text>
      <text x={2} y={trackY + trackH + 18} className="chart-value" textAnchor="start">
        {valueLabel}
      </text>
    </svg>
  );
}
