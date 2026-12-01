// Attrappe des Kiro-Crew-SDK: liest die exportierten echten Laufdaten aus /data.
const API = '/apps/poltergeist/api'
async function get(path) {
  if (path === `${API}/repos`) {
    const list = await (await fetch('/data/index.json')).json()
    return list.map(({ commits, ...r }) => r)
  }
  const slug = path.slice(`${API}/repos/`.length)
  const rec = await (await fetch(`/data/repos/${slug}.json`)).json()
  const s = rec.best_score
  return { ...rec, state: s < 30 ? 'tomb' : s < 80 ? 'ghost' : 'alive' }
}
export function useAppApi() {
  return { get, post: async (_p, body) => ({ ok: true, slug: (body?.url || '').split('/').slice(-2).join('-').toLowerCase() }) }
}
export const useNotify = () => () => {}
export const useChatLauncher = () => ({ openChat: () => { window.__haunted = true } })
