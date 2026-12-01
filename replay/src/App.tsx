import { useEffect, useState } from 'react'
import { GhostGuide } from '../../ui/src/shared/GhostGuide'
import { GhostList } from '../../ui/src/shared/GhostList'
import { repoMessage } from '../../ui/src/shared/guide'
import { STATE_LOOK } from '../../ui/src/shared/theme'
import { Timeline } from '../../ui/src/shared/Timeline'
import { Tombstone } from '../../ui/src/shared/Tombstone'
import { stateOf, type RepoDetail, type RepoSummary } from '../../ui/src/shared/types'
import { VitalityChart } from '../../ui/src/shared/VitalityChart'
import { REPO_URL, VIDEO_URL } from './config'

const slugFromHash = () => decodeURIComponent(location.hash.match(/^#\/repo\/(.+)$/)?.[1] ?? '') || null

export function App() {
  const [repos, setRepos] = useState<RepoSummary[] | null>(null)
  const [slug, setSlug] = useState<string | null>(slugFromHash())
  const [detail, setDetail] = useState<RepoDetail | null>(null)

  useEffect(() => {
    fetch('data/index.json').then(r => r.json()).then(setRepos).catch(() => setRepos([]))
    const onHash = () => setSlug(slugFromHash())
    addEventListener('hashchange', onHash)
    return () => removeEventListener('hashchange', onHash)
  }, [])

  useEffect(() => {
    setDetail(null)
    if (slug && /^[a-z0-9][a-z0-9._-]*$/.test(slug)) {
      fetch(`data/repos/${slug}.json`).then(r => r.json()).then(setDetail).catch(() => setDetail(null))
    }
  }, [slug])

  if (slug && detail) {
    const state = stateOf(detail.best_score)
    const look = STATE_LOOK[state]
    const start = detail.timeline[0]?.score ?? 0
    const commits = detail.timeline.filter(e => e.kind === 'commit').length
    return (
      <div className="wrap">
        <button className="back" onClick={() => (location.hash = '')}>← All replays</button>
        <div className="hero">
          <h1>{look.icon} {detail.slug}</h1>
          <p>
            Vitality <strong>{start}</strong> → <strong style={{ color: look.color }}>{detail.best_score}</strong> in {commits} reversible 👻 commits.{' '}
            <a href={detail.url} target="_blank" rel="noreferrer">Original repo ↗</a>
          </p>
        </div>
        <section className="panel"><GhostGuide message={repoMessage({ score: detail.best_score, ghosts: detail.ghosts })} /></section>
        <section className="panel"><h2>Vitality</h2><VitalityChart timeline={detail.timeline} /></section>
        <section className="panel"><h2>Séance report</h2><GhostList ghosts={detail.ghosts} /></section>
        <section className="panel"><h2>What happened in the night</h2><Timeline timeline={detail.timeline} /></section>
      </div>
    )
  }

  return (
    <div className="wrap">
      <header className="hero">
        <h1>👻 Poltergeist</h1>
        <p>
          Poltergeist is a Kiro Crew agent that haunts abandoned Python repositories at night and brings them back to life.
          It works only on a copy, runs every line of foreign code inside a locked-down Docker sandbox, and commits each fix
          separately – a guard in code, not the model, decides what stays. These are replays of real runs.
        </p>
        <div style={{ margin: '22px 0 6px' }}>
          <GhostGuide message={{ mood: 'mischief', text: repos?.length ? 'Pick a tombstone and watch what I did last night – every step is a real commit you can check on GitHub.' : 'No replays yet. I am still out haunting – come back after the next full moon.' }} />
        </div>
        <div className="links">
          {REPO_URL && <a href={REPO_URL} target="_blank" rel="noreferrer">Source on GitHub ↗</a>}
          {VIDEO_URL && <a href={VIDEO_URL} target="_blank" rel="noreferrer">Demo video ↗</a>}
        </div>
      </header>
      {repos === null ? (
        <p className="empty">Listening for ghosts…</p>
      ) : repos.length === 0 ? (
        <p className="empty">No replays yet – the first séances are being held. 🕯️</p>
      ) : (
        <div className="grid">
          {repos.map(r => <Tombstone key={r.slug} repo={r} onOpen={() => (location.hash = `#/repo/${r.slug}`)} />)}
        </div>
      )}
      <footer>Built for Kiroween 2026 with Kiro (specs, steering, hooks) · runs as a Kiro Crew app · MIT licensed</footer>
    </div>
  )
}
