import type { TimelineEvent } from './types'

const ICON: Record<TimelineEvent['kind'], string> = {
  summoned: '🕯️', seance: '🔮', commit: '👻', rejected: '⛓️', no_change: '💤', stopped: '🌅',
}

export function Timeline({ timeline }: { timeline: TimelineEvent[] }) {
  return (
    <ol style={{ listStyle: 'none', margin: 0, padding: 0 }}>
      {[...timeline].reverse().map((e, i) => (
        <li key={i} style={{ display: 'flex', gap: 10, padding: '8px 0', borderBottom: '1px solid #ffffff12', opacity: e.kind === 'rejected' || e.kind === 'no_change' ? 0.55 : 1 }}>
          <span style={{ width: 22 }}>{ICON[e.kind]}</span>
          <div style={{ flex: 1, minWidth: 0 }}>
            <div style={{ fontSize: 13 }}>
              {e.link ? <a href={e.link} target="_blank" rel="noreferrer" style={{ color: '#c4b5fd' }}>{e.message}</a> : e.message}
            </div>
            <div style={{ fontSize: 11, opacity: 0.6 }}>
              {new Date(e.ts).toLocaleString()} · vitality {e.score}{e.sha ? ` · ${e.sha.slice(0, 7)}` : ''}
            </div>
          </div>
        </li>
      ))}
    </ol>
  )
}
