// Der Geist-Begleiter: sagt immer, was als Nächstes zu tun ist – mit etwas Unfug.
import { KIND_LABEL } from './theme'

export type Mood = 'bored' | 'busy' | 'mischief' | 'proud' | 'oops'
export interface GuideMessage { mood: Mood; text: string }

const plural = (n: number, word: string) => `${n} ${word}${n === 1 ? '' : 's'}`

export function graveyardMessage(s: { repos: { state: string }[] | null; pending: string[] }): GuideMessage {
  if (s.repos === null) return { mood: 'busy', text: 'Listening at the keyhole…' }
  if (s.pending.length) {
    return { mood: 'busy', text: 'Séance in progress. Candles lit, bones being counted – give me about two minutes.' }
  }
  if (!s.repos.length) {
    return {
      mood: 'bored',
      text: 'Boo! The graveyard is empty. Paste https://github.com/… of a Python repo nobody has loved since 2015 and press Summon.',
    }
  }
  const haunted = s.repos.filter(r => r.state !== 'alive').length
  if (!haunted) return { mood: 'proud', text: "Everything here is alive. Frankly, it's getting boring – summon another one?" }
  return {
    mood: 'mischief',
    text: `${plural(haunted, 'repo')} still haunted. Press Haunt all and go to bed – I work the night shift.`,
  }
}

export function repoMessage(r: { score: number; ghosts: { kind: string; severity: number; status: string }[] }): GuideMessage {
  const open = r.ghosts.filter(g => g.status === 'haunting').sort((a, b) => b.severity - a.severity)
  if (r.score >= 80 && !open.length) {
    return { mood: 'proud', text: `It's alive! (${r.score}/100) Every fix is its own commit – undo any of them with git revert.` }
  }
  if (!open.length) {
    return { mood: 'oops', text: `I'm stuck at ${r.score}/100 – the ghosts left refuse to leave. A human might have to step in here.` }
  }
  const next = (KIND_LABEL[open[0].kind] ?? open[0].kind).toLowerCase()
  if (r.score < 30) {
    return { mood: 'mischief', text: `Barely a skeleton (vitality ${r.score}). Press Haunt now and I'll start with the ${next} ghost.` }
  }
  if (r.score >= 80) {
    return { mood: 'proud', text: `Alive again (${r.score}/100). ${plural(open.length, 'ghost')} still lurking – the ${next} one is next on my list.` }
  }
  return { mood: 'mischief', text: `Half alive (${r.score}/100). ${plural(open.length, 'ghost')} left – the ${next} one is next on my list.` }
}

export function errorMessage(status: number | undefined): GuideMessage {
  if (status === 400) return { mood: 'oops', text: "That's not a grave I can dig. I need a link like https://github.com/owner/repo." }
  if (status === 401) return { mood: 'oops', text: 'Someone knocked without the secret handshake. Open me from inside Kiro Crew.' }
  return { mood: 'oops', text: 'My crystal ball is cloudy – the backend is not answering. Is Kiro Crew running?' }
}
