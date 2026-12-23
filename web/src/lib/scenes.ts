// The places behind the game, drawn by code at 480x300. Each one is painted in daylight colors, and the hour of the day changes them.
import { hex, mix } from './people'

export const WIDTH = 480, HEIGHT = 300
const W = WIDTH, H = HEIGHT

type Paint = number | ((x: number, y: number) => number)
type Point = [number, number]
const BAYER = [0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5].map((v) => (v + 0.5) / 16)
export const dots = (x: number, y: number) => BAYER[(x & 3) + (y & 3) * 4]
/** Always the same "random" number for the same n, from 0 to 1. */
const rnd = (n: number) => { const x = Math.sin(n * 127.1 + 11.7) * 43758.5453; return x - Math.floor(x) }
const pick = <T,>(list: T[], n: number) => list[Math.floor(rnd(n) * list.length)]
const clamp = (x: number) => Math.max(0, Math.min(1, x))

export class Buf {
  w: number; h: number; px: Int32Array
  constructor(w = W, h = H) { this.w = w; this.h = h; this.px = new Int32Array(w * h).fill(-1) }
  set(x: number, y: number, c: number) { if (x >= 0 && y >= 0 && x < this.w && y < this.h) this.px[y * this.w + x] = c }
  get(x: number, y: number) { return x >= 0 && y >= 0 && x < this.w && y < this.h ? this.px[y * this.w + x] : -1 }
  rect(x: number, y: number, w: number, h: number, c: Paint) {
    x = Math.round(x); y = Math.round(y)
    for (let j = Math.max(0, y); j < Math.min(this.h, y + h); j++) for (let i = Math.max(0, x); i < Math.min(this.w, x + w); i++) this.px[j * this.w + i] = typeof c === 'number' ? c : c(i, j)
  }
  poly(points: Point[], c: Paint) {
    const ys = points.map((p) => p[1])
    for (let y = Math.max(0, Math.floor(Math.min(...ys))); y <= Math.min(this.h - 1, Math.max(...ys)); y++) {
      const cuts: number[] = []
      points.forEach(([ax, ay], i) => {
        const [bx, by] = points[(i + 1) % points.length]
        if (ay > y + 0.5 !== by > y + 0.5) cuts.push(ax + ((y + 0.5 - ay) * (bx - ax)) / (by - ay))
      })
      cuts.sort((a, b) => a - b)
      for (let k = 0; k + 1 < cuts.length; k += 2) this.rect(Math.round(cuts[k]), y, Math.round(cuts[k + 1]) - Math.round(cuts[k]), 1, c)
    }
  }
  oval(cx: number, cy: number, rx: number, ry: number, c: Paint) {
    for (let y = Math.floor(cy - ry); y <= cy + ry; y++) for (let x = Math.floor(cx - rx); x <= cx + rx; x++) if (((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1) this.set(x, y, typeof c === 'number' ? c : c(x, y))
  }
  line(x0: number, y0: number, x1: number, y1: number, c: number, thick = 1) {
    const n = Math.max(1, Math.round(Math.max(Math.abs(x1 - x0), Math.abs(y1 - y0))))
    for (let i = 0; i <= n; i++) for (let k = 0; k < thick; k++) {
      const x = Math.round(x0 + ((x1 - x0) * i) / n), y = Math.round(y0 + ((y1 - y0) * i) / n)
      if (Math.abs(x1 - x0) > Math.abs(y1 - y0)) this.set(x, y + k, c); else this.set(x + k, y, c)
    }
  }
  /** Copies another drawing here. With wrap, it repeats sideways. */
  blit(b: Buf, dx: number, dy: number, wrap = false) {
    dx = Math.round(dx); dy = Math.round(dy)
    for (let y = Math.max(0, -dy); y < Math.min(b.h, this.h - dy); y++) {
      const row = y * b.w, to = (y + dy) * this.w
      if (wrap) { for (let x = 0; x < this.w; x++) { const c = b.px[row + (((x - dx) % b.w) + b.w) % b.w]; if (c >= 0) this.px[to + x] = c } }
      else for (let x = Math.max(0, -dx); x < Math.min(b.w, this.w - dx); x++) { const c = b.px[row + x]; if (c >= 0) this.px[to + x + dx] = c }
    }
  }
  /** Light around a lamp. */
  halo(cx: number, cy: number, r: number, c: number, power = 0.6) {
    for (let y = Math.floor(cy - r); y <= cy + r; y++) for (let x = Math.floor(cx - r); x <= cx + r; x++) {
      const d = Math.hypot(x - cx, y - cy) / r, old = this.get(x, y)
      if (d < 1 && old >= 0) { const a = Math.floor((1 - d) ** 2 * 5 + dots(x, y)) / 5; if (a > 0) this.set(x, y, mix(old, c, a * power)) }
    }
  }
}

// ---- hours of the day
export const HOURS = ['morning', 'afternoon', 'evening', 'night'] as const
interface Hour { sky: string[]; light: [number, number, number]; haze: string; sun: string; sunAt: Point; clouds: string[]; sea: string; lit: boolean }
const DAY: Hour[] = [
  { sky: ['#4a78bd', '#7ba4d6', '#b9c3dc', '#f3c8b6', '#ffe0b0'], light: [1, 0.93, 0.88], haze: '#efc6b8', sun: '#fff2c4', sunAt: [392, 132], clouds: ['#b38fae', '#dba9ac', '#f7cdb5', '#fff0d2'], sea: '#2c6a94', lit: false },
  { sky: ['#1f6fc4', '#3b92dc', '#6bbbec', '#a6def5', '#dcf4f2'], light: [1, 1, 1], haze: '#b4def0', sun: '#fffbe0', sunAt: [356, 58], clouds: ['#8fb4d6', '#bcd8ec', '#e4f2f8', '#ffffff'], sea: '#14679e', lit: false },
  { sky: ['#33205a', '#6a2f6b', '#b2486a', '#ec7850', '#ffc465'], light: [0.9, 0.62, 0.66], haze: '#d8705a', sun: '#ffe58a', sunAt: [330, 168], clouds: ['#5b2c62', '#93406a', '#d9605c', '#ffa862'], sea: '#4a2c62', lit: true },
  { sky: ['#0a0d2a', '#121a45', '#1f2c66', '#31447f', '#4b6396'], light: [0.36, 0.42, 0.68], haze: '#2b3b74', sun: '#f4f1d8', sunAt: [386, 66], clouds: ['#182250', '#26346b', '#3a4c86', '#5a6fa6'], sea: '#101b48', lit: true },
]
const LAMP = 0xffdf8a
interface Env { hour: number; day: Hour; lit: boolean; haze: number; c: (color: string | number, far?: number) => number }

function env(hour: number, light?: [number, number, number]): Env {
  const day = DAY[hour], haze = hex(day.haze), l = light ?? day.light
  return {
    hour, day, haze, lit: day.lit,
    c: (color, far = 0) => {
      const x = typeof color === 'string' ? hex(color) : color
      const lit = (Math.round(((x >> 16) & 255) * l[0]) << 16) | (Math.round(((x >> 8) & 255) * l[1]) << 8) | Math.round((x & 255) * l[2])
      return far ? mix(lit, haze, far) : lit
    },
  }
}
const dark = (c: string | number, t: number) => mix(typeof c === 'string' ? hex(c) : c, 0x1d1238, t)
const pale = (c: string | number, t: number) => mix(typeof c === 'string' ? hex(c) : c, 0xfff3cc, t)

// ---- sky, clouds and water
function sky(e: Env, horizon: number, sunAt = e.day.sunAt) {
  const b = new Buf(), stops = e.day.sky.map(hex), steps = 22
  const tones = Array.from({ length: steps + 1 }, (_, i) => { const f = (i / steps) * (stops.length - 1), k = Math.min(stops.length - 2, Math.floor(f)); return mix(stops[k], stops[k + 1], f - k) })
  const sun = hex(e.day.sun), [sx, sy] = sunAt, reach = e.hour === 3 ? 60 : e.hour === 1 ? 90 : 130
  b.rect(0, 0, W, H, (x, y) => {
    const c = tones[Math.min(steps, Math.floor(Math.min(1, y / horizon) * (steps - 1) + dots(x, y)))]
    const d = Math.hypot(x - sx, (y - sy) * 1.15) / reach
    return d < 1 ? mix(c, sun, (Math.floor((1 - d) ** 2.2 * 12 + dots(x, y)) / 12) * (e.hour === 3 ? 0.4 : 0.7)) : c
  })
  if (e.hour === 3) {
    for (let i = 0; i < 170; i++) b.set(Math.floor(rnd(i) * W), Math.floor(rnd(i + 500) ** 1.4 * horizon * 0.85), pick([0x8f9fd0, 0xc9d3f2, 0xffffff], i + 900))
    b.oval(sx, sy, 12, 12, (x, y) => (Math.hypot(x - sx - 5, y - sy + 3) < 10 ? 0xfaf6e0 : 0xd8d4c8))
    for (const [x, y, r] of [[-4, -3, 2.6], [3, 4, 2], [5, -4, 1.4], [-3, 6, 1.3]]) b.oval(sx + x, sy + y, r, r, 0xc4c0bc)
  } else b.oval(sx, sy, e.hour === 1 ? 10 : 14, e.hour === 1 ? 10 : 14, (x, y) => (e.hour === 2 && (y - sy) % 5 === 4 && y > sy ? mix(sun, hex(e.day.sky[3]), 0.55) : Math.hypot(x - sx, y - sy) < 8 ? 0xffffff : sun))
  return b
}

function clouds(e: Env, many: number, top: number, bottom: number, size: number, seed: number) {
  const b = new Buf(), tones = e.day.clouds.map(hex)
  for (let i = 0; i < many; i++) {
    const cx = ((i + rnd(seed + i) * 0.8) / many) * W, base = top + rnd(seed + i + 40) * (bottom - top), wide = size * (0.7 + rnd(seed + i + 80) * 0.8)
    const puffs = Array.from({ length: 7 }, (_, k) => {
      const f = (k - 3) / 3, r = wide * (0.17 + 0.2 * (1 - f * f) * (0.6 + 0.6 * rnd(seed + i * 9 + k)))
      return [cx + f * wide * 0.72, base - r * (0.55 + 0.4 * rnd(seed + i * 5 + k)), r]
    })
    for (let y = Math.floor(base - wide); y <= base; y++) for (let x = Math.floor(cx - wide * 1.2); x <= cx + wide * 1.2; x++) {
      let best = 0, light = 0
      for (const [px, py, r] of puffs) {
        const dx = (x - px) / r, dy = (y - py) / r, z = 1 - dx * dx - dy * dy
        if (z > 0 && z * r > best) { best = z * r; light = 0.52 - dx * 0.28 - dy * 0.5 }
      }
      if (best) b.set(((x % W) + W) % W, y, tones[Math.max(0, Math.min(3, Math.floor(light * 4 - ((y - base + wide * 0.16) > 0 ? 0.9 : 0) + dots(x, y) * 0.8 - 0.1)))])
    }
  }
  return b
}

/** Mirrors what is above, and moves. */
function water(out: Buf, y0: number, y1: number, e: Env, t: number, sunX = e.day.sunAt[0], mirror = 1) {
  const deep = hex(e.day.sea), shine = hex(e.day.sun), px = out.px, crest = mix(deep, hex(e.day.sky[4]), 0.62)
  for (let y = y0; y < y1; y++) {
    const d = (y - y0) / (y1 - y0), from = Math.max(0, y0 - 1 - Math.floor((y - y0) * mirror)) * W, thin = 0.2 - 0.13 * d
    const a = Math.sin(y * 1.3 + t * 2.1) * (0.6 + d * 2.6), near = 5 + d * 44
    for (let x = 0; x < W; x++) {
      const n = Math.sin(x * thin + y * 1.9 + t * 1.2) + Math.sin(x * 0.071 - t * 0.7 + y * 0.83)
      const sx = Math.max(0, Math.min(W - 1, Math.round(x + a + n * d * 2)))
      let c = mix(px[from + sx], deep, 0.36 + 0.34 * d)
      if (n > 1.5) c = mix(c, crest, 0.5)
      else if (n < -1.45) c = mix(c, 0x0a1030, 0.22)
      if (n > 0.75 && Math.abs(x - sunX) < near * (0.55 + 0.45 * Math.sin(y * 2.3))) c = mix(c, shine, 0.72)
      px[y * W + x] = c
    }
  }
}

function hills(e: Env, base: number, high: number, seed: number, color: string, far: number, snow = false) {
  const b = new Buf()
  const at = (x: number) => { const a = (x / W) * Math.PI * 2; return high * (0.5 + 0.24 * Math.sin(a * 2 + seed) + 0.16 * Math.sin(a * 5 + seed * 2.1) + 0.09 * Math.sin(a * 11 + seed * 3.7) + 0.05 * Math.sin(a * 23 + seed)) }
  const tone = [dark(color, 0.34), dark(color, 0.14), hex(color), pale(color, 0.2)].map((c) => e.c(c, far))
  const ice = ['#8fa3cc', '#c3d0e8', '#ffffff'].map((c) => e.c(c, far * 0.7))
  for (let x = 0; x < W; x++) {
    const top = base - at(x), slope = at(x + 2) - at(x - 2)
    for (let y = Math.floor(top); y < H; y++) {
      const v = 0.5 + slope * 0.16 + 0.28 * Math.sin(x * 0.35 + (y - top) * 0.55 + Math.sin(y * 0.2 + seed) * 2) - (y - top) / (high * 3) + (dots(x, y) - 0.5) * 0.35
      const white = snow && y - top < high * 0.26 - (at(x) < high * 0.55 ? 99 : 0) + 5 * Math.sin(x * 0.5)
      b.set(x, y, white ? ice[v < 0.35 ? 0 : v < 0.6 ? 1 : 2] : tone[Math.max(0, Math.min(3, Math.floor(v * 4)))])
    }
  }
  return b
}

// ---- things
const FONT: Record<string, string> = { I: '111010010010111', N: '101111111111101', T: '111010010010010', R: '110101110101101', A: '010101111101101', D: '110101101101110', E: '111100110100111' }
const write = (b: Buf, text: string, x: number, y: number, c: number, s = 1) => [...text].forEach((l, k) => [...FONT[l]].forEach((on, i) => on === '1' && b.rect(x + (k * 4 + (i % 3)) * s, y + Math.floor(i / 3) * s, s, s, c)))

const PAINTS = ['#c8433c', '#2f7fc0', '#e8a02c', '#3f9a5a', '#d96a34', '#7a4fa0', '#d8d2c0', '#2b6a78']
function box(b: Buf, e: Env, x: number, y: number, w: number, h: number, color: string, far = 0) {
  const base = e.c(color, far), hi = e.c(pale(color, 0.32), far), lo = e.c(dark(color, 0.3), far), edge = e.c(dark(color, 0.55), far)
  b.rect(x, y, w, h, (i, j) => (j === y ? hi : j >= y + h - 1 ? edge : i === x ? hi : i >= x + w - 1 ? edge : (i - x) % 3 === 1 ? lo : base))
  if (w > 14 && h > 6) b.rect(x + 3, y + 2, 5, 2, e.c(pale(color, 0.62), far))
}
function pile(b: Buf, e: Env, x: number, ground: number, cols: number, high: number, w: number, h: number, seed: number, far = 0) {
  for (let i = 0; i < cols; i++) for (let k = 0; k < Math.max(1, Math.round(high * (0.55 + 0.45 * rnd(seed + i)))); k++) box(b, e, x + i * w, ground - (k + 1) * h, w, h, pick(PAINTS, seed + i * 13 + k * 7), far)
}

function tower(b: Buf, e: Env, x: number, base: number, w: number, h: number, color: string, seed: number, far = 0) {
  const y = base - h, side = Math.floor(w * 0.3), shade = (t: number) => e.c(dark(color, t), far)
  const body = e.c(color, far), light = e.c(pale(color, 0.22), far), dim = shade(0.32), glassy = seed % 3 === 0
  b.rect(x, y, w, h, (i, j) => (i < x + 1 ? light : i >= x + w - side ? dim : (j - y) / h + dots(i, j) * 0.25 > 0.95 ? shade(0.12) : body))
  b.rect(x - 1, y, w + 2, 2, light); b.rect(x + w - side, y, side + 1, 2, body)
  const gap = glassy ? 3 : 4, tall = glassy ? 2 : 3
  for (let j = y + 5; j < base - 4; j += tall + (glassy ? 1 : 3)) for (let i = x + 2; i < x + w - 2; i += gap) {
    const n = seed * 31 + i * 7 + j * 13, inDark = i >= x + w - side
    const on = e.lit && rnd(n) < (e.hour === 3 ? 0.42 : 0.3)
    const c = on ? mix(pick([0xffe9a0, 0xffcf6a, 0xfff6d8, 0xa8dcff], n + 1), e.haze, far * 0.6) : e.c(inDark ? '#2c4268' : rnd(n) < 0.2 ? '#b8dcec' : '#4f7ea6', far + 0.05)
    b.rect(i, j, gap - 1, tall, c)
    if (!on && !inDark && !glassy) b.set(i, j, e.c('#a8d0e6', far))
  }
  const roof = seed % 5
  if (roof === 0) { b.rect(x + w * 0.3, y - 7, w * 0.4, 7, body); b.line(x + w / 2, y - 26, x + w / 2, y - 8, shade(0.4)); }
  else if (roof === 1) { b.rect(x + 3, y - 4, 7, 4, shade(0.2)); b.rect(x + w - 9, y - 6, 5, 6, shade(0.35)) }
  else if (roof === 2) { b.poly([[x + 1, y], [x + w / 2, y - w * 0.55], [x + w - 1, y]], (i) => (i < x + w / 2 ? body : dim)); b.line(x + w / 2, y - w * 0.55 - 12, x + w / 2, y - w * 0.55, shade(0.4)) }
  else if (roof === 3) { b.rect(x + 2, y - 3, w - 4, 3, body); b.rect(x + 5, y - 6, w - 10, 3, light) }
}

function pine(b: Buf, e: Env, x: number, base: number, h: number, far = 0, color = '#2f7a4c') {
  const tones = [dark(color, 0.45), dark(color, 0.2), hex(color), pale(color, 0.25)].map((c) => e.c(c, far))
  b.rect(x - 1, base - h * 0.14, 2, h * 0.14 + 1, e.c('#5b3a2a', far))
  for (let y = 0; y < h * 0.9; y++) {
    const part = (y / (h * 0.3)) % 1, wide = (y / h) * h * 0.24 + part * h * 0.1
    for (let i = -Math.round(wide); i <= wide; i++) b.set(x + i, Math.round(base - h + y), tones[Math.max(0, Math.min(3, Math.floor(1.9 - (i / (wide + 1)) * 1.4 - part * 0.9 + dots(x + i, y) * 0.9)))])
  }
}

function ship(e: Env) {
  const b = new Buf(236, 108), at = 96
  b.poly([[4, 62], [60, 62], [64, 66], [206, 66], [212, 56], [234, 54], [216, at + 4], [12, at + 4], [6, 84]], (x, y) => {
    if (y >= at - 8) return e.c(dark('#b8383c', (y - at + 8) * 0.035 + (x > 205 ? 0.15 : 0)))
    if (y >= at - 10) return e.c('#efe4cc')
    const v = 0.18 + (y - 62) * 0.012 - (x < 60 ? 0.05 : 0) + (x % 23 === 0 ? 0.12 : 0) + (y % 9 === 0 ? 0.08 : 0) + (dots(x, y) - 0.5) * 0.08
    return e.c(y < 58 + (x < 206 ? 10 : 0) && y < 68 ? pale('#2f4f8a', 0.2) : dark('#2f4f8a', clamp(v)))
  })
  b.line(64, 65, 206, 65, e.c('#8fb0dc')); b.line(212, 55, 233, 53, e.c('#a8c4e8')); b.line(4, 61, 60, 61, e.c('#a8c4e8'))
  write(b, 'INTRADE', 142, 71, e.c('#f6ead6'), 2)
  for (let i = 0; i < 6; i++) b.rect(20 + i * 7, 74, 3, 3, e.lit ? LAMP : e.c('#9cc8e4'))
  b.rect(219, 66, 3, 5, e.c('#c9cede')); b.rect(217, 70, 7, 2, e.c('#c9cede'))
  // cargo
  for (let i = 0; i < 8; i++) for (let k = 0; k < 2 + Math.floor(rnd(i + 3) * 3.6); k++) box(b, e, 63 + i * 18, 57 - k * 8, 18, 8, pick(PAINTS, i * 11 + k * 5 + 2))
  // bridge and funnel
  const wall = (x: number, y: number, w: number, h: number) => b.rect(x, y, w, h, (i, j) => e.c(i > x + w * 0.7 ? '#b9b6cc' : j === y ? '#ffffff' : '#ece6dc'))
  wall(24, 24, 30, 38); wall(20, 14, 38, 11)
  b.rect(21, 17, 36, 4, (x) => (e.lit ? (x % 5 ? 0xffe9a0 : e.c('#5a6488')) : e.c(x % 5 ? (x % 9 < 4 ? '#7fc4e4' : '#34608c') : '#dcd8d4')))
  for (let j = 29; j < 60; j += 8) { b.rect(24, j + 5, 30, 1, e.c('#9896b4')); for (let i = 27; i < 52; i += 5) b.rect(i, j, 3, 3, e.lit && rnd(i * j) < 0.65 ? LAMP : e.c('#3d6690')) }
  b.rect(8, 32, 13, 30, (x, y) => e.c(y > 37 && y < 46 ? (x > 16 ? '#a86a18' : '#f2ab27') : x > 16 ? '#7c2430' : '#c8323a')); b.rect(8, 30, 13, 3, e.c('#2a2745'))
  b.rect(37, 2, 2, 12, e.c('#8b8fb0')); b.rect(31, 5, 14, 2, e.c('#d8d6e0')); b.line(38, 8, 55, 14, e.c('#6a6e90'))
  b.rect(221, 34, 2, 21, e.c('#d8d6e0')); b.line(222, 36, 206, 56, e.c('#6a6e90'))
  if (e.lit) { b.set(222, 33, 0xffffff); b.set(38, 1, 0xff5a4a) }
  return b
}

function plane(e: Env, color: string) {
  const b = new Buf(170, 62), cy = 34
  // tail
  b.poly([[4, 6], [20, 6], [40, 27], [14, 30]], (x, y) => e.c(y > 12 && y < 16 ? '#ffe0a0' : x - y * 0.6 > 14 ? dark(color, 0.18) : color))
  b.poly([[2, 28], [30, 26], [34, 31], [8, 32]], e.c('#a9adc6'))
  // body: a cylinder lit from above
  for (let x = 6; x < 166; x++) {
    const r = x < 46 ? 4 + ((x - 6) / 40) * 6 : x > 140 ? 10 * Math.sqrt(Math.max(0, 1 - ((x - 140) / 26) ** 2)) : 10, mid = cy - (x < 46 ? (46 - x) * 0.09 : 0) + (x > 140 ? (x - 140) * 0.06 : 0)
    for (let y = Math.round(mid - r); y <= mid + r; y++) {
      const v = (y - mid) / 10
      b.set(x, y, e.c(v > 0.25 && v < 0.42 ? color : v < -0.6 ? '#ffffff' : v < 0.25 ? '#ece9ea' : v < 0.7 ? '#b9bcd2' : '#8a8eb0'))
    }
  }
  for (let x = 44; x < 142; x += 4) if (x < 86 || x > 92) b.rect(x, 31, 2, 3, e.lit ? 0xffe9a0 : e.c('#3d6690'))
  b.rect(87, 29, 5, 10, e.c('#c4c8dc')); b.rect(88, 30, 3, 8, e.c('#e4e4ec'))
  b.poly([[149, 27], [157, 28], [161, 32], [150, 32]], e.lit ? 0xffe9a0 : e.c('#34608c'))
  write(b, 'INTRADE', 48, 23, e.c(color))
  // wing, engine and wheels
  b.oval(84, 49, 9, 5, (x, y) => e.c(x > 89 ? '#3a3f60' : y < 47 ? '#f0eef0' : '#9498b8')); b.rect(74, 45, 3, 7, e.c(color))
  b.poly([[62, 39], [104, 40], [92, 44], [38, 55], [34, 53]], (x, y) => e.c(y - 39 < (104 - x) * 0.05 + 1 ? '#f4f2f2' : '#a4a8c4'))
  for (const x of [70, 146]) { b.rect(x + 1, 44, 2, 12, e.c('#8a8eb0')); b.oval(x + 1, 57, 3, 3, e.c('#23233c')); b.set(x + 1, 57, e.c('#c4c8dc')) }
  b.oval(77, 57, 3, 3, e.c('#23233c'))
  return b
}

function truck(e: Env, turn = 0) {
  const b = new Buf(128, 50)
  b.rect(2, 4, 88, 33, (x, y) => e.c(y < 6 ? '#ffffff' : y > 33 ? '#9a9ab4' : y > 25 && y < 30 ? '#f2ab27' : x > 86 ? '#a9a8c0' : x % 11 === 0 ? '#dcd6d0' : '#f1eae0'))
  write(b, 'INTRADE', 19, 11, e.c('#c8323a'), 2)
  b.rect(2, 37, 92, 3, e.c('#3a3f60')); b.rect(14, 40, 20, 2, e.c('#2a2745'))
  b.poly([[93, 11], [110, 11], [118, 23], [124, 26], [124, 40], [93, 40]], (x, y) => e.c(y < 13 ? '#f0766a' : x < 96 ? '#8c2430' : y > 34 ? '#94252f' : '#d8403e'))
  b.poly([[101, 14], [109, 14], [116, 24], [101, 24]], (x, y) => e.c(x + y < 126 ? '#c4ecf6' : '#5f9cc4'))
  b.rect(100, 24, 1, 14, e.c('#94252f')); b.rect(104, 27, 4, 1, e.c('#f1dfc0')); b.rect(120, 35, 6, 5, e.c('#c4c8dc')); b.rect(93, 4, 2, 10, e.c('#c4c8dc'))
  b.rect(122, 28, 3, 4, e.lit ? 0xfff6c8 : e.c('#fff3cc')); b.rect(2, 33, 2, 3, e.lit ? 0xff5a4a : e.c('#c8323a'))
  for (const x of [12, 24, 36, 78, 112]) {
    b.oval(x, 41, 6, 6, e.c('#1d1a30')); b.oval(x, 41, 3, 3, e.c('#a4a8c4'))
    b.set(x + [2, 0, -2, 0][turn], 41 + [0, 2, 0, -2][turn], e.c('#4a4f70')); b.set(x, 41, e.c('#4a4f70'))
  }
  return b
}

function crane(b: Buf, e: Env, x: number, ground: number, s: number, color: string, far = 0) {
  const c = e.c(color, far), hi = e.c(pale(color, 0.35), far), lo = e.c(dark(color, 0.35), far), wire = e.c(dark(color, 0.55), far)
  const top = ground - 128 * s, beam = ground - 92 * s, leg = Math.max(1, Math.round(5 * s))
  const bar = (x0: number, y0: number, x1: number, y1: number, w = leg) => { b.line(x0, y0, x1, y1, c, w); b.line(x0, y0, x1, y1, hi); if (w > 2) b.line(x0 + (Math.abs(x1 - x0) > Math.abs(y1 - y0) ? 0 : w - 1), y0 + (Math.abs(x1 - x0) > Math.abs(y1 - y0) ? w - 1 : 0), x1 + (Math.abs(x1 - x0) > Math.abs(y1 - y0) ? 0 : w - 1), y1 + (Math.abs(x1 - x0) > Math.abs(y1 - y0) ? w - 1 : 0), lo) }
  b.line(x, top, x - 130 * s, beam, wire); b.line(x, top, x - 70 * s, beam, wire); b.line(x + 4 * s, top, x + 88 * s, beam, wire)
  bar(x - 4 * s, ground, x, top); bar(x + 60 * s, ground, x + 50 * s, beam); bar(x, top, x + 50 * s, beam, Math.max(1, leg - 2))
  bar(x - 4 * s, ground - 40 * s, x + 58 * s, ground - 40 * s); b.line(x, ground - 40 * s, x + 50 * s, beam, lo, Math.max(1, leg - 3)); b.line(x + 56 * s, ground - 40 * s, x, beam, lo, Math.max(1, leg - 3))
  // the long arm, a lattice
  const from = Math.round(x - 136 * s), to = Math.round(x + 92 * s), deep = Math.max(2, Math.round(8 * s))
  b.rect(from, beam, to - from, 1, hi); b.rect(from, beam + deep, to - from, Math.max(1, Math.round(2 * s)), c)
  for (let i = from; i < to; i += deep) b.line(i, (i - from) % (deep * 2) ? beam : beam + deep, i + deep, (i - from) % (deep * 2) ? beam + deep : beam, lo)
  b.rect(x + 62 * s, beam - 12 * s, 24 * s, 12 * s, (i, j) => (j < beam - 11 * s ? hi : i > x + 80 * s ? lo : c))
  b.rect(x - 6 * s, ground - 3 * s, 14 * s, 4 * s, lo); b.rect(x + 54 * s, ground - 3 * s, 14 * s, 4 * s, lo)
}

function gulls(out: Buf, e: Env, t: number, y: number, many = 4) {
  const c = e.c(e.hour === 3 ? '#8f9fd0' : '#fbf7ee'), under = e.c('#8a8eb0')
  for (let i = 0; i < many; i++) {
    const x = Math.round(((t * (7 + i * 2) + i * 137) % (W + 60)) - 30), h = Math.round(y + i * 13 + Math.sin(t * 0.8 + i * 2) * 7), up = Math.floor(t * 4 + i) % 3
    out.set(x, h, c); out.set(x + 1, h, c)
    for (const s of [-1, 1]) for (let k = 1; k < 5; k++) out.set(x + (s < 0 ? 0 : 1) + s * k, h + [-Math.min(k, 3), -(k % 2), Math.floor(k / 2)][up], k > 3 ? under : c)
  }
}
function smoke(out: Buf, x: number, y: number, t: number, c: number, wind = -1, many = 7) {
  for (let i = 0; i < many; i++) {
    const age = (t * 0.45 + i / many) % 1, r = 1.5 + age * 6
    for (let j = -r; j <= r; j++) for (let k = -r; k <= r; k++) {
      const px = Math.round(x + wind * age * 42 + k + Math.sin(i * 3 + t) * 2), py = Math.round(y - age * 26 + j), old = out.get(px, py)
      if (k * k + j * j < r * r && old >= 0 && dots(px, py) > age) out.set(px, py, mix(old, c, 0.55))
    }
  }
}
function twinkle(out: Buf, t: number, horizon: number) {
  for (let i = 0; i < 26; i++) {
    const x = Math.floor(rnd(i + 70) * W), y = Math.floor(rnd(i + 170) * horizon * 0.6), on = Math.sin(t * (1 + rnd(i)) + i * 3)
    if (on > 0.4) { out.set(x, y, 0xffffff); if (on > 0.88) for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) out.set(x + a, y + b, 0x8f9fd0) }
  }
  const s = (t % 13) * 90
  if (s < 90) for (let k = 0; k < 16; k++) out.set(Math.round(380 - s - 0 + k), Math.round(30 + s * 0.45 - k * 0.45), mix(0xffffff, 0x1f2c66, k / 16))
}
const blink = (out: Buf, t: number, points: Point[], c = 0xff4a3a) => points.forEach(([x, y], i) => { if ((t * 0.8 + i * 0.37) % 1 < 0.5) { out.halo(x, y, 7, c, 0.7); out.rect(x, y, 2, 2, 0xffb0a0) } })

// ---- places
type Frame = (out: Buf, t: number) => void

/** Sky and clouds of a place. */
function above(e: Env, horizon: number, cloudBottom: number, sunAt?: Point): Frame {
  const back = sky(e, horizon, sunAt), far = clouds(e, 7, 60, cloudBottom, 26, e.hour * 7 + 3), near = clouds(e, 4, 30, cloudBottom * 0.72, 52, e.hour * 5 + 60)
  return (out, t) => {
    out.px.set(back.px)
    if (e.hour === 3) twinkle(out, t, horizon)
    out.blit(far, t * 1.2, 0, true); out.blit(near, t * 2.8, 0, true)
  }
}

function port(e: Env): Frame {
  const air = above(e, 196, 150), land = new Buf(), front = new Buf(), boat = ship(e), horizon = 198
  land.blit(hills(e, 200, 46, 2, '#4f7f8a', 0.5), 0, 0); land.blit(hills(e, 203, 24, 5, '#3f7a62', 0.28), 0, 0)
  for (const [x, s] of [[70, 0.32], [118, 0.32], [420, 0.36], [462, 0.36]]) crane(land, e, x, 198, s, '#8a5a80', 0.35)
  pile(land, e, 20, 199, 12, 3, 9, 4, 5, 0.3); pile(land, e, 380, 199, 11, 4, 9, 4, 9, 0.3)
  // the quay
  front.rect(0, 236, W, 64, (x, y) => e.c(y < 238 ? '#e4d8c4' : y < 243 ? '#7d7688' : dark('#9a92a0', 0.05 + (y - 243) * 0.006 + (x % 48 === 0 || (y - 243) % 19 === 18 ? 0.25 : 0) + (dots(x, y) > 0.8 && rnd(x * y) < 0.3 ? 0.12 : 0))))
  for (let x = 6; x < W; x += 12) front.poly([[x, 238], [x + 6, 238], [x + 3, 243], [x - 3, 243]], e.c('#f2ab27'))
  for (let x = 96; x < 330; x += 58) { front.rect(x, 229, 7, 8, (i) => e.c(i < x + 2 ? '#7a7e9c' : '#33334e')); front.rect(x - 2, 227, 11, 3, e.c('#5a5e7c')) }
  crane(front, e, 292, 240, 1.32, '#e2683c')
  pile(front, e, 372, 252, 5, 7, 28, 12, 21)
  for (const x of [366, 236]) { front.rect(x, 180, 2, 58, e.c('#4a4f70')); front.rect(x - 6, 178, 14, 3, e.c('#4a4f70')); if (e.lit) front.rect(x - 5, 181, 12, 1, 0xfff6d0) }
  const cable = e.c('#3a2f48'), load = new Buf(26, 11); box(load, e, 0, 0, 26, 11, '#2f7fc0')
  const lift = new Buf(34, 22)
  lift.rect(4, 8, 18, 9, (x, y) => e.c(y < 10 ? '#ffd76b' : '#e8a02c')); lift.rect(6, 0, 12, 1, e.c('#2a2745')); lift.rect(6, 0, 1, 9, e.c('#2a2745')); lift.rect(17, 0, 1, 9, e.c('#2a2745')); lift.rect(9, 3, 4, 6, e.c('#2f6fae')); lift.rect(10, 1, 3, 3, e.c('#efb78b'))
  lift.rect(23, 0, 2, 18, e.c('#4a4f70')); lift.rect(24, 16, 9, 1, e.c('#4a4f70')); lift.rect(26, 8, 8, 8, (x, y) => e.c(y === 8 ? '#e0b27a' : x === 29 ? '#e8dcc0' : '#b07a48')); for (const x of [8, 19]) { lift.oval(x, 18, 3, 3, e.c('#1d1a30')); lift.set(x, 18, e.c('#a4a8c4')) }
  const back = new Buf(34, 22); lift.px.forEach((c, i) => (back.px[Math.floor(i / 34) * 34 + 33 - (i % 34)] = c))
  return (out, t) => {
    air(out, t); out.blit(land, 0, 0)
    water(out, horizon, 238, e, t, undefined, 1.6)
    out.blit(boat, 62, 135 + Math.round(Math.sin(t * 0.9)), false)
    smoke(out, 74, 163, t, e.c('#cfc8d4'), -0.7, 5)
    gulls(out, e, t, 70)
    const go = (t % 16) / 16, side = go < 0.35 ? 0 : go < 0.5 ? (go - 0.35) / 0.15 : go < 0.85 ? 1 : 1 - (go - 0.85) / 0.15
    const down = go < 0.35 ? Math.sin((go / 0.35) * Math.PI) : go > 0.5 && go < 0.85 ? Math.sin(((go - 0.5) / 0.35) * Math.PI) : 0
    const x = Math.round(150 + side * 176), y = Math.round(140 + down * (side ? 76 : 26)), full = go > 0.175 && go < 0.675
    out.blit(front, 0, 0)
    out.rect(x + 4, 128, 18, 5, cable); out.line(x + 6, 132, x + 3, y, cable); out.line(x + 19, 132, x + 22, y, cable); out.rect(x, y, 26, 2, cable)
    if (full) out.blit(load, x, y + 2)
    const w = (t * 13) % 460
    w < 230 ? out.blit(lift, 100 + w, 246) : out.blit(back, 560 - w, 246)
    if (e.lit) { for (const p of [366, 236]) { out.halo(p + 1, 184, 30, LAMP, 0.6); out.halo(p + 1, 246, 34, LAMP, 0.3) } blink(out, t, [[291, 69], [113, 117]]) }
  }
}

function sea(e: Env): Frame {
  const at = e.day.sunAt, horizon = 178, low: Point = e.hour === 2 ? [352, 156] : e.hour === 0 ? [384, 128] : at
  const air = above(e, horizon, 150, low), land = new Buf(), boat = ship(e)
  const isle = hills(e, 184, 34, 8, '#4a7a86', 0.55)
  land.rect(0, 150, 150, 30, (x, y) => (x < 128 - (y < 165 ? (165 - y) * 3 : 0) ? isle.get(x, y) : -1))
  // lighthouse on a rock
  land.poly([[424, 181], [432, 170], [442, 164], [462, 163], [474, 170], [480, 180], [480, 184]], (x, y) => e.c(dark('#7a6a78', clamp((x - 430) * 0.008 + (y - 164) * 0.012 + dots(x, y) * 0.2)), 0.12))
  land.poly([[447, 164], [450, 118], [459, 118], [462, 164]], (x, y) => e.c(x > 457 ? (Math.floor((y - 118) / 11) % 2 ? '#8c2430' : '#b9b6cc') : Math.floor((y - 118) / 11) % 2 ? '#d8403e' : '#fbf4e4', 0.1))
  land.rect(447, 115, 15, 3, e.c('#3a3f60', 0.1)); land.rect(450, 107, 9, 8, e.lit ? 0xfff2b0 : e.c('#a8dcec', 0.1)); land.poly([[448, 107], [454.5, 100], [461, 107]], e.c('#b8383c', 0.1))
  const tones = [0.62, 0.4, 0.2].map((k) => mix(hex(e.day.sea), hex(e.day.sky[4]), k * 0.45)), foam = mix(hex(e.day.sky[4]), 0xffffff, 0.45)
  return (out, t) => {
    air(out, t); out.blit(land, 0, 0)
    if (e.lit) {
      const a = t * 0.7, dir = Math.cos(a), long = Math.abs(dir) * 210
      for (let k = 6; k < long; k++) for (let j = -k * 0.07; j <= k * 0.07; j++) { const x = Math.round(454 + Math.sign(dir) * k), y = Math.round(111 + j), old = out.get(x, y); if (old >= 0 && dots(x, y) > k / 230) out.set(x, y, mix(old, 0xfff2b0, 0.35)) }
      out.halo(454, 111, 16, 0xfff2b0, 0.8)
    }
    const small = Math.round((t * 2) % (W + 40)) - 20
    out.rect(small, 175, 14, 3, e.c('#3a4a70', 0.4)); out.rect(small + 2, 171, 3, 4, e.c('#e4dcd4', 0.4)); out.rect(small + 6, 173, 6, 2, e.c('#b8504a', 0.4))
    water(out, horizon, H, e, t, low[0], 1.3)
    gulls(out, e, t, 74, 5)
    const bob = Math.sin(t * 1.1) * 2.4, x0 = 132 + Math.sin(t * 0.13) * 22
    // the ship goes up and down more at the ends
    for (let i = 0; i < boat.w; i++) { const down = Math.round(130 + bob + (i / boat.w - 0.5) * Math.cos(t * 1.1) * 3); for (let y = 0; y < boat.h; y++) { const c = boat.px[y * boat.w + i]; if (c >= 0 && y + down < 229 + Math.sin(i * 0.12 - t * 2.4) * 1.6) out.set(Math.round(x0) + i, y + down, c) } }
    smoke(out, x0 + 14, 159 + bob, t, e.c('#d8d0da'), -1.2, 9)
    for (let i = 0; i < 74; i++) { const n = rnd(i + Math.floor(t * 6)), side = i < 44; out.rect(x0 + (side ? 212 + n * 18 - i * 0.4 : 4 - n * 40), 227 + Math.sin(i) * 3 + (side ? -rnd(i) * 6 : 1), side ? 2 : 4, 1, foam) }
    // big waves in front
    for (let k = 0; k < 3; k++) for (let x = 0; x < W; x++) {
      const y0 = 238 + k * 19 + Math.sin(x * 0.032 + t * (0.7 + k * 0.3) + k * 2) * (4 + k * 1.6) + Math.sin(x * 0.085 - t * 1.1 + k) * 2, y = Math.round(y0)
      for (let j = 0; j < 7 + k * 3; j++) { const old = out.get(x, y + j); if (old >= 0 && dots(x, y + j) > j / (7 + k * 3)) out.set(x, y + j, mix(old, tones[k], 0.8)) }
      if (Math.sin(x * 0.21 + k * 4 + t * 0.6) > 0.15) out.set(x, y, foam)
    }
    // a dolphin says hello
    const d = (t % 17) - 3
    if (d > 0 && d < 2.4) for (let i = 0; i < 26; i++) {
      const p = d - i * 0.022, x = 360 + p * 26, y = 246 - Math.sin((p / 2.2) * Math.PI) * 26, r = i < 4 ? 1 + i * 0.5 : 3.4 * (1 - (i - 4) / 24)
      if (p > 0 && y < 247) { out.oval(x, y, r, r, (_, j) => e.c(j > y ? '#c4d4e0' : '#4f7396')); if (i === 11) out.poly([[x - 2, y - 2], [x - 5, y - 8], [x + 3, y - 3]], e.c('#3d5f82')); if (i === 25) out.poly([[x + 1, y], [x - 6, y - 4], [x - 5, y + 4]], e.c('#3d5f82')) }
    }
  }
}

function airport(e: Env): Frame {
  const air = above(e, 192, 138), land = new Buf(), jet = plane(e, '#c8323a'), other = plane(e, '#2b7a7c')
  land.blit(hills(e, 196, 40, 4, '#5a7f92', 0.5), 0, 0); land.blit(hills(e, 199, 20, 9, '#4a8260', 0.3), 0, 0)
  // terminal with a curved roof
  for (let x = 74; x < 316; x++) {
    const top = Math.round(150 - 15 * Math.sin(((x - 74) / 242) * Math.PI) - 5 * Math.sin(((x - 74) / 242) * Math.PI * 3))
    for (let y = top; y < 200; y++) {
      const j = y - top, frame = (x - 74) % 11 === 0 || (y - 150) % 12 === 11
      land.set(x, y, j < 2 ? e.c('#ffffff') : j < 5 ? e.c('#a9adc6') : j < 7 ? e.c('#5f6488') : frame ? e.c('#e4e2e6') : e.lit ? mix(rnd(Math.floor((x - 74) / 11) * 17 + Math.floor((y - 150) / 12)) < 0.75 ? 0xffdc8a : 0xc98a52, 0x3a2f58, j / 130 + dots(x, y) * 0.12) : e.c(mix(0x8fd0ea, 0x2f6a98, clamp(((x + y) % 46) / 46 + dots(x, y) * 0.3 - 0.2))))
    }
  }
  write(land, 'INTRADE', 168, 124, e.lit ? 0xffe9a0 : e.c('#c8323a'), 2)
  // control tower
  land.poly([[394, 200], [398, 118], [412, 118], [416, 200]], (x, y) => e.c(x > 408 ? '#9a98b4' : (y - 118) % 16 === 0 ? '#c4c0c8' : '#ebe4da'))
  land.poly([[384, 100], [426, 100], [418, 119], [392, 119]], (x, y) => (y < 114 && y > 102 ? (x % 7 === 0 ? e.c('#d8d6e0') : e.lit ? 0xa8ecd8 : e.c(x + y < 505 ? '#a8e0f0' : '#3d7aa4')) : e.c('#5a5e7c')))
  land.rect(382, 97, 46, 3, e.c('#ebe4da')); land.rect(404, 80, 2, 17, e.c('#8a8eb0')); land.rect(396, 90, 18, 2, e.c('#c8323a'))
  // ground
  land.rect(0, 198, W, 102, (x, y) => e.c(y < 206 ? (dots(x, y) > 0.6 ? '#6fa05c' : '#5a8c52') : y < 226 ? dark('#8d8a98', 0.05 + (x % 60 === 0 ? 0.15 : 0) + dots(x, y) * 0.06) : y < 236 ? (dots(x, y) > 0.5 ? '#5f9455' : '#4f844c') : dark('#5b5a6c', (y - 236) * 0.003 + dots(x, y) * 0.07)))
  land.rect(0, 237, W, 1, e.c('#ece6dc'))
  for (let x = -10; x < W; x += 46) land.poly([[x + 8, 262], [x + 34, 262], [x + 30, 267], [x + 2, 267]], e.c('#f1eae0'))
  land.rect(330, 176, 2, 30, e.c('#c4c8dc'))
  return (out, t) => {
    air(out, t); out.blit(land, 0, 0)
    for (let k = 0; k < 18; k++) out.rect(332 + k, 177 + Math.round(Math.sin(t * 5 + k * 0.5) * k * 0.09 + k * 0.12), 1, Math.max(2, 6 - Math.floor(k / 4)), e.c(Math.floor(k / 4) % 2 ? '#fbf4e4' : '#e2683c'))
    if (e.lit) { out.halo(405, 109, 26, 0xa8ecd8, 0.45); for (let x = 90; x < 316; x += 44) out.halo(x, 200, 22, LAMP, 0.35) }
    out.blit(jet, 120, 162)
    // carts go by
    for (const [v, x0, color] of [[17, 0, '#e8a02c'], [-23, 260, '#2f7fc0']] as const) {
      const x = Math.round((((t * v + x0) % 560) + 560) % 560) - 60
      for (let k = 0; k < 3; k++) { const a = x + k * 13; box(out, e, a, 216, 11, 6, k === (v > 0 ? 2 : 0) ? color : pick(PAINTS, k + x0)); out.rect(a + 1, 222, 2, 2, e.c('#1d1a30')); out.rect(a + 8, 222, 2, 2, e.c('#1d1a30')) }
    }
    // one leaves the runway, and is in the sky
    const f = (t % 15) / 15, x = -180 + f * 860, up = Math.max(0, f - 0.3) ** 1.6 * 330, tilt = Math.min(0.22, Math.max(0, f - 0.27) * 1.6)
    for (let i = 0; i < other.w; i++) for (let y = 0; y < (up > 26 ? 56 : other.h); y++) { const c = other.px[y * other.w + i]; if (c >= 0) out.set(Math.round(x + i), Math.round(198 + y - up - (i - 60) * tilt), c) }
    if (e.lit) for (let i = 0; i < 24; i++) { const on = Math.floor(t * 9) % 24 === i; out.rect(i * 21, 279, 2, 2, on ? 0xffffff : 0x7fd0ff); out.halo(i * 21, 279, on ? 12 : 6, 0x7fd0ff, 0.6) }
    if (e.lit) blink(out, t, [[404, 78], [124, 167]])
  }
}

function skyline(e: Env, base: number, k = 1) {
  const b = new Buf()
  for (let x = -6, i = 0; x < W; i++) { const w = 15 + Math.floor(rnd(i + 4) * 16); tower(b, e, x, base, w, (40 + rnd(i + 90) * 74) * k, pick(['#7a86a8', '#8a7a9c', '#6f8fa8'], i), i, 0.52); x += w }
  for (let x = -10, i = 0; x < W; i++) { const w = 20 + Math.floor(rnd(i + 44) * 18); if (rnd(i + 700) < 0.86) tower(b, e, x, base, w, (36 + rnd(i + 190) ** 1.5 * 92) * k, pick(['#b07a68', '#5f7f9e', '#a89878', '#7a6a94'], i + 9), i + 30, 0.24); x += w + 1 }
  return b
}
function city(e: Env): Frame {
  const air = above(e, 200, 140), back = skyline(e, 222), front = new Buf(), road = new Buf(), shore = 238
  for (let x = -4, i = 0; x < W; i++) { const w = 26 + Math.floor(rnd(i + 344) * 20), h = 24 + rnd(i + 290) ** 1.4 * (x > 300 && x < 440 ? 118 : 74); tower(front, e, x, 224, w, h, pick(['#c86a52', '#3f6f96', '#d0a468', '#5a4f86', '#4f8a86'], i + 21), i + 63); x += w + 2 + Math.floor(rnd(i) * 6) }
  for (let x = 4; x < W; x += 17) { const h = 9 + rnd(x) * 6; front.oval(x, 222 - h / 2, h * 0.6, h * 0.55, (i, y) => e.c(i - x + y - 222 + h / 2 < -2 ? '#7ab868' : dots(i, y) > 0.6 ? '#3f7f4c' : '#4f9858')) }
  road.rect(0, 222, W, 3, e.c('#e4dcd0')); road.rect(0, 225, W, 7, e.c('#5a586c')); road.rect(0, 232, W, 6, (x, y) => e.c(x % 40 > 30 ? '#6a6478' : y === 232 ? '#b8aeb0' : '#8f8694'))
  for (let x = 20; x < W; x += 56) { road.rect(x, 200, 1, 23, e.c('#3a3f60')); road.rect(x - 3, 199, 8, 2, e.c('#3a3f60')); if (e.lit) road.rect(x - 2, 201, 6, 1, 0xfff6d0) }
  const blimp = new Buf(74, 40)
  blimp.poly([[2, 5], [12, 5], [16, 16], [12, 29], [2, 29], [7, 17]], e.c('#c8323a')); blimp.oval(41, 16, 32, 13, (x, y) => e.c(y < 8 ? '#fff6e0' : y < 17 ? '#f4d890' : y < 23 ? '#f2ab27' : '#b06a1c')); blimp.rect(32, 29, 18, 6, e.c('#4a4f70')); for (let x = 34; x < 48; x += 4) blimp.rect(x, 30, 2, 2, e.lit ? LAMP : e.c('#a8dcec')); write(blimp, 'INTRADE', 28, 13, e.c('#8c2430'))
  return (out, t) => {
    air(out, t)
    out.blit(blimp, W + 30 - ((t * 5) % (W + 130)), 62 + Math.sin(t * 0.6) * 5)
    out.blit(back, 0, 0); out.blit(front, 0, 0)
    if (e.lit) for (let i = 0; i < 40; i++) if (rnd(i + Math.floor(t * 0.4 + rnd(i) * 5) * 3) < 0.5) { const x = Math.floor(rnd(i + 20) * W), y = 130 + Math.floor(rnd(i + 60) * 86), c = front.get(x, y); if (c > 0xe0a000) out.rect(x, y, 2, 2, mix(c, 0x2a2048, 0.75)) }
    out.blit(road, 0, 0)
    for (let i = 0; i < 13; i++) {
      const v = i % 2 ? 1 : -1, x = Math.round((((t * v * (22 + rnd(i) * 14) + i * 71) % 540) + 540) % 540) - 30, y = v > 0 ? 226 : 223, c = pick(PAINTS, i + 2), long = i % 5 === 0 ? 20 : 12
      out.rect(x, y, long, 4, e.c(c)); out.rect(x + (long > 12 ? 1 : 3), y - 2, long > 12 ? 18 : 6, 2, e.lit ? LAMP : e.c('#a8dcec')); out.rect(x + 2, y + 4, 2, 1, e.c('#1d1a30')); out.rect(x + long - 4, y + 4, 2, 1, e.c('#1d1a30'))
      if (e.lit) { out.halo(v > 0 ? x + long + 3 : x - 3, y + 2, 8, 0xfff2b0, 0.75); out.set(v > 0 ? x : x + long - 1, y + 1, 0xff4a3a) }
    }
    if (e.lit) for (let x = 20; x < W; x += 56) out.halo(x + 1, 204, 17, LAMP, 0.5)
    water(out, shore, H, e, t, undefined, 1.7)
    const tug = Math.round((t * 6) % 580) - 60
    out.poly([[tug, 262], [tug + 46, 260], [tug + 40, 270], [tug + 4, 270]], (_, y) => e.c(y > 267 ? '#8c2430' : y < 262 ? '#fbf4e4' : '#2b6a78')); out.rect(tug + 10, 250, 16, 11, e.c('#f1eae0')); out.rect(tug + 12, 253, 12, 3, e.lit ? LAMP : e.c('#3d6690')); out.rect(tug + 14, 243, 5, 7, e.c('#e2683c'))
    smoke(out, tug + 16, 243, t, e.c('#d8d0da'), -0.5, 4)
  }
}

function highway(e: Env): Frame {
  const air = above(e, 190, 120), far = hills(e, 204, 116, 1.3, '#6a7aa4', 0.45, true), mid = hills(e, 212, 58, 6, '#4f8272', 0.26), near = new Buf(), front = new Buf(), road = new Buf()
  for (let i = 0; i < 46; i++) pine(near, e, Math.floor(((i + rnd(i) * 0.8) / 46) * W), 232 + Math.floor(rnd(i + 9) * 5), 26 + rnd(i + 50) * 36, 0.1)
  near.rect(0, 230, W, 14, (x, y) => (near.get(x, y) >= 0 && y < 234 ? near.get(x, y) : e.c(dots(x, y) > 0.6 ? '#7ab05c' : '#5f9a52')))
  road.rect(0, 240, W, 60, (x, y) => e.c(y < 242 ? '#e4dcd0' : y > 283 ? (dots(x, y) > 0.5 ? '#6fa856' : '#4f8a4a') : y > 281 ? '#e4dcd0' : dark('#64627a', (dots(x, y) > 0.8 ? 0.1 : 0) + (y - 242) * 0.004)))
  for (let i = 0; i < 26; i++) { const x = i * 18.5; front.rect(x, 236, 2, 9, e.c('#a9adc6')) }
  front.rect(0, 236, W, 4, (_, y) => e.c(y === 236 ? '#ffffff' : y === 238 ? '#7a7e9c' : '#c4c8dc'))
  for (let i = 0; i < 60; i++) { const x = Math.floor(rnd(i + 5) * W), h = 4 + rnd(i) * 9; for (let k = -2; k < 3; k++) front.line(x + k, 299, x + k * 2, 299 - h, e.c(k < 0 ? '#8ac468' : '#4a8a4c')); if (i % 4 === 0) front.rect(x, 298 - h, 2, 2, e.c(pick(['#ffd76b', '#f0766a', '#ffffff'], i))) }
  const trucks = [0, 1, 2, 3].map((k) => truck(e, k))
  return (out, t) => {
    air(out, t); out.blit(far, -t * 1.5, 0, true); out.blit(mid, -t * 6, 0, true); out.blit(near, -t * 26, 0, true); out.blit(road, 0, 0)
    for (let x = -((t * 90) % 44); x < W; x += 44) out.rect(x, 260, 22, 2, e.c('#ffe9b0'))
    const c = Math.round(W + 60 - ((t * 120) % (W + 700)))
    out.rect(c, 246, 26, 6, e.c('#2f7fc0')); out.poly([[c + 5, 246], [c + 9, 241], [c + 18, 241], [c + 22, 246]], e.c('#a8dcec')); for (const k of [4, 19]) { out.oval(c + k + 1, 252, 2.5, 2.5, e.c('#1d1a30')) }
    if (e.lit) out.halo(c - 6, 249, 18, 0xfff2b0, 0.7)
    out.blit(front, -t * 90, 0, true)
    const x = Math.round(186 + Math.sin(t * 0.25) * 34), y = 230 + (Math.floor(t * 9) % 3 === 0 ? 1 : 0)
    out.rect(x + 4, 276, 120, 3, e.c('#33324a')); out.blit(trucks[Math.floor(t * 14) % 4], x, y)
    smoke(out, x + 93, y + 4, t * 2, e.c('#cfc8d4'), -1.6, 6)
    if (e.lit) { for (let k = 0; k < 74; k++) for (let j = -k * 0.18; j < k * 0.26; j++) { const px = x + 125 + k, py = Math.round(y + 30 + j), old = out.get(px, py); if (old >= 0 && dots(px, py) > k / 80) out.set(px, py, mix(old, 0xfff2b0, 0.42)) } out.halo(x + 124, y + 30, 12, 0xffffff, 0.8) }
    if (e.hour === 3) for (let i = 0; i < 14; i++) { const a = Math.sin(t * 1.4 + i * 2); if (a > 0) out.halo(((rnd(i) * W - t * 26) % W + W) % W, 214 + Math.sin(t + i) * 12, 4, 0xd8ff8a, a) }
  }
}

function office(e: Env): Frame {
  const inside = env(e.hour, e.hour === 3 ? [0.8, 0.68, 0.72] : e.hour === 2 ? [1, 0.8, 0.74] : [1, 0.97, 0.94]), c = inside.c
  const air = above(e, 200, 140, e.hour === 2 ? [262, 150] : [262, 82]), town = skyline(e, 230, 0.86), room = new Buf()
  room.rect(0, 0, W, 226, (x, y) => c(dark('#b0705c', 0.12 + (y < 40 ? 0.12 : 0) + (x % 16 === 0 ? 0.1 : 0) + (dots(x, y) > 0.9 ? 0.06 : 0))))
  room.rect(0, 206, W, 4, c('#6a3a34')); room.rect(0, 210, W, 16, (x, y) => c(y === 210 ? '#a8644c' : '#84483c'))
  room.rect(0, 226, W, 74, (x, y) => c(dark('#a8683e', (((y - 226) >> 4) * 37 + x) % 74 === 0 || (y - 226) % 16 === 0 ? 0.35 : 0.06 + 0.12 * rnd(((y - 226) >> 4) * 9 + Math.floor((((y - 226) >> 4) * 37 + x) / 74)) + (Math.sin(x * 0.2 + Math.sin(y * 0.9)) > 0.93 ? 0.1 : 0))))
  // big window
  const L = 132, R = 368, T = 44, B = 190
  room.rect(L - 6, T - 6, R - L + 12, B - T + 16, (x, y) => c(y < T - 4 || x < L - 4 ? '#f6ead6' : y > B + 6 ? '#a89888' : '#dcc8ac'))
  room.rect(L, T, R - L, B - T, -1)
  for (const x of [L + 78, L + 156]) room.rect(x, T, 4, B - T, (i) => c(i === x ? '#f6ead6' : '#b8a48c'))
  room.rect(L, T + 40, R - L, 3, (_, y) => c(y === T + 40 ? '#f6ead6' : '#b8a48c'))
  for (const [x, s] of [[L - 22, 1], [R + 2, -1]]) for (let i = 0; i < 20; i++) room.rect(x + i, T - 10, 1, B - T + 22 - Math.round(Math.sin(i * 0.5) * 2), c(dark('#2b6a78', 0.12 + 0.24 * (0.5 + 0.5 * Math.sin(i * 1.25 + s)))))
  room.rect(L - 28, T - 13, R - L + 56, 3, c('#e8b04c'))
  // shelf with books, a globe and a ship
  room.rect(394, 70, 82, 156, (x, y) => c(x < 397 || x > 472 || y < 73 ? '#7c4a34' : '#4a2c30'))
  for (let k = 0; k < 4; k++) {
    room.rect(394, 104 + k * 34, 82, 4, (_, y) => c(y === 104 + k * 34 ? '#b87650' : '#7c4a34'))
    for (let x = 398, i = 0; x < 468; i++) { const w = 3 + Math.floor(rnd(i + k * 20) * 4), h = 17 + rnd(i + k * 31) * 10; if ((k === 1 && x > 428) || (k === 0 && x < 424)) { x += w; continue } room.rect(x, 104 + k * 34 - h, w, h, (a, y) => c(a === x ? pale(pick(PAINTS, i + k * 7), 0.3) : y > 104 + k * 34 - h + 3 && y < 104 + k * 34 - h + 6 ? '#ffe0a0' : pick(PAINTS, i + k * 7))); x += w }
  }
  room.oval(410, 90, 10, 10, (x, y) => c(Math.sin(x * 0.6 + 1) + Math.sin(y * 0.7 + x * 0.3) > 0.5 ? '#5fa85a' : x + y < 494 ? '#7fc4ea' : '#2f7fc0')); room.rect(404, 101, 12, 3, c('#e8b04c'))
  const toy = ship(inside); for (let y = 0; y < 36; y++) for (let x = 0; x < 40; x++) { const p = toy.get(x * 6, y * 3); if (p >= 0 && x < 39) room.set(430 + x, 103 + y, p) }
  room.rect(429, 137, 40, 1, c('#e8b04c'))
  // map on the wall and clock
  room.rect(24, 66, 82, 54, (x, y) => c(x < 27 || x > 102 || y < 69 || y > 116 ? '#8a5a34' : Math.sin(x * 0.17) + Math.sin(y * 0.24 + x * 0.09) + 0.4 * Math.sin(x * 0.6 + y * 0.4) > 0.55 ? '#c8a868' : '#efe0b8'))
  for (const [x, y] of [[44, 84], [78, 92], [62, 104]]) { room.rect(x, y, 2, 2, c('#c8323a')); room.line(x, y, 88, 78, c('#c8323a')) }
  // plant pot
  room.poly([[100, 206], [126, 206], [122, 232], [104, 232]], (x) => c(x > 118 ? '#a04c34' : '#d8744c')); room.rect(98, 203, 30, 5, c('#e88a5c'))
  const desk = new Buf()
  desk.rect(148, 212, 232, 8, (_, y) => c(y < 214 ? '#e0a068' : y < 217 ? '#b87444' : '#7c4430')); desk.rect(156, 220, 60, 62, (x, y) => c((y - 220) % 20 === 19 || x === 156 ? '#6a3a2c' : '#99583a')); desk.rect(362, 220, 8, 62, c('#7c4430'))
  for (let k = 0; k < 3; k++) desk.rect(182, 228 + k * 20, 9, 2, c('#ffd076'))
  desk.rect(236, 166, 62, 40, c('#23233c')); desk.rect(262, 206, 9, 6, c('#4a4f70')); desk.rect(254, 210, 26, 2, c('#5a5e7c')); desk.rect(302, 172, 44, 34, c('#23233c')); desk.rect(320, 206, 8, 6, c('#4a4f70')); desk.rect(314, 210, 20, 2, c('#5a5e7c'))
  desk.rect(238, 209, 42, 3, c('#e4e2e6')); desk.rect(214, 202, 9, 10, (x) => c(x > 219 ? '#a83038' : '#e05048')); desk.rect(223, 204, 3, 5, c('#a83038'))
  desk.rect(162, 206, 30, 6, (x, y) => c(y % 2 ? '#fbf4e4' : '#c4b8a8')); desk.rect(166, 203, 24, 3, c('#2f7fc0'))
  // lamp
  desk.rect(350, 209, 16, 3, c('#e8b04c')); desk.line(358, 209, 364, 186, c('#e8b04c'), 2); desk.line(364, 186, 352, 172, c('#e8b04c'), 2); desk.poly([[344, 170], [356, 166], [362, 178], [342, 182]], c('#d8403e'))
  return (out, t) => {
    air(out, t); out.blit(town, 0, 0)
    for (let i = 0; i < 40; i++) { const x = L + ((i * 53 + t * 2) % (R - L)), y = T + ((i * 31) % (B - T)); if ((x - y * 0.7 + 400) % 90 < 8) for (let k = 0; k < 9; k++) { const o = out.get(Math.round(x + k), Math.round(y - k)); if (o >= 0) out.set(Math.round(x + k), Math.round(y - k), mix(o, 0xffffff, 0.22)) } }
    out.blit(room, 0, 0)
    // light of the window on the floor
    if (!e.lit || e.hour === 2) for (let y = 228; y < H; y++) for (let x = L - (y - 226) * 0.9; x < R - (y - 226) * 0.9; x++) { const f = Math.floor(x + (y - 226) * 0.9 - L), i = Math.floor(x); if (f % 78 > 4 && f > 0 && i >= 0) out.set(i, y, mix(out.get(i, y), hex(e.day.sun), 0.24)) }
    // leaves
    for (let i = 0; i < 11; i++) { const a = -Math.PI / 2 + (i - 5) * 0.27 + Math.sin(t * 0.9 + i) * 0.035, long = 44 - Math.abs(i - 5) * 3; for (let k = 0; k < long; k++) { const f = k / long, x = 113 + Math.cos(a) * k + (i - 5) * f * f * 2.4, y = 204 + Math.sin(a) * k + f * f * Math.abs(i - 5) * 4, w = Math.sin(f * Math.PI) * 4.4; for (let j = -w; j <= w; j++) out.set(Math.round(x + j), Math.round(y + j * 0.3), c(Math.abs(j) < 0.6 ? '#a4d88a' : j < 0 ? '#5fae5c' : '#2f7a4c')) } }
    // clock
  out.oval(380 + 5, 58, 11, 11, c('#7c4a34')); out.oval(385, 58, 9, 9, c('#fbf4e4')); const m = t * 0.4; out.line(385, 58, 385 + Math.round(Math.sin(m) * 7), 58 - Math.round(Math.cos(m) * 7), c('#23233c')); out.line(385, 58, 385 + Math.round(Math.sin(m / 12) * 4), 58 - Math.round(Math.cos(m / 12) * 4), c('#c8323a'))
    out.blit(desk, 0, 0)
    // screens
    out.rect(238, 168, 58, 36, 0x14284a); for (let y = 176; y < 204; y += 9) out.rect(238, y, 58, 1, 0x23406f)
    let old = 0; for (let x = 0; x < 58; x++) { const n = x + Math.floor(t * 5), v = Math.round(186 - x * 0.12 + Math.sin(n * 0.21) * 7 + Math.sin(n * 0.57) * 3); if (x) out.line(238 + x, Math.min(old, v), 238 + x, Math.max(old, v), 0x7fdc74); old = v } out.rect(294, old - 1, 3, 3, 0xffffff)
    out.rect(304, 174, 40, 30, 0x2a1f48); for (let i = 0; i < 7; i++) { const h = 6 + Math.round((0.5 + 0.5 * Math.sin(t * 0.7 + i * 1.3)) * 18); out.rect(306 + i * 5, 202 - h, 4, h, [0xf2ab27, 0xe2683c, 0x8c5bb5][i % 3]) }
    if (e.lit) { out.halo(267, 186, 48, 0x5fa8e8, 0.22); out.halo(352, 190, 46, LAMP, 0.75) }
    smoke(out, 218, 200, t * 0.8, 0xffffff, 0.05, 4)
    // the cat of the office, sleeping
    const br = Math.sin(t * 1.5) > 0 ? 1 : 0, fur = (x: number, y: number) => c((x + Math.floor(y / 3)) % 7 < 2 ? '#c06a2c' : y < 262 - br ? '#f0a050' : '#dc8438')
    out.oval(292, 276, 34, 6, c('#7a2f48')); out.oval(292, 274, 32, 5, c('#b8506a')); out.oval(294, 268 - br * 0.5, 20, 8 + br, fur); out.oval(275, 268, 8, 6.5, fur)
    out.poly([[268, 264], [269, 257], [274, 262]], c('#dc8438')); out.poly([[276, 262], [281, 257], [282, 265]], c('#dc8438')); out.rect(270, 268, 3, 1, c('#5b2c2c')); out.rect(276, 268, 3, 1, c('#5b2c2c')); out.set(274, 270, c('#e0607a'))
    for (let k = 0; k < 22; k++) out.rect(311 - k * 1.1, 273 + Math.sin(k * 0.17 + Math.max(0, Math.sin(t * 0.7)) * 0.4) * 3, 3, 3, c(k % 6 < 2 ? '#c06a2c' : '#f0a050'))
    const z = (t * 0.4) % 1; if (t % 6 < 4) { const zx = Math.round(268 - z * 10), zy = Math.round(250 - z * 18); out.rect(zx, zy, 4, 1, 0xffffff); out.set(zx + 2, zy + 1, 0xffffff); out.set(zx + 1, zy + 2, 0xffffff); out.rect(zx, zy + 3, 4, 1, 0xffffff) }
  }
}

function warehouse(e: Env): Frame {
  const inside = env(e.hour, e.hour === 3 ? [0.62, 0.6, 0.78] : e.hour === 2 ? [0.92, 0.74, 0.74] : [0.96, 0.95, 0.96]), c = inside.c
  const DL = 196, DR = 300, DT = 112, floor = 226, air = above(e, 200, 150, [250, e.hour === 2 ? 178 : 140]), yard = hills(e, 206, 30, 3, '#4f8272', 0.3), room = new Buf(), parked = truck(e)
  yard.rect(0, 206, W, 30, (x, y) => e.c(dark('#8f8a96', dots(x, y) * 0.1)))
  room.rect(0, 0, W, floor, (x, y) => c(dark('#6f86a0', 0.2 + (x % 8 === 0 ? 0.14 : x % 8 === 1 ? -0.06 : 0) + (y < 60 ? 0.18 : 0))))
  // roof: beams and lamps
  room.rect(0, 0, W, 34, c('#2f3654')); for (let x = -20; x < W; x += 40) { room.line(x, 34, x + 20, 20, c('#8fa0c0'), 2); room.line(x + 20, 20, x + 40, 34, c('#5f6f92'), 2) } room.rect(0, 18, W, 3, c('#8fa0c0')); room.rect(0, 34, W, 5, (_, y) => c(y === 34 ? '#b4c4dc' : '#5f6f92'))
  // high windows
  for (let x = 14; x < W; x += 58) { room.rect(x, 46, 44, 18, c('#c4d0e0')); room.rect(x + 2, 48, 40, 14, -1); room.rect(x + 21, 48, 2, 14, c('#8fa0c0')) }
  room.rect(DL - 6, DT - 8, DR - DL + 12, floor - DT + 8, (x, y) => c(y < DT ? (Math.floor((x + y) / 7) % 2 ? '#f2ab27' : '#2a2745') : '#c4c8dc')); room.rect(DL, DT, DR - DL, floor - DT, -1)
  for (let k = 0; k < 4; k++) room.rect(DL, DT + k * 4, DR - DL, 4, (_, y) => c(y === DT + k * 4 ? '#e4e8f0' : '#a4b0c8'))
  // racks full of boxes
  const cartons = ['#c08a54', '#b07844', '#d0a070', '#a86c40']
  for (const [x0, x1] of [[4, 184], [312, 476]]) {
    for (let k = 0; k < 4; k++) {
      const base = floor - 2 - k * 37
      for (let x = x0 + 5, i = 0; x < x1 - 14; i++) {
        const n = x0 + k * 41 + i * 7, w = 12 + Math.floor(rnd(n) * 14), h = 13 + Math.floor(rnd(n + 1) * 15)
        if (x + w > x1 - 4) break
        const kind = rnd(n + 2)
        if (kind < 0.68) {
          const color = pick(cartons, n)
          room.rect(x, base - h, w, h, (i, y) => c(y === base - h ? pale(color, 0.35) : i >= x + w - 2 ? dark(color, 0.35) : Math.abs(i - x - w / 2) < 1.5 ? '#ead8b0' : y > base - 3 ? dark(color, 0.2) : color)); room.rect(x + 2, base - 7, 4, 4, c('#fbf4e4')); room.set(x + 3, base - 6, c('#23233c'))
        } else if (kind < 0.85) box(room, inside, x, base - h, w, h, pick(PAINTS, n))
        else { const color = pick(['#2f7fc0', '#c8433c', '#3f9a5a'], n); room.rect(x, base - 20, 12, 20, (i, y) => c((y - base + 20) % 7 === 0 ? dark(color, 0.35) : i < x + 3 ? pale(color, 0.3) : i > x + 8 ? dark(color, 0.3) : color)) }
        x += w + 2 + Math.floor(rnd(n + 5) * 5)
      }
      room.rect(x0, base, x1 - x0, 5, (x, y) => c(y === base ? '#ffb070' : y === base + 4 ? '#8c3c24' : x % 12 === 0 ? '#a84c2c' : '#e2683c'))
    }
    for (const x of [x0, (x0 + x1) / 2 - 2, x1 - 4]) room.rect(x, 84, 5, floor - 84, (i, y) => c(i === Math.round(x) ? '#7fb0e8' : y % 6 === 0 ? '#1f3c6c' : '#2f5fa4'))
  }
  room.rect(0, floor, W, H - floor, (x, y) => c(dark('#8f98a8', 0.06 + (y - floor) * 0.004 + dots(x, y) * 0.05 + ((x + (y - floor) * (x < W / 2 ? 0.9 : -0.9)) % 90 < 1 ? 0.12 : 0))))
  room.poly([[190, floor], [196, floor], [150, H], [138, H]], c('#f2ab27')); room.poly([[300, floor], [306, floor], [358, H], [346, H]], c('#f2ab27'))
  const fork = new Buf(66, 48)
  fork.rect(6, 22, 34, 18, (x, y) => c(y < 24 ? '#ffe08a' : x < 12 ? '#3a3f60' : y > 35 ? '#a86a18' : '#f2ab27')); fork.rect(10, 1, 28, 2, c('#3a3f60')); fork.rect(10, 1, 2, 22, c('#3a3f60')); fork.line(37, 2, 41, 24, c('#3a3f60'), 2)
  fork.rect(18, 14, 9, 11, c('#2f7f6a')); fork.rect(19, 6, 7, 8, c('#c98557')); fork.rect(18, 4, 9, 3, c('#e2683c')); fork.rect(26, 16, 7, 2, c('#c98557')); fork.rect(33, 13, 2, 10, c('#23233c'))
  fork.rect(44, 0, 3, 42, c('#6a7090')); fork.rect(47, 40, 18, 2, c('#a4a8c4')); for (const x of [13, 36]) { fork.oval(x, 41, 6, 6, c('#1d1a30')); fork.oval(x, 41, 2.5, 2.5, c('#e8c078')) }
  const flip = (b: Buf) => { const o = new Buf(b.w, b.h); b.px.forEach((p, i) => (o.px[Math.floor(i / b.w) * b.w + b.w - 1 - (i % b.w)] = p)); return o }
  const left = flip(fork)
  return (out, t) => {
    air(out, t); out.blit(yard, 0, 0)
    const come = (t % 26) / 26, away = come < 0.15 ? 1 - come / 0.15 : come > 0.85 ? (come - 0.85) / 0.15 : 0
    out.blit(parked, 180 + away * 130, 182)
    out.blit(room, 0, 0)
    // rays of light
    if (e.hour !== 3) for (let x0 = 14; x0 < W; x0 += 58) for (let y = 64; y < 250; y += 1) { const s = x0 - (y - 64) * 0.42, f = 0.17 * (1 - (y - 64) / 186); for (let x = Math.max(0, Math.round(s)); x < s + 42; x++) if (dots(x, y) < 0.55 && x < W) out.px[y * W + x] = mix(out.px[y * W + x], hex(e.day.sun), f) }
    for (let x = 72; x < W; x += 112) { out.rect(x, 38, 1, 12, c('#23233c')); out.poly([[x - 9, 56], [x - 4, 49], [x + 5, 49], [x + 10, 56]], c('#2f7f6a')); out.rect(x - 7, 56, 15, 2, e.lit ? 0xfff6d0 : c('#f4ecd0')); if (e.lit) { out.halo(x, 60, 58, LAMP, 0.42); for (let y = 58; y < floor; y += 1) for (let i = -(9 + (y - 58) * 0.22); i < 9 + (y - 58) * 0.22; i++) if (dots(Math.round(x + i), y) < 0.3) { const p = Math.round(x + i), o = out.get(p, y); if (o >= 0) out.set(p, y, mix(o, LAMP, 0.16)) } } }
    const go = (t * 24) % 800, right = go < 400, x = Math.round(right ? 50 + go * 0.85 : 390 - (go - 400) * 0.85), up = Math.round(6 + 6 * Math.sin(t * 0.6))
    out.rect(x + 4, 279, 58, 3, c('#4f5468')); out.blit(right ? fork : left, x, 234)
    if (right) out.rect(x + 48, 252 - up, 17, 20, (i, y) => c(y === 252 - up ? '#ecc894' : i > x + 62 ? '#8a5a34' : i === x + 56 ? '#ead8b0' : '#c08a54'))
    if (Math.floor(t * 3) % 2) { out.rect(x + (right ? 22 : 42), 232, 3, 2, 0xffb040); out.halo(x + (right ? 23 : 43), 233, 13, 0xff9a30, 0.6) }
    for (let i = 0; i < 26; i++) { const px = Math.floor((rnd(i) * W + t * 3 + Math.sin(t * 0.5 + i) * 6) % W), py = Math.floor(70 + ((rnd(i + 50) * 150 + t * (2 + rnd(i) * 3)) % 150)); out.set(px, py, mix(Math.max(0, out.get(px, py)), 0xfff3cc, 0.55)) }
  }
}

export const PLACES = { sea, airport, city, port, office, highway, warehouse }
const ORDER = Object.keys(PLACES) as (keyof typeof PLACES)[]
export const WEEKS = 4

/** 7 places and 4 hours: 28 different views before one comes back. */
export const view = (week: number) => { const n = Math.floor(week / WEEKS); return { place: ORDER[n % ORDER.length], hour: n % HOURS.length } }

export function scene(place: keyof typeof PLACES, hour: number) {
  const frame = PLACES[place](env(hour)), out = new Buf(), bytes = new Uint8ClampedArray(W * H * 4), all = new Uint32Array(bytes.buffer)
  return (t: number) => {
    frame(out, t)
    for (let i = 0; i < all.length; i++) { const c = out.px[i]; all[i] = 0xff000000 | ((c & 255) << 16) | (c & 0xff00) | ((c >> 16) & 255) }
    return bytes
  }
}
