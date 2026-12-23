// The pictures of the cards, drawn by code at 64x64: a landscape for each country, a portrait for the people and a drawing for the products.
import { COLORS, ICONS, productIcon, type IconName } from './icons'
import { draw as person, hex, mix, PEOPLE, SIZE, type Person } from './people'
import { Buf, dots } from './scenes'
import type { Card } from './types'

const S = SIZE
/** Sky in dithered steps, from the top to the horizon. */
const sky = (b: Buf, tones: string[], to = S) => b.rect(0, 0, S, to, (x, y) => {
  const at = (y / to) * (tones.length - 1), n = Math.min(tones.length - 2, Math.floor(at))
  return hex(tones[at - n > dots(x, y) ? n + 1 : n])
})
const cloud = (b: Buf, x: number, y: number, light = 0xffffff, dark = 0xd8d0e8) => {
  x = (((x + 16) % 96) + 96) % 96 - 16
  b.oval(x, y + 1, 7, 2.4, dark); b.oval(x - 2, y - 1, 4, 2.6, light); b.oval(x + 3, y, 4, 2, light)
}
const ridge = (b: Buf, base: number, size: number, step: number, move: number, c: string) => {
  const tone = hex(c)
  for (let x = 0; x < S; x++) { const y = base - Math.abs(Math.sin((x + move) / step)) * size - Math.sin((x + move) / 3.1) * 1.2; b.rect(x, y, 1, S - y, tone) }
}
/** Two sides of a wall or a mountain: the left one gets the light. */
const peak = (b: Buf, x: number, top: number, base: number, half: number, light: string, dark: string) => {
  b.poly([[x, top], [x - half, base], [x + 2, base]], hex(light)); b.poly([[x, top], [x + half, base], [x + 2, base]], hex(dark))
}

const LANDS: Record<string, (b: Buf, t: number) => void> = {
  china(b, t) {
    sky(b, ['#c8483c', '#e87a48', '#f8b868', '#ffe0a0'], 44)
    b.oval(46, 16, 7, 7, 0xfff0c0); cloud(b, t * 1.5 + 10, 12, 0xffd8a8, 0xe89a70); cloud(b, t + 60, 24, 0xffd8a8, 0xe89a70)
    ridge(b, 42, 9, 11, 4, '#b86a5c'); ridge(b, 50, 10, 9, 20, '#6a5a50')
    // the wall climbs the hills, with a tower
    for (let x = 0; x < S; x++) {
      const y = Math.round(47 - Math.sin(x / 13) * 6)
      b.rect(x, y, 1, 7, hex(y % 2 || x % 5 ? '#b89470' : '#9a7658')); b.rect(x, y + 5, 1, 2, hex('#7c5a48')); if (x % 4 < 2) b.rect(x, y - 2, 1, 2, hex('#d8b488'))
    }
    b.rect(16, 27, 14, 18, hex('#c8a078')); b.rect(25, 27, 5, 18, hex('#8e6a54')); b.rect(19, 33, 3, 5, 0x3a2430); b.rect(25, 33, 3, 5, 0x3a2430)
    b.poly([[12, 27], [34, 27], [29, 21], [17, 21]], hex('#8c2c30')); b.rect(12, 26, 22, 1, hex('#e8a040')); b.rect(18, 20, 10, 1, hex('#e8a040'))
    ridge(b, 60, 6, 8, 2, '#3f5a40')
  },
  mexico(b, t) {
    sky(b, ['#2a6ab0', '#58a8d8', '#a8dce8', '#ffe8b8'], 46)
    b.oval(12, 13, 6, 6, 0xfff0a0); cloud(b, t * 1.4 + 40, 14); ridge(b, 45, 5, 12, 0, '#c88a68')
    // a pyramid in steps, with the stairs in the middle
    for (let i = 0; i < 6; i++) { const w = 46 - i * 7, y = 45 - i * 5; b.rect(34 - w / 2, y, w, 6, hex('#d8a868')); b.rect(34 + w / 2 - 7, y, 7, 6, hex('#a06c4c')); b.rect(34 - w / 2, y, w, 1, hex('#f4d090')) }
    b.rect(30, 14, 8, 7, hex('#d8a868')); b.rect(33, 16, 3, 5, 0x3a2430); b.rect(29, 13, 10, 2, hex('#f4d090'))
    for (let y = 21; y < 51; y++) b.rect(31, y, 7, 1, hex(y % 2 ? '#f0cc90' : '#b8845c'))
    b.rect(0, 51, S, 13, hex('#c8945c')); for (let x = 0; x < S; x += 5) b.rect(x + (x % 3), 54 + (x % 7), 3, 1, hex('#a87448'))
    for (const [x, y] of [[8, 38], [56, 42]]) { b.rect(x, y, 4, 18, hex('#3f8a50')); b.rect(x + 3, y, 1, 18, hex('#286040')); b.rect(x - 4, y + 5, 3, 6, hex('#3f8a50')); b.rect(x - 2, y + 9, 3, 2, hex('#3f8a50')); b.rect(x + 5, y + 3, 3, 6, hex('#286040')); b.rect(x + 3, y + 7, 3, 2, hex('#286040')); b.rect(x + 1, y - 1, 2, 1, 0xf05a7c) }
  },
  canada(b, t) {
    sky(b, ['#1c3a78', '#3f70b0', '#88b8dc', '#dceaf0'], 40)
    cloud(b, t + 20, 10); cloud(b, t * 1.3 + 66, 18)
    for (const [x, top, half] of [[16, 14, 20], [46, 9, 24]]) { peak(b, x, top, 42, half, '#8a94b4', '#535a80'); b.poly([[x, top], [x - half * 0.3, top + 9], [x - 2, top + 7], [x + 1, top + 11], [x + 4, top + 7], [x + half * 0.3, top + 10]], 0xf8fbff) }
    // the lake shows the mountains upside down
    b.rect(0, 42, S, 22, (x, y) => { const c = b.get(Math.max(0, Math.min(63, Math.round(x + Math.sin(y * 1.3 + t * 2.4)))), 83 - y); return mix(c < 0 ? 0x3f70b0 : c, 0x1c4a80, 0.45) })
    for (const [x, y, h] of [[5, 26, 20], [12, 32, 15], [58, 24, 23], [51, 33, 14]]) { b.rect(x - 0.5, y + h - 3, 2, 4, 0x4a2c28); for (let i = 0; i < h - 2; i++) { const w = 1 + ((i % 5) + i * 0.35) * 0.9; b.rect(x - w, y + i, w, 1, 0x2f7050); b.rect(x, y + i, w, 1, 0x1c4a40) } }
    b.rect(0, 47, 16, 3, 0x2f5a44); b.rect(48, 47, 16, 3, 0x2f5a44)
    b.poly([[25, 55], [39, 55], [36, 58], [28, 58]], hex('#c8323a')); b.rect(31, 50, 2, 5, hex('#f0c060'))
  },
  germany(b, t) {
    sky(b, ['#4a5a9c', '#8a8cc0', '#e0b0b8', '#ffdca8'], 46)
    cloud(b, t * 1.2 + 30, 12, 0xfff0e0, 0xc8a0b8); ridge(b, 46, 8, 14, 10, '#7a86b0'); ridge(b, 52, 7, 10, 0, '#4a7860')
    b.poly([[8, 64], [18, 44], [48, 42], [60, 64]], hex('#5a5468')); b.poly([[34, 43], [48, 42], [60, 64], [42, 64]], hex('#403a52'))
    // a castle with pointed towers
    const tower = (x: number, y: number, w: number, h: number) => { b.rect(x, y, w, h, hex('#f0e4d8')); b.rect(x + w - 2, y, 2, h, hex('#b8a0b0')); b.poly([[x - 1, y], [x + w + 1, y], [x + w / 2, y - 10]], hex('#3a5a94')); b.poly([[x + w / 2, y], [x + w + 1, y], [x + w / 2, y - 10]], hex('#26407a')); b.rect(x + w / 2 - 1, y + 3, 1, 3, 0xffd76b) }
    b.rect(21, 33, 24, 14, hex('#f0e4d8')); b.rect(37, 33, 8, 14, hex('#c8b0b8')); b.poly([[20, 33], [46, 33], [41, 27], [25, 27]], hex('#3a5a94'))
    tower(17, 28, 6, 19); tower(29, 19, 6, 20); tower(42, 25, 6, 22); for (let x = 25; x < 42; x += 4) b.rect(x, 38, 2, 3, 0x5a4a70); b.rect(30, 42, 4, 5, 0x5a3a34)
    ridge(b, 62, 7, 6, 3, '#2c5444')
    b.rect(32, 5 , 1, 4, 0x3a2430); b.rect(33, 5, 4 + Math.round(Math.sin(t * 4)), 2, hex('#f2c327'))
  },
  france(b, t) {
    sky(b, ['#3a2a6c', '#8a4a88', '#e8788c', '#ffc498'], 50)
    cloud(b, t + 5, 14, 0xffc8b8, 0xb86a94); cloud(b, t * 1.4 + 50, 25, 0xffc8b8, 0xb86a94)
    for (let x = 0; x < S; x += 6) { const h = 5 + ((x * 7) % 6); b.rect(x, 51 - h, 6, h, hex(x % 12 ? '#6a4478' : '#5a3a6c')); if (x % 4 === 0) b.rect(x + 2, 53 - h, 1, 2, 0xffd76b) }
    // the tower: two legs that meet, and an antenna
    for (let y = 10; y < 52; y++) {
      const half = 0.8 + ((y - 10) / 42) ** 2.3 * 15, inner = y > 41 ? half - 5.5 : y > 31 ? Math.max(0, half - 3.4) : 0
      for (let x = Math.floor(-half); x <= half; x++) if (Math.abs(x) >= inner && (half < 2.5 || Math.abs(x) > half - 1 || Math.abs(x) < inner + 1 || (x + y) % 3 === 0 || (x - y) % 3 === 0)) b.set(32 + x, y, hex(x < 0 ? '#8a5a44' : '#4c2c3c'))
    }
    b.rect(32, 5, 1, 6, 0x4c2c3c); b.rect(26, 30, 13, 2, hex('#a87050')); b.rect(21, 40, 23, 2, hex('#a87050'))
    for (let i = 0; i < 6; i++) if (Math.sin(t * 5 + i * 2.1) > 0.4) b.set(32 + ((i * 5) % 7) - 3, 16 + i * 6, 0xfff0b0)
    b.rect(0, 52, S, 12, hex('#4f7a52')); for (let x = 2; x < S; x += 10) { b.oval(x + 2, 54, 4, 3, 0x3a6448); b.rect(x + 2, 56, 1, 3, 0x4a2c28) }
    b.poly([[29, 52], [35, 52], [44, 64], [20, 64]], hex('#e0c49c'))
  },
  dubai(b, t) {
    sky(b, ['#14183c', '#2f2f6c', '#8a4a80', '#f08a5c', '#ffd080'], 48)
    for (let i = 0; i < 9; i++) if (Math.sin(t * 2 + i * 1.9) > -0.3) b.set((i * 23) % 61 + 1, (i * 7) % 17 + 1, 0xfff6d8)
    const block = (x: number, y: number, w: number, c: string) => { b.rect(x, y, w, 50 - y, hex(c)); b.rect(x + w - 2, y, 2, 50 - y, mix(hex(c), 0x14183c, 0.4)); for (let j = y + 2; j < 48; j += 3) for (let i = x + 1; i < x + w - 2; i += 2) if ((i * 7 + j * 3) % 5 < 2) b.set(i, j, 0xffd98a) }
    block(2, 32, 8, '#4a3a70'); block(11, 26, 7, '#5a4480'); block(43, 28, 8, '#5a4480'); block(53, 34, 9, '#4a3a70')
    // the tallest one, in steps
    for (const [w, y] of [[13, 40], [10, 31], [7, 22], [4, 13], [2, 7]]) { b.rect(31 - w / 2, y, w, 50 - y, 0x9aa8d8); b.rect(31, y, w / 2, 50 - y, 0x5a649c) }
    b.rect(31, 2, 1, 6, 0xc8d4f4); for (let y = 16; y < 49; y += 3) b.set(30, y, 0xffe8a8); if (t % 1.6 < 0.8) b.set(31, 1, 0xff5a50)
    b.poly([[20, 50], [20, 38], [26, 50]], 0xe8ecf8)
    b.rect(0, 50, S, 14, (x, y) => ((y + Math.floor(x / 9 + Math.sin(x / 7) * 1.5)) % 5 ? 0xc88850 : 0xe8b070)); b.poly([[34, 64], [50, 53], [64, 58], [64, 64]], 0xa8683c)
  },
  // a container ship with the orders of everybody, and one more coming down
  consolidation(b, t) {
    sky(b, ['#1c4a5c', '#2f8a8c', '#8ad0b8', '#ffe8b0'], 46); b.oval(50, 14, 5, 5, 0xfff0c0); cloud(b, t * 1.5 + 8, 11)
    b.rect(0, 46, S, 18, (x, y) => ((x + Math.round(t * 4) + y * 5) % 13 < 3 && y % 2 ? 0x9ad8d8 : 0x2f7a94))
    const y = Math.round(Math.sin(t * 1.6)), box = (x: number, top: number, c: string) => { b.rect(x, top, 12, 7, hex(c)); b.rect(x, top, 12, 1, mix(hex(c), 0xffffff, 0.4)); b.rect(x, top + 6, 12, 1, mix(hex(c), 0x12152b, 0.4)); for (let i = 2; i < 12; i += 3) b.rect(x + i, top + 2, 1, 4, mix(hex(c), 0x12152b, 0.3)) }
    b.poly([[3, 44 + y], [61, 44 + y], [55, 56 + y], [9, 56 + y]], hex('#c8323a')); b.rect(3, 44 + y, 58, 2, 0xf6ead6); b.rect(7, 32 + y, 8, 12, 0xf6ead6); b.rect(8, 34 + y, 6, 2, 0x2a4a80); b.rect(9, 28 + y, 3, 4, hex('#e2683c'))
    box(18, 37 + y, '#f2ab27'); box(31, 37 + y, '#2f8fe0'); box(44, 37 + y, '#4fae46'); box(18, 30 + y, '#8c5bb5'); box(31, 30 + y, '#e2683c')
    const down = Math.round(12 + (Math.sin(t * 0.9) + 1) * 4); b.rect(49, 0, 1, down - 3, 0x12152b); b.line(49, down - 3, 45, down, 0x12152b); b.line(49, down - 3, 54, down, 0x12152b); box(44, down, '#f2ab27')
  },
  japan(b, t) {
    sky(b, ['#f07a94', '#f8a8a4', '#ffd4b8', '#fff0d8'], 44)
    b.oval(32, 17, 9, 9, 0xe8404c); cloud(b, t * 1.2 + 14, 27, 0xfff4f0, 0xf0b8c0)
    peak(b, 32, 14, 44, 32, '#7a80b8', '#50508c'); b.poly([[32, 14], [27, 19], [21, 25], [25, 24], [28, 27], [32, 23], [36, 27], [39, 24], [43, 25], [37, 19]], 0xffffff)
    b.rect(28, 14, 8, 2, 0xffffff); b.rect(0, 43, S, 21, (x, y) => ((x + Math.round(t * 3) + y * 5) % 13 < 3 && y % 2 ? 0x9ac8e0 : y % 4 < 2 ? 0x4a86b8 : 0x427aac))
    // a gate in the water
    b.rect(18, 34, 3, 22, 0xd8443c); b.rect(43, 34, 3, 22, 0xa82c38); b.rect(15, 38, 34, 3, 0xd8443c); b.poly([[10, 28], [54, 28], [51, 33], [13, 33]], 0xd8443c); b.rect(10, 27, 44, 2, 0x3a2438); b.rect(31, 33, 3, 5, 0xa82c38)
    b.rect(17, 55, 5, 2, 0x3a2438); b.rect(42, 55, 5, 2, 0x3a2438)
    for (let i = 0; i < 9; i++) { const fall = (t * (4 + (i % 3)) + i * 17) % 70; b.rect((i * 19 + Math.sin(t + i) * 4 + 64) % 64, fall, 2, 1, i % 2 ? 0xffc0d0 : 0xff8aa8) }
    b.line(64, 4, 44, 9, 0x5a3440, 2); for (const [x, y] of [[62, 4], [56, 7], [50, 7], [45, 10], [59, 10]]) b.oval(x, y, 4, 3, 0xffa8c0)
  },
}

const TINTS: Record<string, [string, string, string]> = { product: ['#8a3a1c', '#d8742c', '#f8b850'], service: ['#1c4a3c', '#2f8a5c', '#8ad87a'], danger: ['#2a0c1c', '#6a1424', '#c02c38'] }
/** Products with the same drawing get other colors behind. */
const OTHERS: Record<string, [string, string, string]> = {
  ceramic: ['#5a1c3c', '#a83c5c', '#f08a8a'], precision: ['#1c3a5a', '#2f78a8', '#8ad0e8'], bearing: ['#3a3a24', '#7a7a34', '#d0c860'], oud: ['#4a2a10', '#a8741c', '#ffe08a'],
  tequila: ['#1c4a34', '#3f9a5c', '#c0e87a'], cigarette: ['#3a3a4a', '#6a6a88', '#b8b8d0'], solar: ['#1c4a6a', '#3a94c0', '#ffe890'], medicine: ['#1c4a4a', '#2f9a94', '#a8f0dc'], perfume: ['#5a1c4a', '#b84a8c', '#ffb0d0'],
  toy: ['#2a3a7a', '#5a78d0', '#b8d0ff'], fries: ['#1c4a6a', '#3a94c0', '#b8f0ff'], finewine: ['#4a1424', '#8c2c48', '#e08a94'],
}
/** What each service is drawn as. The wallet is a coin. */
const WHO: Record<string, Person> = { omega: 'omega', omega_analysts: 'supply', km: 'km' }

function thing(b: Buf, icon: IconName, tint: [string, string, string], t: number) {
  const tones = tint.map(hex)
  // rays that turn slowly behind it
  b.rect(0, 0, S, S, (x, y) => {
    const dx = x - 31.5, dy = y - 31.5, ray = Math.sin(Math.atan2(dy, dx) * 9 + t * 0.7), far = Math.hypot(dx, dy) / 44
    return tones[Math.max(0, Math.min(2, Math.round((ray > 0 ? 1.7 : 1) - far * 1.4 + (dots(x, y) - 0.5) * 0.7)))]
  })
  const rows = ICONS[icon], wide = Math.max(...rows.map((r) => r.length)), by = Math.max(2, Math.floor(46 / Math.max(wide, rows.length)))
  const x0 = Math.round((S - wide * by) / 2), y0 = Math.round((S - rows.length * by) / 2 + Math.sin(t * 2) * 1.5) - 1
  b.oval(32, 56, 17 - Math.sin(t * 2), 3, mix(tones[0], 0x12152b, 0.5))
  const paint = (dx: number, dy: number, c?: number) => rows.forEach((row, j) => [...row].forEach((k, i) => k !== '.' && b.rect(x0 + i * by + dx, y0 + j * by + dy, by, by, c ?? (COLORS[k]?.startsWith('#') && COLORS[k].length === 7 ? hex(COLORS[k]) : 0xf6ead6))))
  for (const [dx, dy] of [[-1, 0], [1, 0], [0, -1], [0, 1], [2, 2]]) paint(dx, dy, 0x12152b)
  paint(0, 0)
}

export function picture(card: Pick<Card, 'key' | 'kind'>, t: number): Uint8ClampedArray<ArrayBuffer> {
  const who = WHO[card.key] ?? (card.kind === 'supplier' && card.key in PEOPLE ? card.key as Person : null)
  if (who) return person(who, { mood: 'good', lids: t % 3.4 < 0.15 ? 2 : 0, mouth: 0, gaze: 0, body: Math.sin(t * 1.7) > 0 ? 1 : 0, head: Math.sin(t * 1.7 - 0.7) > 0 ? 1 : 0, time: t })
  const b = new Buf(S, S)
  if (LANDS[card.key]) LANDS[card.key](b, t)
  else thing(b, card.key === 'wallet' ? 'dollar' : productIcon(card.key), card.key === 'ecig' ? TINTS.danger : OTHERS[card.key] ?? TINTS[card.kind] ?? TINTS.product, t)
  const out = new Uint8ClampedArray(S * S * 4)
  b.px.forEach((c, i) => { out[i * 4] = c >> 16; out[i * 4 + 1] = (c >> 8) & 255; out[i * 4 + 2] = c & 255; out[i * 4 + 3] = 255 })
  return out
}
