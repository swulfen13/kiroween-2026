import type { TimelineEvent } from './types'

/** Verlauf des Lebendigkeits-Werts über alle angenommenen Schritte (Beschwörung + Commits). */
export function VitalityChart({ timeline, height = 120 }: { timeline: TimelineEvent[]; height?: number }) {
  const pts = timeline.filter(e => e.kind === 'summoned' || e.kind === 'commit').map(e => e.score)
  if (pts.length < 2) return <div style={{ fontSize: 13, opacity: 0.6 }}>The vitality curve appears after the first 👻 commit.</div>
  const w = 600, pad = 8
  const x = (i: number) => pad + (i * (w - 2 * pad)) / (pts.length - 1)
  const y = (v: number) => pad + ((100 - v) * (height - 2 * pad)) / 100
  const line = pts.map((v, i) => `${i ? 'L' : 'M'}${x(i).toFixed(1)},${y(v).toFixed(1)}`).join(' ')
  const area = `${line} L${x(pts.length - 1)},${height - pad} L${x(0)},${height - pad} Z`
  return (
    <svg viewBox={`0 0 ${w} ${height}`} width="100%" role="img" aria-label={`Vitality from ${pts[0]} to ${pts[pts.length - 1]}`}>
      {[30, 80].map(t => (
        <line key={t} x1={pad} x2={w - pad} y1={y(t)} y2={y(t)} stroke="#ffffff22" strokeDasharray="4 4" />
      ))}
      <path d={area} fill="#a78bfa22" />
      <path d={line} fill="none" stroke="#a78bfa" strokeWidth={2.5} />
      {pts.map((v, i) => <circle key={i} cx={x(i)} cy={y(v)} r={3.5} fill={v >= 80 ? '#4ade80' : '#a78bfa'} />)}
    </svg>
  )
}
