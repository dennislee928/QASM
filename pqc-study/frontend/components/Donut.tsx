"use client";

export interface Segment {
  label: string;
  value: number;
  color: string;
}

interface Props {
  segments: Segment[];
  size?: number;
  thickness?: number;
  /** Centre caption, e.g. the total. */
  centerTop?: string;
  centerBottom?: string;
}

/**
 * A minimal donut chart (inline SVG, no dependency). Useful for showing a
 * near-uniform split — equal arcs read instantly as "no concentration".
 */
export default function Donut({
  segments,
  size = 200,
  thickness = 34,
  centerTop,
  centerBottom,
}: Props) {
  const total = segments.reduce((s, x) => s + x.value, 0) || 1;
  const r = (size - thickness) / 2;
  const c = size / 2;
  const circ = 2 * Math.PI * r;
  let offset = 0;

  return (
    <svg
      className="chart donut"
      viewBox={`0 0 ${size} ${size}`}
      role="img"
      aria-label={"Donut chart: " + segments.map((s) => `${s.label} ${s.value}`).join(", ")}
    >
      <circle cx={c} cy={c} r={r} fill="none" stroke="var(--border)" strokeWidth={thickness} />
      {segments.map((s) => {
        const frac = s.value / total;
        const dash = frac * circ;
        const el = (
          <circle
            key={s.label}
            cx={c}
            cy={c}
            r={r}
            fill="none"
            stroke={s.color}
            strokeWidth={thickness}
            strokeDasharray={`${dash} ${circ - dash}`}
            strokeDashoffset={-offset}
            transform={`rotate(-90 ${c} ${c})`}
          >
            <title>{`${s.label}: ${s.value} (${(frac * 100).toFixed(1)}%)`}</title>
          </circle>
        );
        offset += dash;
        return el;
      })}
      {centerTop && (
        <text x={c} y={c - 2} className="donut-center-top" textAnchor="middle">
          {centerTop}
        </text>
      )}
      {centerBottom && (
        <text x={c} y={c + 18} className="donut-center-bottom" textAnchor="middle">
          {centerBottom}
        </text>
      )}
    </svg>
  );
}
