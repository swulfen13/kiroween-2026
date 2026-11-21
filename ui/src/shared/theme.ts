import type { State } from './types'

export const STATE_LOOK: Record<State, { icon: string; label: string; color: string; glow: string }> = {
  tomb: { icon: '🪦', label: 'Tomb', color: '#8b8f98', glow: 'rgba(139,143,152,0.25)' },
  ghost: { icon: '👻', label: 'Haunted', color: '#a78bfa', glow: 'rgba(167,139,250,0.30)' },
  alive: { icon: '🌱', label: 'Alive', color: '#4ade80', glow: 'rgba(74,222,128,0.30)' },
}

export const KIND_LABEL: Record<string, string> = {
  install_fail: 'Install', py2_syntax: 'Python 2', test_fail: 'Test', vuln: 'Vulnerability',
  outdated_dep: 'Outdated', no_tests: 'No tests', dead_code: 'Dead code',
}
