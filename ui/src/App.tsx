import { useAppApi, useChatLauncher, useNotify } from '@kirocrew/app-sdk'
import { Btn, Card, CardTitle, Input, PageHeader } from '@kirocrew/app-sdk/ui'
import { useCallback, useEffect, useState } from 'react'
import { GhostGuide } from './shared/GhostGuide'
import { GhostList } from './shared/GhostList'
import { errorMessage, graveyardMessage, repoMessage, type GuideMessage } from './shared/guide'
import { STATE_LOOK } from './shared/theme'
import { Timeline } from './shared/Timeline'
import { Tombstone } from './shared/Tombstone'
import type { RepoDetail, RepoSummary } from './shared/types'
import { VitalityChart } from './shared/VitalityChart'

const API = '/apps/poltergeist/api'
const POLL_MS = 5000

export default function Poltergeist() {
  const api = useAppApi()
  const notify = useNotify()
  const { openChat } = useChatLauncher()
  const [repos, setRepos] = useState<RepoSummary[] | null>(null)
  const [selected, setSelected] = useState<string | null>(null)
  const [detail, setDetail] = useState<RepoDetail | null>(null)
  const [url, setUrl] = useState('')
  const [pending, setPending] = useState<string[]>([])
  const [oops, setOops] = useState<GuideMessage | null>(null)

  const load = useCallback(async () => {
    try {
      const list = await api.get<RepoSummary[]>(`${API}/repos`)
      setRepos(list)
      setOops(o => (o && o.text.includes('crystal ball') ? null : o))
      setPending(p => p.filter(s => !list.some(r => r.slug === s)))
      if (selected) setDetail(await api.get<RepoDetail>(`${API}/repos/${selected}`))
    } catch (e: any) {
      setOops(errorMessage(e?.status))
    }
  }, [api, selected])

  useEffect(() => {
    load()
    const t = setInterval(load, POLL_MS)
    return () => clearInterval(t)
  }, [load])

  const summon = async () => {
    try {
      const res = await api.post<{ ok: boolean; slug: string }>(`${API}/repos`, { url: url.trim() })
      setPending(p => [...p, res.slug])
      setUrl('')
      setOops(null)
      notify(`Summoning ${res.slug}…`, { type: 'info' })
    } catch (e: any) {
      setOops(errorMessage(e?.status))
    }
  }

  const haunt = (slug?: string) =>
    openChat({ agent: 'poltergeist', message: slug ? `Resurrect ${slug}.` : 'Resurrect every repo in the graveyard that is not alive yet.' })

  if (selected && detail) {
    const look = STATE_LOOK[detail.state ?? 'tomb']
    const commits = detail.timeline.filter(e => e.kind === 'commit').length
    return (
      <>
        <PageHeader title={`${look.icon} ${detail.slug}`} subtitle={`${look.label} · vitality ${detail.best_score}/100 · ${commits} 👻 commits`} />
        <div className="px-6 pb-8 overflow-y-auto flex-1 min-h-0" style={{ display: 'grid', gap: 14, alignContent: 'start' }}>
          <GhostGuide message={repoMessage({ score: detail.best_score, ghosts: detail.ghosts })} />
          <div style={{ display: 'flex', gap: 8 }}>
            <Btn onClick={() => { setSelected(null); setDetail(null) }}>← Graveyard</Btn>
            <Btn primary onClick={() => haunt(detail.slug)}>Haunt now</Btn>
            <a href={detail.url} target="_blank" rel="noreferrer" style={{ alignSelf: 'center', fontSize: 13 }}>Original repo ↗</a>
          </div>
          <Card><CardTitle>Vitality</CardTitle><VitalityChart timeline={detail.timeline} /></Card>
          <Card><CardTitle>Séance report</CardTitle><GhostList ghosts={detail.ghosts} /></Card>
          <Card><CardTitle>What happened in the night</CardTitle><Timeline timeline={detail.timeline} /></Card>
        </div>
      </>
    )
  }

  return (
    <>
      <PageHeader title="Graveyard" subtitle="Poltergeist haunts abandoned Python repos at night and brings them back to life – every change a reversible commit." />
      <div className="px-6 pb-8 overflow-y-auto flex-1 min-h-0" style={{ display: 'grid', gap: 14, alignContent: 'start' }}>
        <GhostGuide message={oops ?? graveyardMessage({ repos, pending })} />
        <Card>
          <CardTitle>Summon a repo</CardTitle>
          <div style={{ display: 'flex', gap: 8 }}>
            <Input value={url} onChange={(e: any) => setUrl(e.target.value)} placeholder="https://github.com/owner/repo" style={{ flex: 1 }}
              onKeyDown={(e: any) => e.key === 'Enter' && url.trim() && summon()} />
            <Btn primary onClick={summon} disabled={!url.trim()}>Summon</Btn>
            <Btn onClick={() => haunt()} disabled={!repos?.length}>Haunt all</Btn>
          </div>
          <p className="text-sm text-muted" style={{ marginTop: 8 }}>
            Poltergeist only ever works on a copy. The original repo is never touched.
          </p>
        </Card>
        {repos === null || (repos.length === 0 && pending.length === 0) ? null : (
          <div style={{ display: 'grid', gap: 16, gridTemplateColumns: 'repeat(auto-fill, minmax(190px, 1fr))' }}>
            {pending.map(s => (
              <div key={s} style={{ borderRadius: '48px 48px 10px 10px', padding: 22, border: '1px dashed #a78bfa66', opacity: 0.7 }}>
                🕯️ <strong>{s}</strong><div className="text-sm text-muted">Séance in progress…</div>
              </div>
            ))}
            {repos.map(r => <Tombstone key={r.slug} repo={r} onOpen={() => setSelected(r.slug)} />)}
          </div>
        )}
        <p className="text-sm text-muted" style={{ opacity: 0.7 }}>
          Built with Kiro: specs, steering and hooks in <code>/.kiro</code> · runs as a Kiro Crew app · agent powered by Kiro CLI
        </p>
      </div>
    </>
  )
}
