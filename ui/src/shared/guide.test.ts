import { describe, expect, it } from 'vitest'
import { errorMessage, graveyardMessage, repoMessage } from './guide'

describe('graveyardMessage', () => {
  it('nudges to summon when the graveyard is empty', () => {
    const m = graveyardMessage({ repos: [], pending: [] })
    expect(m.mood).toBe('bored')
    expect(m.text).toContain('https://github.com/')
  })
  it('asks for patience while a séance runs', () => {
    expect(graveyardMessage({ repos: [], pending: ['octo-x'] }).mood).toBe('busy')
  })
  it('counts haunted repos and points at Haunt all', () => {
    const m = graveyardMessage({ repos: [{ state: 'tomb' }, { state: 'ghost' }, { state: 'alive' }], pending: [] })
    expect(m.text).toContain('2 repos')
    expect(m.text).toContain('Haunt all')
  })
  it('uses singular for one haunted repo', () => {
    expect(graveyardMessage({ repos: [{ state: 'ghost' }], pending: [] }).text).toContain('1 repo ')
  })
  it('is proud when everything is alive', () => {
    expect(graveyardMessage({ repos: [{ state: 'alive' }], pending: [] }).mood).toBe('proud')
  })
  it('says nothing scary while still loading', () => {
    expect(graveyardMessage({ repos: null, pending: [] }).mood).toBe('busy')
  })
})

describe('repoMessage', () => {
  const g = (kind: string, severity: number, status = 'haunting') => ({ kind, severity, status })
  it('tomb: points at Haunt now', () => {
    const m = repoMessage({ score: 12, ghosts: [g('py2_syntax', 3)] })
    expect(m.text).toContain('12')
    expect(m.text).toContain('Haunt now')
  })
  it('ghost: names the worst haunting ghost as next', () => {
    const m = repoMessage({ score: 55, ghosts: [g('outdated_dep', 1), g('vuln', 3), g('test_fail', 2, 'banished')] })
    expect(m.text).toContain('2 ghosts left')
    expect(m.text).toContain('vulnerability')
  })
  it('alive: reminds that every change is revertable', () => {
    const m = repoMessage({ score: 92, ghosts: [] })
    expect(m.mood).toBe('proud')
    expect(m.text).toContain('git revert')
  })
  it('ghost with only unbanishable ghosts left admits defeat honestly', () => {
    const m = repoMessage({ score: 60, ghosts: [g('test_fail', 2, 'unbanishable')] })
    expect(m.text).toContain('stuck')
  })
  it('alive with ghosts left does not call itself half alive', () => {
    const m = repoMessage({ score: 88, ghosts: [g('outdated_dep', 1)] })
    expect(m.text).not.toContain('Half alive')
    expect(m.text).toContain('88')
    expect(m.text).toContain('outdated')
  })
})

describe('errorMessage', () => {
  it('invalid URL gets a joke and the expected format', () => {
    const m = errorMessage(400)
    expect(m.mood).toBe('oops')
    expect(m.text).toContain('https://github.com/owner/repo')
  })
  it('backend unreachable says to check Kiro Crew', () => {
    expect(errorMessage(undefined).text).toContain('Kiro Crew')
  })
  it('401 explains the signature', () => {
    expect(errorMessage(401).text).toContain('Kiro Crew')
  })
})
