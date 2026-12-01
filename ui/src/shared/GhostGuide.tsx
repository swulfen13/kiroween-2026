import type { GuideMessage, Mood } from './guide'

const EYES: Record<Mood, JSX.Element> = {
  bored: <><rect x='19' y='24' width='8' height='3' rx='1.5' fill='#2a1f45' /><rect x='37' y='24' width='8' height='3' rx='1.5' fill='#2a1f45' /></>,
  busy: <><circle cx='23' cy='25' r='3.5' fill='#2a1f45' /><circle cx='41' cy='25' r='3.5' fill='#2a1f45' /><circle cx='24' cy='24' r='1' fill='#a78bfa' /><circle cx='42' cy='24' r='1' fill='#a78bfa' /></>,
  mischief: <><path d='M19 23 l8 3' stroke='#2a1f45' strokeWidth='3' strokeLinecap='round' /><path d='M45 23 l-8 3' stroke='#2a1f45' strokeWidth='3' strokeLinecap='round' /><circle cx='23' cy='28' r='2.5' fill='#2a1f45' /><circle cx='41' cy='28' r='2.5' fill='#2a1f45' /></>,
  proud: <><path d='M19 27 q4 -6 8 0' stroke='#2a1f45' strokeWidth='3' fill='none' strokeLinecap='round' /><path d='M37 27 q4 -6 8 0' stroke='#2a1f45' strokeWidth='3' fill='none' strokeLinecap='round' /></>,
  oops: <><path d='M20 22 l6 6 M26 22 l-6 6' stroke='#2a1f45' strokeWidth='2.5' strokeLinecap='round' /><path d='M38 22 l6 6 M44 22 l-6 6' stroke='#2a1f45' strokeWidth='2.5' strokeLinecap='round' /></>,
}
const MOUTH: Record<Mood, JSX.Element> = {
  bored: <rect x='27' y='36' width='10' height='3' rx='1.5' fill='#2a1f45' />,
  busy: <circle cx='32' cy='37' r='3' fill='#2a1f45' />,
  mischief: <path d='M25 35 q7 7 14 0' stroke='#2a1f45' strokeWidth='3' fill='none' strokeLinecap='round' />,
  proud: <path d='M24 34 q8 9 16 0 z' fill='#2a1f45' />,
  oops: <ellipse cx='32' cy='38' rx='4' ry='5' fill='#2a1f45' />,
}

/** Der Poltergeist schwebt neben einer Sprechblase und sagt, was als Nächstes kommt. */
export function GhostGuide({ message }: { message: GuideMessage }) {
  return (
    <div role='status' aria-live='polite' style={{ display: 'flex', alignItems: 'center', gap: 14 }}>
      <style>{'@keyframes pg-float{0%,100%{transform:translateY(0)}50%{transform:translateY(-6px)}}'}</style>
      <svg width='64' height='64' viewBox='0 0 64 64' aria-hidden='true' style={{ flex: 'none', animation: 'pg-float 3.2s ease-in-out infinite' }}>
        <path d='M10 30 a22 22 0 0 1 44 0 v22 q-5.5 6 -11 0 q-5.5 -6 -11 0 q-5.5 6 -11 0 q-5.5 -6 -11 0 z' fill='#ece8ff' />
        {EYES[message.mood]}
        {MOUTH[message.mood]}
      </svg>
      <div style={{
        position: 'relative', padding: '10px 14px', borderRadius: 14, fontSize: 14, lineHeight: 1.45,
        background: 'rgba(167,139,250,0.12)', border: '1px solid rgba(167,139,250,0.45)', color: 'inherit', maxWidth: 620,
      }}>
        {message.text}
      </div>
    </div>
  )
}
