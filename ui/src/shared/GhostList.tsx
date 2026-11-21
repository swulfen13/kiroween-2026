import { KIND_LABEL } from './theme'
import type { Ghost } from './types'

const STATUS_ICON = { haunting: '👻', banished: '✨', unbanishable: '⛓️' } as const

export function GhostList({ ghosts }: { ghosts: Ghost[] }) {
  const order = { haunting: 0, unbanishable: 1, banished: 2 } as const
  const sorted = [...ghosts].sort((a, b) => order[a.status] - order[b.status] || b.severity - a.severity)
  if (!sorted.length) return <div style={{ fontSize: 13, opacity: 0.6 }}>No ghosts. This repo rests in peace. 🌱</div>
  return (
    <ul style={{ listStyle: 'none', margin: 0, padding: 0 }}>
      {sorted.map(g => (
        <li key={g.id} style={{ padding: '8px 0', borderBottom: '1px solid #ffffff12', opacity: g.status === 'banished' ? 0.55 : 1 }}>
          <div style={{ fontSize: 13 }}>
            {STATUS_ICON[g.status]} <strong>{KIND_LABEL[g.kind] ?? g.kind}</strong> · {g.title}
            <span style={{ opacity: 0.6 }}> {'●'.repeat(g.severity)}</span>
          </div>
          {g.evidence && g.status !== 'banished' && (
            <pre style={{ fontSize: 11, opacity: 0.7, whiteSpace: 'pre-wrap', margin: '4px 0 0', maxHeight: 120, overflow: 'auto' }}>{g.evidence}</pre>
          )}
        </li>
      ))}
    </ul>
  )
}
