// Schlichte Nachbauten der Crew-UI-Bausteine, damit die echte App.tsx rendert.
export const PageHeader = ({ title, subtitle }) => (
  <header style={{ padding: '28px 24px 12px' }}>
    <h1 style={{ margin: 0, fontFamily: "'Space Grotesk',sans-serif", fontSize: 30, fontWeight: 700 }}>{title}</h1>
    {subtitle && <p style={{ margin: '6px 0 0', color: '#a8a3b8', fontSize: 15 }}>{subtitle}</p>}
  </header>
)
export const Card = ({ children }) => (
  <section style={{ background: '#16141f', border: '1px solid #2a2638', borderRadius: 14, padding: '18px 22px' }}>{children}</section>
)
export const CardTitle = ({ children }) => <h2 style={{ margin: '0 0 12px', fontSize: 15, fontWeight: 600 }}>{children}</h2>
export const Btn = ({ primary, children, ...p }) => (
  <button {...p} style={{ height: 44, padding: '0 18px', borderRadius: 10, fontSize: 15, fontWeight: 600, fontFamily: 'inherit', cursor: 'pointer',
    border: primary ? 'none' : '1px solid #4a4266', background: primary ? '#a78bfa' : 'transparent', color: primary ? '#14101f' : '#e8e6f0', opacity: p.disabled ? 0.5 : 1 }}>{children}</button>
)
export const Input = ({ style, ...p }) => (
  <input {...p} style={{ height: 44, boxSizing: 'border-box', padding: '0 14px', borderRadius: 10, border: '1px solid #3a3450', background: '#0f0d16', color: '#e8e6f0', fontSize: 15, fontFamily: 'inherit', ...style }} />
)
