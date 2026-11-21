import { STATE_LOOK } from './theme'
import type { RepoSummary } from './types'

export function Tombstone({ repo, onOpen }: { repo: RepoSummary; onOpen?: () => void }) {
  const look = STATE_LOOK[repo.state]
  return (
    <button
      onClick={onOpen}
      style={{
        textAlign: 'left', cursor: onOpen ? 'pointer' : 'default', width: '100%',
        borderRadius: '48px 48px 10px 10px', padding: '22px 18px 16px',
        border: `1px solid ${look.color}55`, background: 'rgba(20,18,28,0.85)',
        boxShadow: `0 0 24px ${look.glow}`, color: '#e8e6f0', fontFamily: 'inherit',
      }}
      aria-label={`${repo.slug}: ${look.label}, vitality ${repo.score}`}
    >
      <div style={{ fontSize: 34, lineHeight: 1 }}>{look.icon}</div>
      <div style={{ marginTop: 10, fontWeight: 600, fontSize: 14, wordBreak: 'break-word' }}>{repo.slug}</div>
      <div style={{ display: 'flex', alignItems: 'baseline', gap: 6, marginTop: 8 }}>
        <span style={{ fontSize: 30, fontWeight: 700, color: look.color }}>{repo.score}</span>
        <span style={{ fontSize: 12, opacity: 0.6 }}>/ 100 vitality</span>
      </div>
      <div style={{ fontSize: 12, opacity: 0.75, marginTop: 4 }}>
        {look.label} · {repo.ghosts_open} ghost{repo.ghosts_open === 1 ? '' : 's'} haunting
        {repo.commits !== undefined ? ` · ${repo.commits} 👻 commits` : ''}
      </div>
    </button>
  )
}
