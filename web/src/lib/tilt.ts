import { still } from './talk'

const CARDS = '.cards > *, .top > div, .tiles > div, nav > button'
let card: HTMLElement | null = null

function rest() {
  card?.classList.remove('held')
  for (const name of ['--rx', '--ry', '--mx', '--my']) card?.style.removeProperty(name)
  card = null
}

/** Cards rise, lean to the mouse and shine where it is. For the whole page, with only one listener. */
export function tilt(e: PointerEvent) {
  const target = e.pointerType === 'touch' ? null : (e.target as Element).closest?.<HTMLElement>(CARDS) ?? null
  if (target !== card) rest()
  // not while somebody types in it
  if (!target || still() || target.querySelector('input:focus, select:focus')) return rest()
  card = target
  const r = target.getBoundingClientRect(), x = (e.clientX - r.left) / r.width, y = (e.clientY - r.top) / r.height
  const strong = Math.min(14, 2600 / Math.max(r.width, r.height))      // big cards lean less
  target.classList.add('held')
  target.style.setProperty('--ry', `${(x - 0.5) * strong}deg`)
  target.style.setProperty('--rx', `${(0.5 - y) * strong}deg`)
  target.style.setProperty('--mx', `${x * 100}%`)
  target.style.setProperty('--my', `${y * 100}%`)
}
