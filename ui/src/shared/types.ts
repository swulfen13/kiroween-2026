export type State = 'tomb' | 'ghost' | 'alive'
export interface RepoSummary { slug: string; url: string; score: number; state: State; ghosts_open: number; commits?: number }
export interface Ghost { id: string; kind: string; severity: number; title: string; evidence: string; status: 'haunting' | 'banished' | 'unbanishable'; failures: number }
export interface TimelineEvent { ts: string; kind: 'summoned' | 'seance' | 'commit' | 'rejected' | 'no_change' | 'stopped'; score: number; message: string; sha: string | null; link?: string }
export interface RepoDetail { slug: string; url: string; created: string; ghosts: Ghost[]; timeline: TimelineEvent[]; best_score: number; state?: State }

export const stateOf = (score: number): State => (score < 30 ? 'tomb' : score < 80 ? 'ghost' : 'alive')
