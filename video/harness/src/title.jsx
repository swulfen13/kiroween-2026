// Titelkarte: echter Geist-Begleiter aus ui/src/shared, groß gezogen.
import { createRoot } from 'react-dom/client'
import { GhostGuide } from '../../../ui/src/shared/GhostGuide.tsx'
const q = new URLSearchParams(location.search)
const mood = q.get('mood') || 'mischief'
const say = q.get('say') || "Hi, I'm the Poltergeist. I fix old repos at night."
const head = q.get('h') ?? 'Poltergeist'
const sub = q.get('s') ?? 'A Kiro Crew app that resurrects abandoned Python repos – one reversible commit at a time.'
createRoot(document.getElementById('root')).render(
  <div style={{ height: '100vh', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', gap: 34, textAlign: 'center' }}>
    <div style={{ transform: 'scale(2.2)', transformOrigin: 'center', margin: '40px 0 60px' }}><GhostGuide message={{ mood, text: say }} /></div>
    {head && <h1 style={{ margin: 0, fontFamily: "'Space Grotesk',sans-serif", fontSize: 92, letterSpacing: '-0.02em' }}>{head}</h1>}
    {sub && <p style={{ margin: 0, fontSize: 30, color: '#c4bfd6', maxWidth: 1100, lineHeight: 1.35 }}>{sub}</p>}
  </div>)
