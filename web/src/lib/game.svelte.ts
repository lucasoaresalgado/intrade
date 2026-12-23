import { date } from './format'
import type { GameState, Mode, Section } from './types'

export interface Question { title: string; text: string[]; yes: string; no?: string; danger?: boolean; act: () => void }

const PLAIN = 'intrade-plain-font'

class Store {
  state = $state.raw<GameState | null>(null)
  section = $state<Section>('order')
  busy = $state(false)
  offline = $state(false)
  toast = $state<{ text: string; bad: boolean } | null>(null)
  question = $state.raw<Question | null>(null)
  /** The offer dialog can be closed to look around, but no week passes without an answer. */
  offerOpen = $state(true)
  endOpen = $state(true)
  cardsOpen = $state(false)
  plain = $state(localStorage.getItem(PLAIN) === '1')
  /** The order being filled in, kept while the player looks at other sections. */
  draft = $state({
    tab: 'single' as 'single' | 'group',
    country: 'us', key: 'quad', supplier: '', qty: 100 as number | null, mode: 'sea' as Mode, term: 'fob', insured: true, trick: '',
  })
  private timer = 0

  async request<T>(path: string, body?: unknown): Promise<T> {
    let response: Response
    try {
      response = await fetch(`/api/${path}`, body === undefined ? {} : {
        method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body),
      })
    } catch {
      this.offline = true
      throw new Error('The game stopped answering. Is server.py running?')
    }
    this.offline = false
    const data = await response.json().catch(() => ({ error: 'The game gave an answer that makes no sense. Is server.py running?' }))
    if (!response.ok) throw new Error(data.error)
    return data
  }

  async load() {
    try {
      this.state = await this.request<GameState>('state')
      if (this.state.resumed && !this.state.over && this.state.week) this.say(`Welcome back! Your run goes on from ${date(this.state.week).toLowerCase()}.`)
    } catch {
      this.offline = true
    }
  }

  /** Plays an action. Returns if the game accepted it. */
  async act(name: string, body: unknown = {}): Promise<boolean> {
    if (this.busy) return false
    this.busy = true
    try {
      const answer = await this.request<{ message: string | null; state: GameState }>(name, body)
      const before = this.state
      this.state = answer.state
      if (answer.state.offer !== null && before?.offer === null) this.offerOpen = true
      if (answer.state.over && !before?.over) this.endOpen = true
      if (answer.message) this.say(answer.message)
      else this.toast = null
      return true
    } catch (e) {
      this.say((e as Error).message, true)
      return false
    } finally {
      this.busy = false
    }
  }

  next(weeks = 1) {
    if (!this.state || this.state.over) return
    if (this.state.offer !== null) this.offerOpen = true
    else void this.act('next', { weeks })
  }

  say(text: string, bad = false) {
    clearTimeout(this.timer)
    this.toast = { text, bad }
    // errors stay until something else happens: people read at different speeds
    if (!bad) this.timer = window.setTimeout(() => (this.toast = null), 7000)
  }

  orderFrom(country: string, key: string, supplier = '', qty?: number) {
    Object.assign(this.draft, { tab: 'single', country, key, supplier, trick: '', ...(qty ? { qty } : {}) })
    this.section = 'order'
  }

  setPlain(on: boolean) {
    this.plain = on
    localStorage.setItem(PLAIN, on ? '1' : '0')
  }
}

export const game = new Store()
