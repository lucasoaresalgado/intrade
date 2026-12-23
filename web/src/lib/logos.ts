// The logos of the companies, drawn by code at 32x32 like everything else: the shape and colors of the badge, and what goes on it.
// The key is the name of the company in the game. test_game.py checks that none is missing.
import { hex, mix } from './people'
import { Buf } from './scenes'

export const LOGO = 32
type Shape = 'circle' | 'square' | 'shield' | 'hexagon' | 'diamond' | 'arch' | 'wide'
interface Pen {
  /** Rectangle: x, y, width, height. */
  r(c: string, x: number, y: number, w: number, h: number): void
  /** Oval: center and radius. */
  o(c: string, x: number, y: number, rx: number, ry?: number): void
  /** Polygon: x and y of each corner. */
  p(c: string, ...at: number[]): void
  /** Line through the points, with its thickness. */
  l(c: string, thick: number, ...at: number[]): void
}
type Logo = [Shape, back: string, ring: string, (d: Pen) => void]

const K = '#141830', W = '#fff8e8', Y = '#ffc93c', R = '#d8343c', G = '#3fa650', B = '#2f7fd8', O = '#f0782c', N = '#8a5430', S = '#a9b0c6'
const turn = (n: number, r: number, from = -Math.PI / 2) => Array.from({ length: n }, (_, i) => [16 + Math.cos(from + (i * 2 * Math.PI) / n) * r, 16 + Math.sin(from + (i * 2 * Math.PI) / n) * r] as const)
const star = (d: Pen, c: string, x: number, y: number, r: number) => d.p(c, ...Array.from({ length: 10 }, (_, i) => { const a = -Math.PI / 2 + (i * Math.PI) / 5, k = i % 2 ? r * 0.45 : r; return [x + Math.cos(a) * k, y + Math.sin(a) * k] }).flat())
const wheat = (d: Pen, c: string, x: number, y: number, h: number) => { d.r(c, x, y, 1, h); for (let i = 0; i < 4; i++) { d.o(c, x - 2, y + 1 + i * 3, 1.5, 2); d.o(c, x + 3, y + 1 + i * 3, 1.5, 2) } d.o(c, x + 0.5, y - 2, 1.4, 2.4) }
const bolt = (d: Pen, c: string, x = 16, y = 16, k = 1) => d.p(c, x + 3 * k, y - 10 * k, x - 6 * k, y + 2 * k, x, y + 2 * k, x - 3 * k, y + 10 * k, x + 6 * k, y - 2 * k, x, y - 2 * k)
const waves = (d: Pen, c: string, y: number, many = 1, x0 = 5, x1 = 27) => { for (let k = 0; k < many; k++) for (let x = x0; x < x1; x++) d.r(c, x, y + k * 4 + Math.round(Math.sin(x * 0.9) * 1.2), 1, 2) }
const cross = (d: Pen, c: string, x: number, y: number, r: number, w: number) => { d.r(c, x - w / 2, y - r, w, r * 2); d.r(c, x - r, y - w / 2, r * 2, w) }
const pine = (d: Pen, c: string, x: number, y: number, k = 1) => { d.r(N, x - 1, y, 2, 4 * k); for (let i = 0; i < 3; i++) d.p(c, x, y - (12 - i * 3) * k, x - (3 + i * 1.3) * k, y - (6 - i * 3) * k, x + (3 + i * 1.3) * k, y - (6 - i * 3) * k) }
const moon = (d: Pen, c: string, back: string, x: number, y: number, r: number) => { d.o(c, x, y, r); d.o(back, x + r * 0.45, y - r * 0.2, r * 0.82) }
const sun = (d: Pen, c: string, x: number, y: number, r: number) => { for (let i = 0; i < 8; i++) { const a = (i * Math.PI) / 4; d.l(c, 2, x + Math.cos(a) * (r + 2), y + Math.sin(a) * (r + 2), x + Math.cos(a) * (r + 4), y + Math.sin(a) * (r + 4)) } d.o(c, x, y, r) }

export const LOGOS: Record<string, Logo> = {
  // ---- suppliers: United States
  'Redmesa Wholesale': ['circle', '#ffcf7a', '#a8341c', (d) => { d.o(W, 21, 10, 4); d.p('#c8482c', 6, 24, 9, 13, 20, 13, 23, 24); d.p('#8c2c20', 16, 13, 20, 13, 23, 24, 18, 24); d.r('#e8703c', 9, 13, 11, 2); d.r('#8a4a28', 3, 24, 26, 5) }],
  'Ohmbrook Surplus': ['square', '#2c4a3a', Y, (d) => { d.l(Y, 3, 8, 24, 12, 24, 12, 21, 8, 16, 9, 10, 14, 7, 18, 7, 22, 10, 23, 16, 19, 21, 19, 24, 23, 24) }],
  'Candlewick Biosupply': ['circle', '#1f5a5c', '#8ad8c8', (d) => { d.r(W, 12, 15, 8, 11); d.r('#c8dcd8', 17, 15, 3, 11); d.r(K, 16, 12, 1, 3); d.o(O, 16.5, 9, 3, 4.4); d.o(Y, 16.5, 10, 1.6, 2.6); cross(d, '#1f8a7c', 16, 21, 3, 2) }],
  'Dusty Route Distribution': ['shield', '#e8c890', '#6a4028', (d) => { d.p('#4a4458', 13, 9, 19, 9, 26, 27, 6, 27); for (const [y, h] of [[10, 2], [14, 3], [20, 4]]) d.r(Y, 15, y, 2, h); d.r(O, 5, 7, 22, 2); d.o('#c89860', 7, 22, 3, 2); d.o('#c89860', 25, 20, 2, 2) }],
  // China
  'Lanqiao Star Export': ['circle', '#1c4a9c', W, (d) => { star(d, Y, 16, 10, 5); d.r(W, 4, 19, 24, 2); for (const x of [8, 16, 24]) { d.r(W, x - 4, 20, 8, 6); d.o('#1c4a9c', x, 26, 3, 4) } waves(d, '#7ab8f0', 26, 1, 7, 25) }],
  'Ten Rivers Factory Group': ['square', '#c8302c', '#ffd88a', (d) => { d.r(W, 14.5, 5, 3, 22); d.r(W, 6, 9, 20, 3); waves(d, '#ffd88a', 17, 3) }],
  'Voltpanda Devices': ['circle', '#28d0c0', K, (d) => { d.o(K, 8, 9, 4); d.o(K, 24, 9, 4); d.o(W, 16, 17, 10, 9); d.o(K, 11.5, 16, 3, 3.6); d.o(K, 20.5, 16, 3, 3.6); d.o(W, 12, 16, 1); d.o(W, 20, 16, 1); d.p(Y, 18, 5, 13, 11, 16, 11, 14, 15, 20, 9, 17, 9); d.o(K, 16, 21, 1.8, 1.2) }],
  'Jade Kettle Foods': ['circle', '#f4ecd0', '#2f8a5c', (d) => { d.l('#1f6a48', 2, 9, 13, 11, 7, 21, 7, 23, 13); d.o('#3fae78', 16, 18, 8, 7); d.p('#3fae78', 22, 17, 28, 11, 27, 15, 23, 21); d.o('#8ae0b0', 13, 15, 2.4, 1.8); d.r('#1f6a48', 12, 11, 8, 2); d.o('#1f6a48', 16, 10, 1.6); d.r('#1f6a48', 11, 24, 10, 2) }],
  'Mingyao Health Export': ['circle', '#f8f0e0', R, (d) => { d.o(R, 12, 13, 5.5); moon(d, B, '#f8f0e0', 20, 14, 6); d.l(G, 2, 16, 27, 16, 20); d.o(G, 12, 23, 4, 2); d.o(G, 20, 23, 4, 2) }],
  'Brightox Quality Works': ['shield', '#f2b42c', '#7a3a14', (d) => { d.l(W, 3, 6, 8, 6, 12, 10, 14); d.l(W, 3, 25, 8, 25, 12, 21, 14); d.p('#7a3a14', 10, 11, 22, 11, 21, 21, 19, 26, 13, 26, 11, 21); d.o('#e0a878', 16, 23, 4, 3); d.r(W, 12, 16, 2, 2); d.r(W, 18, 16, 2, 2); d.r(K, 14, 23, 1, 1); d.r(K, 17, 23, 1, 1) }],
  'Neon Orchid Trading': ['circle', '#1c1238', '#ff4fb8', (d) => { for (const [x, y] of turn(5, 7)) d.o('#ff4fb8', x, y, 4.4); for (const [x, y] of turn(5, 6)) d.o('#ffa0e0', x, y, 2); d.o('#5cf0ff', 16, 17, 3, 4); d.o(Y, 16, 16, 1.4) }],
  'Rust Dragon Salvage': ['hexagon', '#3a2a2c', '#c8582c', (d) => { d.p('#d8642c', 8, 9, 15, 11, 23, 13, 27, 18, 24, 21, 17, 21, 20, 25, 10, 26, 7, 18); d.p('#f0a050', 10, 5, 15, 11, 9, 13); d.p('#f0a050', 16, 6, 19, 12, 14, 12); d.r(Y, 16, 15, 3, 2); d.r(K, 18, 15, 1, 2); d.p(W, 20, 21, 22, 21, 21, 24); d.p(W, 23, 21, 25, 21, 24, 23); d.r(K, 25, 17, 1, 1) }],
  // Germany
  'Falkenrath Technik': ['shield', '#26364c', '#c8d0dc', (d) => { d.p(W, 7, 9, 14, 12, 19, 8, 24, 10, 26, 14, 22, 14, 21, 19, 16, 25, 13, 21, 8, 17); d.p(S, 7, 9, 14, 12, 16, 20, 12, 19); d.p(Y, 23, 11, 27, 14, 23, 14); d.r(K, 21, 11, 2, 1) }],
  'Oberlind Getränke': ['circle', '#2c6a3a', Y, (d) => { d.r(Y, 9, 12, 12, 14); d.r('#e09a1c', 17, 12, 4, 14); d.l(W, 2, 21, 15, 25, 15, 25, 22, 21, 22); for (const [x, y, r] of [[10, 11, 3], [15, 9, 4], [20, 11, 3]]) d.o(W, x, y, r); d.r('#ffe8a0', 11, 15, 2, 8) }],
  'Zahnwerk Nordtal': ['square', '#e8ecf0', '#3a4658', (d) => { for (const [x, y] of turn(8, 9.5)) d.l('#3a4658', 4, 15, 15, x - 1.5, y - 1.5); d.o('#3a4658', 15.5, 15.5, 7.6); d.o(R, 15.5, 15.5, 4); d.o('#e8ecf0', 15.5, 15.5, 1.6) }],
  // Dubai
  'Qamar Souk Trading': ['arch', '#1c2a5c', Y, (d) => { moon(d, Y, '#1c2a5c', 15, 13, 7); star(d, W, 21, 11, 3); d.r('#e8a050', 7, 22, 18, 5); for (const x of [10, 16, 22]) d.o('#1c2a5c', x, 27, 2, 3) }],
  'Golden Dhow General Trading': ['circle', '#1f7a94', '#ffdc7a', (d) => { d.p('#ffdc7a', 17, 4, 25, 20, 9, 20); d.p('#f0a830', 17, 4, 25, 20, 18, 20); d.p(N, 5, 21, 27, 21, 23, 26, 10, 26); d.r(N, 16, 4, 1, 18); waves(d, W, 26, 1, 7, 25) }],
  // France
  'Laboratoires Valmédis': ['square', '#f4f8fc', '#2c6ac8', (d) => { d.p('#8ac0f0', 4, 25, 11, 14, 16, 22, 21, 11, 28, 25); d.p('#2c6ac8', 4, 27, 13, 20, 20, 25, 28, 19, 28, 27); cross(d, '#1fa070', 12, 9, 4, 3) }],
  'Soindoux Génériques': ['circle', '#dcecff', '#e8708c', (d) => { d.o('#e8708c', 12, 13, 5); d.o('#e8708c', 20, 13, 5); d.p('#e8708c', 7.5, 15, 24.5, 15, 16, 26); d.o(W, 16, 16, 6, 2.6); d.o('#5a9ce0', 19, 16, 3, 2.6); d.r('#5a9ce0', 16, 14, 2, 5) }],
  'Maison Belorme': ['circle', '#f6e8d8', '#8c2c4c', (d) => { d.r(N, 15, 18, 3, 9); d.o('#a83c5c', 16, 12, 8, 7); d.o('#d8748c', 13, 10, 3.5, 3); d.o('#8c2c4c', 20, 15, 3); d.r('#8c2c4c', 9, 26, 14, 1) }],
  'Caves du Coteau Vert': ['arch', '#cfe8f0', '#3a6a2c', (d) => { d.o('#5a9a3c', 11, 27, 12, 11); d.o('#3a7a30', 23, 29, 10, 10); for (let i = 0; i < 4; i++) d.l('#b8d86a', 1, 4 + i * 4, 27, 8 + i * 2.5, 17); d.o('#7a2c5c', 21, 10, 2); d.o('#7a2c5c', 24, 10, 2); d.o('#7a2c5c', 22.5, 13, 2) }],
  'Rivesaline Parfums': ['circle', '#ffe0ea', '#c8487c', (d) => { d.p('#f08ab0', 16, 5, 22, 15, 22, 19, 19, 22, 13, 22, 10, 19, 10, 15); d.p('#ffc8dc', 15, 9, 12, 16, 12, 18, 14, 17); waves(d, '#3f8ac0', 23, 1, 6, 26); waves(d, '#8ac8e8', 26, 1, 9, 23) }],
  // Canada
  'Maplegrain Co-op': ['circle', '#fff4e0', R, (d) => { d.p(R, 16, 5, 18, 10, 21, 8, 21, 13, 26, 12, 24, 17, 26, 18, 20, 22, 17, 21, 17, 27, 15, 27, 15, 21, 12, 22, 6, 18, 8, 17, 6, 12, 11, 13, 11, 8, 14, 10); for (const [x, y] of [[16, 11], [13, 15], [19, 15], [16, 17]]) d.o(Y, x, y, 1.3, 1.8) }],
  'Northfork Pulses': ['shield', '#2c5a3c', '#f0c85a', (d) => { d.r('#f0c85a', 15, 14, 3, 13); for (const x of [9, 15, 21]) d.r('#f0c85a', x, 6, 3, 9); d.r('#f0c85a', 9, 13, 15, 3); d.o('#a8d860', 9, 22, 2.4, 1.8); d.o('#a8d860', 23, 22, 2.4, 1.8) }],
  'Tundra Parts Depot': ['circle', '#3a78a8', W, (d) => { d.o(W, 9, 10, 3); d.o(W, 23, 10, 3); d.o(W, 16, 16, 9, 8); d.o('#c8dcec', 16, 20, 5, 4); d.o(K, 12, 14, 1.2); d.o(K, 20, 14, 1.2); d.o(K, 16, 18, 2, 1.4); d.r(K, 16, 19, 1, 3) }],
  'Gravel Pine Trading': ['square', '#d8dcc8', '#4a4a50', (d) => { pine(d, '#2c6a48', 11, 20, 1); pine(d, '#1f5038', 21, 20, 1.2); for (const [x, y, c] of [[6, 26, S], [11, 25, '#787c88'], [16, 27, S], [21, 26, '#787c88'], [26, 26, S]] as const) d.o(c, x, y, 3, 2) }],
  // Mexico
  'Destiladora Agave Real del Sur': ['circle', '#f8d88a', '#1f7a6c', (d) => { for (const [x, y] of [[5, 14], [9, 9], [16, 11], [23, 9], [27, 14]]) d.p('#2f9a80', 13, 25, 19, 25, x, y); for (const [x, y] of [[7, 18], [12, 11], [20, 11], [25, 18]]) d.p('#1f7a6c', 14, 26, 18, 26, x, y); d.p(R, 11, 9, 11, 4, 14, 6, 16, 3, 18, 6, 21, 4, 21, 9) }],
  'Tres Comales Export': ['square', '#2f9a8c', '#ffe0a0', (d) => { for (const [x, y, c] of [[16, 11, O], [10, 20, R], [22, 20, '#c8408c']] as const) { d.o(K, x, y, 6); d.o(c, x, y, 5); d.o('#ffe0a0', x, y, 2.6) } }],
  'Sierranova Manufactura': ['hexagon', '#f0884c', '#5a2050', (d) => { star(d, W, 16, 9, 4); d.p('#8c3468', 4, 25, 12, 13, 20, 25); d.p('#5a2050', 11, 25, 21, 12, 28, 25); d.p(W, 21, 12, 18.5, 16, 21, 15, 23.5, 16) }],
  // Argentina
  'Pampa Clara Alimentos': ['circle', '#a8d8f0', '#3a6ab0', (d) => { sun(d, Y, 16, 13, 4); d.r('#a8c850', 2, 20, 28, 10); d.p(W, 8, 18, 20, 18, 22, 16, 25, 17, 24, 20, 20, 21, 20, 25, 18, 25, 18, 22, 11, 22, 11, 25, 9, 25); d.o(K, 13, 19, 2.4, 1.6) }],
  'Bodega Viña Lejana': ['arch', '#f4e8d0', '#6a2c6c', (d) => { d.r(N, 15, 6, 2, 5); d.p(G, 17, 9, 23, 6, 24, 11, 19, 12); for (const [x, y] of [[11, 14], [16, 13], [21, 14], [13, 18], [18, 18], [16, 22], [11, 18], [20, 18]]) { d.o('#7c3a94', x, y, 2.7); d.r('#c898e0', x - 1, y - 1, 1, 1) } }],
  'Bodegas Cuatro Vientos': ['circle', '#2c4a7c', '#e8d8b0', (d) => { d.p('#e8d8b0', 16, 3, 18, 14, 16, 16, 14, 14); d.p('#e8d8b0', 16, 29, 18, 18, 16, 16, 14, 18); d.p('#c8485c', 3, 16, 14, 14, 16, 16, 14, 18); d.p('#c8485c', 29, 16, 18, 14, 16, 16, 18, 18); for (const [x, y] of turn(4, 8, Math.PI / 4)) d.o('#8ab0e0', x, y, 1.6) }],
  'Autopartes El Rosarino': ['circle', '#f4f4ee', '#2458a8', (d) => { d.o(K, 16, 16, 10); d.o(S, 16, 16, 7); for (const [x, y] of turn(5, 6)) d.l('#5a6078', 2, 16, 16, x, y); d.o(R, 16, 16, 2.5); d.r('#2458a8', 3, 25, 26, 2) }],
  'Distribuidora Farol Gris': ['square', '#4a4e60', '#c0c4d0', (d) => { d.r('#c0c4d0', 15, 17, 2, 10); d.r('#c0c4d0', 12, 26, 8, 2); d.p('#c0c4d0', 10, 7, 22, 7, 20, 17, 12, 17); d.p('#ffe89a', 12, 9, 20, 9, 18.5, 16, 13.5, 16); d.r('#c0c4d0', 13, 4, 6, 3) }],
  // Japan
  'Hoshikawa Seimitsu': ['circle', '#141c40', '#f0f4ff', (d) => { star(d, W, 11, 11, 6); d.l('#5a9cf0', 3, 27, 9, 20, 14, 21, 19, 13, 23, 12, 28); d.l('#a8d0ff', 1, 28, 9, 21, 14, 22, 19, 14, 23) }],
  'Aozora Medical Supply': ['square', '#4aa8ec', W, (d) => { for (const [x, y, r] of [[10, 18, 5], [16, 14, 6], [22, 18, 5]]) d.o(W, x, y, r); d.r(W, 10, 18, 12, 6); cross(d, R, 16, 17, 4, 3) }],

  // ---- the ones that take the place of a closed supplier
  'Coppergate Traders': ['square', '#f4e4cc', '#a8542c', (d) => { d.r('#a8542c', 6, 9, 4, 18); d.r('#a8542c', 22, 9, 4, 18); d.r('#d8844c', 5, 6, 22, 4); for (const x of [12, 16, 20]) d.r('#7a3a20', x - 1, 11, 2, 16); d.r('#7a3a20', 10, 17, 12, 2) }],
  'Wrenfield Supply': ['circle', '#f0d890', '#5a6a2c', (d) => { d.o(N, 15, 16, 7, 6); d.p(N, 8, 14, 4, 6, 12, 11); d.o(N, 21, 12, 4); d.p(O, 24, 11, 28, 13, 24, 14); d.o('#d8a868', 17, 19, 4, 3); d.r(K, 22, 11, 1, 1); d.l(K, 1, 14, 22, 13, 26); d.l(K, 1, 17, 22, 18, 26) }],
  'Bluehollow Goods': ['circle', '#d8ecf4', '#2c5a94', (d) => { d.o('#2c5a94', 16, 17, 10, 10); d.o('#4a8ac8', 16, 19, 7, 8); d.o('#141c40', 16, 21, 4, 6); d.p(G, 5, 11, 16, 4, 27, 11) }],
  'Nine Lanterns Export': ['square', '#2a1030', '#f0b84a', (d) => { for (let i = 0; i < 9; i++) { const x = 8 + (i % 3) * 8, y = 8 + Math.floor(i / 3) * 8; d.o('#e83c34', x, y, 2.8, 2.6); d.r('#ffd06a', x - 1, y - 3, 2, 1); d.r('#ffd06a', x, y - 1, 1, 2) } }],
  'Qingshan Harbor Trading': ['circle', '#e8f0e0', '#2a6a78', (d) => { d.p('#5aa884', 4, 19, 12, 6, 18, 14, 21, 10, 28, 19); d.r('#2a6a78', 3, 19, 26, 9); d.l(W, 2, 16, 14, 16, 26); d.l(W, 2, 10, 21, 13, 25, 19, 25, 22, 21); d.r(W, 12, 17, 9, 2); d.o(W, 16.5, 13, 2) }],
  'Paper Crane Industries': ['diamond', '#e84c4c', W, (d) => { d.p(W, 16, 18, 5, 14, 13, 13); d.p('#ffd0c8', 14, 17, 12, 6, 20, 15); d.p(W, 14, 17, 20, 14, 21, 22, 15, 22); d.p('#ffd0c8', 20, 15, 24, 9, 28, 12, 25, 12, 21, 20) }],
  'Red Carp Works': ['circle', '#c8ecec', '#c8302c', (d) => { d.p('#e8482c', 7, 15, 13, 10, 21, 12, 24, 16, 21, 20, 13, 21); d.p('#e8482c', 22, 16, 28, 10, 27, 16, 28, 22); d.o(W, 11, 14, 1.6); d.r(K, 11, 14, 1, 1); d.o('#ffb08a', 16, 15, 1.6); d.o('#ffb08a', 19, 17, 1.6); waves(d, '#4aa8b8', 24, 1, 8, 24) }],
  'Grauwald Handel': ['shield', '#b8bcc4', '#3a3e48', (d) => { pine(d, '#6a707c', 9, 20, 0.9); pine(d, '#6a707c', 23, 20, 0.9); pine(d, '#3a3e48', 16, 22, 1.2) }],
  'Lindenbrück Export': ['circle', '#f0f0d0', '#4a8a2c', (d) => { d.o('#6ab040', 12, 10, 5, 4.4); d.o('#6ab040', 20, 10, 5, 4.4); d.p('#6ab040', 8, 12, 24, 12, 16, 19); d.r('#7a5a3c', 4, 20, 24, 3); d.o('#7a5a3c', 16, 25, 9, 5); d.o('#8ac8e8', 16, 27, 6, 5) }],
  'Steinkamp & Vogt': ['square', '#34343c', '#d8c89a', (d) => { d.l('#d8c89a', 2, 14, 8, 8, 8, 6, 11, 8, 14, 12, 16, 14, 19, 12, 23, 6, 23); d.l('#d8c89a', 3, 17, 8, 21, 23, 25, 8) }],
  'Saffron Gate Trading': ['arch', '#f0a020', '#7a2c14', (d) => { d.p('#7a2c14', 16, 5, 23, 13, 23, 27, 9, 27, 9, 13); d.p('#ffd878', 16, 10, 20, 15, 20, 27, 12, 27, 12, 15); d.r('#7a2c14', 15, 19, 2, 8) }],
  'Al Noor Dunes Export': ['circle', '#5a2c5c', '#ffc870', (d) => { sun(d, '#ffe8a0', 16, 11, 4); d.p('#f0a850', 2, 24, 11, 17, 20, 23, 30, 19, 30, 30, 2, 30); d.p('#c87838', 11, 17, 20, 23, 14, 30, 8, 30) }],
  'Comptoir Hauterive': ['square', '#e8e0f0', '#4a3a7c', (d) => { d.r('#4a3a7c', 12, 7, 8, 14); d.p('#4a3a7c', 10, 8, 16, 3, 22, 8); d.r(Y, 14, 11, 4, 4); d.r('#7a6ab0', 5, 19, 22, 3); waves(d, '#5a9ad0', 24, 1) }],
  'Maison Clairvaux-Petit': ['diamond', '#f8f4ec', '#b08a3c', (d) => { d.o('#b08a3c', 16, 11, 2.6, 5); d.o('#b08a3c', 11, 14, 3, 2.4); d.o('#b08a3c', 21, 14, 3, 2.4); d.r('#7a5a20', 11, 17, 10, 2); d.p('#b08a3c', 14, 19, 18, 19, 16, 25) }],
  'Atelier Montbrun': ['circle', '#f0e0c8', '#6a3c20', (d) => { d.p('#8a5430', 4, 24, 14, 8, 24, 24); d.p('#6a3c20', 14, 24, 22, 13, 28, 24); d.p(W, 14, 8, 11, 13, 14, 12, 17, 13); d.l(R, 2, 8, 27, 24, 27) }],
  'Prairie Lantern Goods': ['shield', '#f4d468', '#5a3a1c', (d) => { d.l('#5a3a1c', 1, 11, 11, 13, 6, 19, 6, 21, 11); d.r('#5a3a1c', 11, 10, 10, 2); d.r(W, 12, 12, 8, 9); d.o(O, 16, 17, 2, 3.4); d.r('#5a3a1c', 10, 21, 12, 3); wheat(d, '#a8742c', 6, 14, 10); wheat(d, '#a8742c', 25, 14, 10) }],
  'Silver Birch Export': ['circle', '#5a9a8c', '#eef2f2', (d) => { for (const x of [10, 19]) { d.r('#eef2f2', x, 4, 4, 24); for (const y of [7, 12, 18, 23]) d.r('#3a3e48', x + (y % 2 ? 0 : 2), y, 2, 1) } d.o('#ffe07a', 16, 8, 2.4, 1.8); d.o('#ffe07a', 7, 12, 2.4, 1.8); d.o('#ffe07a', 25, 14, 2.4, 1.8) }],
  'Comercial Luna Alta': ['circle', '#2c1c50', '#e8e0ff', (d) => { moon(d, '#fff0b0', '#2c1c50', 15, 12, 7); d.p('#7a4a8c', 3, 26, 11, 20, 17, 24, 23, 19, 29, 26, 29, 30, 3, 30); d.r(W, 24, 9, 1, 1); d.r(W, 21, 15, 1, 1); d.r(W, 6, 16, 1, 1) }],
  'Exportadora Nopal Azul': ['square', '#ffd8a0', '#1f5a9c', (d) => { d.o('#2f7ac8', 16, 20, 5, 7); d.o('#2f7ac8', 9, 13, 4, 5); d.o('#2f7ac8', 23, 12, 4, 5); d.o('#4a9ae8', 16, 11, 3.4, 4.4); for (const [x, y] of [[9, 8], [23, 7], [16, 6]]) d.o('#e8387c', x, y, 1.8); for (const [x, y] of [[15, 18], [18, 22], [9, 13], [23, 12]]) d.r(W, x, y, 1, 1) }],
  'Casa Tepozán': ['circle', '#8ad0c0', '#a83c28', (d) => { d.p('#a83c28', 5, 15, 16, 6, 27, 15); d.r('#f8e8c8', 8, 15, 16, 11); d.r('#2c6a8c', 14, 18, 4, 8); d.r(Y, 10, 18, 2, 3); d.r(Y, 20, 18, 2, 3) }],
  'Los Teros Export': ['circle', '#c8e0a0', '#3a4a5c', (d) => { d.o(S, 14, 16, 6, 4.4); d.p(K, 6, 14, 12, 13, 9, 19); d.o(K, 20, 11, 3); d.r(W, 18, 14, 3, 5); d.p(R, 23, 10, 27, 11, 23, 12); d.l(K, 1, 18, 9, 14, 6); d.l(R, 1, 13, 20, 13, 27); d.l(R, 1, 17, 20, 17, 27) }],
  'Compañía del Río Manso': ['arch', '#a0c868', '#2c5a8c', (d) => { d.o('#5a8a3c', 8, 13, 5, 4); d.o('#5a8a3c', 24, 13, 5, 4); d.p('#3a8ad0', 14, 11, 18, 11, 14, 16, 22, 21, 24, 28, 8, 28, 12, 21, 11, 16); d.l(W, 1, 15, 14, 14, 17, 18, 21, 17, 26) }],
  'Cerro Bayo Productos': ['square', '#f8ecd8', '#c8782c', (d) => { d.o('#e0a050', 16, 27, 12, 14); d.o('#c8782c', 20, 28, 8, 12); d.r('#f8ecd8', 3, 27, 26, 3); d.o(R, 9, 9, 3); d.l('#8a4a1c', 1, 6, 26, 26, 26) }],
  'Kazehaya Shoji': ['circle', '#f4f8f4', '#1f8a78', (d) => { d.l('#1f8a78', 2, 5, 13, 19, 13, 22, 10, 20, 7, 17, 8); d.l('#4ac0a8', 2, 8, 17, 25, 17, 27, 20, 24, 23, 22, 21); d.l('#1f8a78', 2, 5, 21, 14, 21, 16, 24, 14, 26) }],
  'Minamoto Bay Trading': ['circle', '#ffe0c0', '#c83c2c', (d) => { d.r('#c83c2c', 6, 7, 20, 3); d.r('#c83c2c', 9, 12, 14, 2); d.r('#c83c2c', 10, 9, 2, 14); d.r('#c83c2c', 20, 9, 2, 14); d.r('#2a6a9c', 4, 22, 24, 7); waves(d, '#8ac8e8', 24, 1, 6, 26) }],

  // ---- big customers
  'Trilha Brava Quads': ['shield', '#f0a83c', '#2c3a24', (d) => { d.o(K, 9, 21, 5); d.o(K, 23, 21, 5); d.o(S, 9, 21, 2); d.o(S, 23, 21, 2); d.p(R, 7, 14, 13, 14, 16, 11, 21, 12, 26, 15, 22, 17, 10, 18); d.l(K, 2, 19, 13, 17, 7, 14, 7) }],
  'Jatobá Pneus': ['circle', '#e8f0c8', '#3a5a2c', (d) => { d.o(K, 16, 16, 11); d.o('#e8f0c8', 16, 16, 7); d.r(N, 15, 15, 2, 8); d.o(G, 16, 13, 5, 4); for (const [x, y] of turn(12, 10)) d.r('#5a5e70', x - 1, y - 1, 2, 2) }],
  'Lumiko Eletro': ['square', '#5a2ca0', '#ffe05a', (d) => { d.o('#ffe05a', 16, 13, 7); d.r('#ffe05a', 13, 18, 6, 4); d.r(W, 13, 22, 6, 2); d.r(W, 14, 25, 4, 2); d.l('#5a2ca0', 1, 13, 13, 15, 16, 17, 16, 19, 13) }],
  'Zunido Entregas': ['circle', '#8adcf0', K, (d) => { d.o(W, 12, 9, 4, 5); d.o(W, 19, 8, 4, 5); d.o(Y, 16, 18, 9, 7); for (const x of [12, 17]) d.r(K, x, 12, 3, 12); d.o(K, 24, 17, 3); d.r(W, 24, 16, 1, 1); d.p(K, 7, 16, 3, 18, 7, 20) }],
  'Tabacaria Brasa Velha': ['circle', '#3a2420', '#c89a5a', (d) => { d.p('#8a4a28', 6, 14, 14, 14, 14, 20, 18, 21, 27, 11, 28, 13, 19, 25, 9, 25, 6, 21); d.o('#ff6a2c', 10, 14, 4, 1.8); d.l('#c8c0c0', 1, 10, 11, 12, 8, 9, 6, 11, 3) }],
  'Frigorífico Três Cutelos': ['square', '#f8e8e0', '#a82430', (d) => { for (const [x, y] of [[4, 7], [12, 11], [20, 15]]) { d.r('#8a94a8', x, y, 8, 7); d.r(W, x + 1, y + 1, 6, 1); d.r('#a82430', x + 6, y + 6, 2, 7); d.o('#f8e8e0', x + 1.5, y + 4.5, 0.8) } }],
  'Supermercados Girassol Azul': ['circle', '#fff4cc', '#1f4aa0', (d) => { for (const [x, y] of turn(10, 8.5)) d.o('#2f7ae0', x, y, 3); d.o('#5a3420', 16, 16, 5.6); for (const [x, y] of [[14, 14], [18, 14], [16, 17], [13, 18], [19, 18]]) d.r('#e0a050', x, y, 1, 1) }],
  'Restaurantes Panela Torta': ['circle', '#f0583c', '#ffe8b8', (d) => { d.p('#3a3e50', 6, 14, 22, 9, 25, 18, 21, 23, 13, 25, 9, 22); d.p('#5a6078', 6, 14, 22, 9, 22.5, 11, 6.5, 16); d.l('#3a3e50', 3, 22, 11, 28, 8); for (const x of [10, 15, 19]) d.l(W, 1, x, 9 - (x - 10) / 3, x + 1, 6 - (x - 10) / 3, x, 4) }],
  'Mercados Vila Caiçara': ['arch', '#ffe6a8', '#1f7a8c', (d) => { d.l(N, 2, 13, 23, 14, 16, 17, 10); for (const [x, y] of [[8, 9], [11, 5], [22, 5], [25, 10], [20, 14]]) d.p(G, 16, 9, 18, 11, x, y); d.r('#e8c070', 4, 22, 24, 3); waves(d, '#1f7a8c', 25, 1) }],
  'Hotéis Solar do Araçá': ['shield', '#7a1f3c', '#f0c86a', (d) => { sun(d, '#f0c86a', 16, 9, 3); d.r(W, 9, 15, 14, 11); for (const x of [11, 15, 19]) for (const y of [17, 21]) d.r('#7a1f3c', x, y, 2, 3); d.r('#f0c86a', 8, 14, 16, 2) }],
  'Cosméticos Flor de Nácar': ['circle', '#ffd8e0', '#d8788c', (d) => { d.p('#fff0f0', 16, 26, 5, 15, 8, 9, 13, 7, 16, 6, 19, 7, 24, 9, 27, 15); for (const x of [7, 11.5, 16, 20.5, 25]) d.l('#e89aac', 1, 16, 25, x, 10); d.o('#c8e8f0', 16, 22, 2.6); d.r(W, 15, 21, 1, 1) }],
  'Magazine Pavão Dourado': ['circle', '#0f4a50', '#ffd05a', (d) => { for (const [x, y] of [[6, 14], [9, 9], [16, 6], [23, 9], [26, 14]]) { d.l('#3fb08c', 2, 16, 22, x, y); d.o('#ffd05a', x, y, 3); d.o('#2f5ad8', x, y, 1.5) } d.o('#2f8ae0', 16, 21, 3.4, 6); d.o('#2f8ae0', 16, 14, 2.2); d.p('#ffd05a', 17, 14, 20, 15, 17, 16) }],
  'Energia Vento Norte': ['square', '#c0e4f4', '#2c5a78', (d) => { d.p(W, 15, 14, 17, 14, 18, 28, 14, 28); d.p('#2c5a78', 16, 14, 13, 4, 16, 3); d.p('#2c5a78', 16, 13, 27, 17, 26, 20); d.p('#2c5a78', 16, 14, 7, 21, 5, 18); d.o(O, 16, 13.5, 2) }],
  'Máquinas Ferrabraz': ['hexagon', '#f0c030', K, (d) => { d.p(K, 5, 12, 25, 12, 25, 16, 20, 18, 20, 21, 24, 26, 8, 26, 12, 21, 12, 18, 7, 15); d.r('#5a6078', 11, 12, 13, 1); d.l(R, 2, 14, 9, 21, 4); d.r('#5a6078', 19, 4, 5, 4) }],
  'Oficina Asa Firme': ['circle', '#20386c', '#f0f4fa', (d) => { d.p(W, 4, 12, 27, 8, 26, 12, 22, 14, 21, 17, 17, 18, 15, 21, 10, 21); d.p(S, 8, 16, 21, 14, 21, 17, 17, 18, 15, 21, 10, 21); star(d, R, 21, 22, 4) }],
  'Brinquedos Pião Maluco': ['circle', '#ffe04a', '#e0409c', (d) => { d.r(K, 15, 5, 2, 5); d.p('#e0409c', 7, 11, 25, 9, 24, 15, 17, 26, 8, 16); d.p('#30b8e0', 7, 13, 25, 11, 24.5, 13.5, 8, 16); d.r(K, 16, 24, 1, 4); d.l(K, 1, 5, 20, 7, 23); d.l(K, 1, 26, 18, 25, 22) }],
  'Oficinas Mão na Roda': ['square', '#28a0a8', W, (d) => { d.o(K, 13, 18, 9); d.o(W, 13, 18, 5); d.o('#28a0a8', 13, 18, 2); d.l(Y, 4, 14, 17, 22, 9); d.o(Y, 23, 8, 4.5); d.p('#28a0a8', 23, 8, 28, 2, 29, 7) }],
  'Garagem Relâmpago Rubro': ['shield', '#18181f', R, (d) => { bolt(d, R); d.l(W, 1, 6, 12, 10, 12); d.l(W, 1, 5, 16, 9, 16); d.l(W, 1, 23, 14, 27, 14); d.l(W, 1, 22, 18, 26, 18) }],
  'Bares Coruja Boêmia': ['circle', '#3a1c5c', '#ffb84a', (d) => { d.p('#a8703c', 7, 6, 13, 9, 19, 9, 25, 6, 25, 20, 21, 27, 11, 27, 7, 20); d.o(W, 12, 14, 4); d.o(W, 20, 14, 4); d.o(K, 12.5, 14, 2); d.o(K, 19.5, 14, 2); d.p(O, 14.5, 17, 17.5, 17, 16, 20); for (const [x, y] of [[13, 22], [16, 23], [19, 22], [16, 25]]) d.r('#6a4020', x, y, 2, 1) }],
  'Empório Grão de Ouro': ['arch', '#7a3a24', Y, (d) => { d.p('#e8c890', 11, 12, 21, 12, 25, 18, 24, 27, 8, 27, 7, 18); d.r(N, 11, 11, 10, 2); d.p('#e8c890', 11, 11, 13, 7, 16, 9, 19, 7, 21, 11); d.o('#d8981c', 16, 20, 3, 4.4); d.r('#8a5a14', 16, 17, 1, 7) }],
  'Burgers Topete': ['square', '#38a8dc', '#fff0c0', (d) => { d.p(K, 8, 13, 8, 8, 14, 4, 22, 4, 26, 7, 21, 9, 24, 13); d.p('#e8a048', 6, 17, 8, 12, 24, 12, 26, 17); d.r('#5ac040', 5, 17, 22, 2); d.r('#6a3420', 6, 19, 20, 3); d.r(Y, 8, 19, 6, 1); d.r('#e8a048', 6, 22, 20, 4); d.r(W, 11, 14, 1, 1); d.r(W, 19, 14, 1, 1) }],
  'Farmácias Boa Folha': ['circle', W, '#1f9a5c', (d) => { cross(d, '#1f9a5c', 16, 16, 9, 7); d.p('#c8f0a0', 12, 20, 12, 14, 18, 11, 21, 12, 20, 18, 15, 21); d.l('#1f7a48', 1, 11, 22, 18, 14) }],
  'Empório Raiz Viva': ['circle', '#f0dcb8', '#5a7a2c', (d) => { d.r('#7a4a28', 3, 18, 26, 11); d.p('#7ab83c', 16, 13, 8, 12, 6, 6, 13, 7); d.p('#5a9a2c', 16, 12, 24, 10, 26, 4, 19, 6); d.l('#5a7a2c', 2, 16, 11, 16, 18); for (const at of [[16, 18, 16, 27], [16, 20, 11, 25], [16, 20, 21, 25], [13, 23, 8, 23], [19, 23, 24, 23]]) d.l('#f0dcb8', 1, ...at) }],

  // ---- companies whose shipments you coordinate
  'Hospital Santa Aurora': ['circle', '#ffd8b0', '#d8485c', (d) => { sun(d, O, 16, 20, 6); d.r('#d8485c', 2, 21, 28, 9); cross(d, W, 16, 21, 5, 4) }],
  'Trigal Dourado Seeds': ['shield', '#2f6a3c', '#f0c040', (d) => { d.r('#f0c040', 15, 8, 2, 19); for (let i = 0; i < 4; i++) { d.p('#ffd860', 15, 13 + i * 4, 8, 6 + i * 4, 9, 11 + i * 4, 13, 14 + i * 4); d.p('#d89a28', 17, 13 + i * 4, 24, 6 + i * 4, 23, 11 + i * 4, 19, 14 + i * 4) } d.o('#ffe890', 16, 7, 2, 3) }],
  'Brisamar Telecom': ['circle', '#1c5a9c', '#a8ecf4', (d) => { d.l(W, 2, 11, 23, 16, 10, 21, 23); d.l(W, 1, 13, 18, 19, 18); d.o(Y, 16, 9, 2); for (const r of [5, 8]) for (const side of [0, Math.PI]) for (let a = -0.8; a <= 0.8; a += 0.08) d.r('#a8ecf4', 16 + Math.cos(a + side) * r, 9 + Math.sin(a + side) * r, 1, 1); waves(d, '#5ad0d8', 24, 1, 6, 26) }],
  'Ferrovia Vale Alto': ['square', '#e8dcc0', '#7a2424', (d) => { d.r('#a83030', 7, 13, 13, 8); d.r('#7a2424', 18, 8, 8, 13); d.r('#bfe4f0', 20, 10, 4, 4); d.r(K, 9, 8, 3, 5); d.p('#a83030', 7, 15, 7, 22, 3, 23); d.o(S, 10, 6, 2.4, 1.6); d.o(S, 14, 5, 2); for (const x of [10, 16, 22]) { d.o(K, x, 23, 2.8); d.r(Y, x, 23, 1, 1) } d.r('#5a4a3a', 4, 26, 24, 1) }],
  'Kitanda Eletro': ['hexagon', '#20a878', '#ffe45a', (d) => { d.r(W, 11, 5, 2, 6); d.r(W, 19, 5, 2, 6); d.p('#ffe45a', 8, 11, 24, 11, 24, 16, 20, 21, 12, 21, 8, 16); d.l('#ffe45a', 2, 16, 21, 16, 24, 12, 25, 12, 28); bolt(d, '#20a878', 16, 16, 0.42) }],

  // ---- multinationals that want to buy yours, one for each category
  'Titanwerke Mobility': ['wide', '#10182c', '#d8e0ec', (d) => { d.p('#d8e0ec', 3, 13, 13, 16, 13, 19, 6, 18); d.p('#d8e0ec', 29, 13, 19, 16, 19, 19, 26, 18); d.r('#e83c44', 11, 9, 10, 3); d.r('#e83c44', 14, 9, 4, 15) }],
  'Hexavolt Global': ['hexagon', '#1c1c60', '#50e8ff', (d) => { const at = turn(6, 10).flat(); d.l('#50e8ff', 2, ...at, at[0], at[1]); bolt(d, Y, 16, 16, 0.75) }],
  'Ironmarch Industries': ['square', '#2c2c30', '#ff8a2c', (d) => { d.r('#c8ccd4', 8, 7, 16, 4); d.r('#c8ccd4', 13, 10, 6, 13); d.r('#c8ccd4', 8, 22, 16, 4); d.r('#ff8a2c', 4, 15, 9, 3); d.r('#ff8a2c', 19, 15, 9, 3); d.r('#8a90a0', 17, 11, 2, 11) }],
  'Colossal Harvest Foods': ['circle', '#f4b82c', '#7a3408', (d) => { d.o('#fff0c0', 16, 12, 6); d.p('#3a9a50', 2, 19, 16, 15, 30, 19, 30, 30, 2, 30); for (const x of [6, 11, 20, 25]) d.l('#1f6a38', 2, 16, 16, x, 29); d.r('#7a3408', 15, 6, 2, 20); for (let i = 0; i < 3; i++) { d.o('#7a3408', 12, 9 + i * 4, 2.6, 1.8); d.o('#7a3408', 20, 9 + i * 4, 2.6, 1.8) } }],
  'Grand Meridian Beverages': ['circle', '#b81c2c', '#fff0d8', (d) => { d.p('#fff0d8', 9, 8, 23, 8, 21, 25, 11, 25); d.p('#f0902c', 10, 13, 22, 13, 20.6, 24, 11.4, 24); d.l('#fff0d8', 2, 17, 13, 20, 3, 24, 3); d.o('#ffd05a', 9, 9, 4); d.o('#b81c2c', 9, 9, 1.4); for (const [x, y] of [[14, 20], [17, 17], [18, 21]]) d.r('#ffe0a0', x, y, 2, 2) }],
  'Vitalume Group': ['circle', '#0f7a84', '#b8fff0', (d) => { sun(d, '#5ad8c8', 16, 16, 7); d.o(W, 13, 14, 3.6); d.o(W, 19, 14, 3.6); d.p(W, 9.6, 15.5, 22.4, 15.5, 16, 23); d.l('#0f7a84', 1, 10, 16, 14, 16, 15, 13, 17, 19, 18, 16, 22, 16) }],
  'Merrimount Holdings': ['shield', '#4a1c78', '#ffd05a', (d) => { d.p('#ffd05a', 6, 20, 6, 9, 11, 14, 16, 6, 21, 14, 26, 9, 26, 20); d.r('#e8a030', 7, 21, 18, 3); d.o('#ff5a8c', 16, 17, 2); d.o('#5ad0ff', 10, 18, 1.4); d.o('#5ad0ff', 22, 18, 1.4) }],
}

const inside: Record<Shape, (x: number, y: number) => boolean> = {
  circle: (x, y) => Math.hypot(x, y) <= 15.6,
  square: (x, y) => Math.max(Math.abs(x), Math.abs(y)) <= 15 && Math.abs(x) + Math.abs(y) <= 27,
  shield: (x, y) => Math.abs(x) <= 14.5 && y >= -15 && Math.abs(x) <= (y < 4 ? 14.5 : 14.5 * Math.sqrt(Math.max(0, 1 - ((y - 4) / 12) ** 2))),
  hexagon: (x, y) => Math.abs(x) <= 14 && Math.abs(y) <= 15.8 - Math.abs(x) * 0.52,
  diamond: (x, y) => Math.abs(x) + Math.abs(y) <= 20.5 && Math.max(Math.abs(x), Math.abs(y)) <= 15.6,
  arch: (x, y) => Math.abs(x) <= 14 && y <= 15 && (y > -2 || Math.hypot(x, y + 1) <= 14.4),
  wide: (x, y) => (x / 15.8) ** 4 + (y / 12.5) ** 4 <= 1,
}

const ready = new Map<string, Buf | null>()
/** The drawing, -1 where there is nothing. Null for a company without a logo. */
export function logo(name: string): Buf | null {
  if (ready.has(name)) return ready.get(name)!
  const found = LOGOS[name]
  if (!found) { ready.set(name, null); return null }
  const [shape, back, ring, paint] = found, art = new Buf(LOGO, LOGO), out = new Buf(LOGO, LOGO), at = inside[shape]
  const pairs = (n: number[]) => Array.from({ length: n.length / 2 }, (_, i) => [n[i * 2], n[i * 2 + 1]] as [number, number])
  paint({
    r: (c, x, y, w, h) => art.rect(x, y, Math.round(w), Math.round(h), hex(c)), o: (c, x, y, rx, ry = rx) => art.oval(x, y, rx, ry, hex(c)), p: (c, ...n) => art.poly(pairs(n), hex(c)),
    l: (c, thick, ...n) => pairs(n).forEach(([x, y], i, all) => i && art.line(all[i - 1][0], all[i - 1][1], x, y, hex(c), thick)),
  })
  for (let y = 0; y < LOGO; y++) for (let x = 0; x < LOGO; x++) {
    const u = x - 15.5, v = y - 15.5
    if (!at(u, v)) continue
    // an outline, a ring with light from the top left, and the drawing inside
    const near = (d: number) => !at(u - d, v) || !at(u + d, v) || !at(u, v - d) || !at(u, v + d)
    const drawn = art.get(x, y), light = u + v < 0
    out.set(x, y, near(1) ? 0x141830 : near(3) ? mix(hex(ring), light ? 0xffffff : 0x2a1540, 0.22) : drawn >= 0 ? drawn : mix(hex(back), light ? 0xffffff : 0x2a1540, Math.min(0.16, Math.abs(u + v) / 170)))
  }
  ready.set(name, out)
  return out
}

const pictures = new Map<string, string>()
/** The same as an image for the page. */
export function logoImage(name: string): string | null {
  const b = logo(name)
  if (!b) return null
  if (!pictures.has(name)) {
    const canvas = document.createElement('canvas')
    canvas.width = canvas.height = LOGO
    const data = new ImageData(LOGO, LOGO)
    b.px.forEach((c, i) => { if (c >= 0) data.data.set([c >> 16, (c >> 8) & 255, c & 255, 255], i * 4) })
    canvas.getContext('2d')!.putImageData(data, 0, 0)
    pictures.set(name, canvas.toDataURL())
  }
  return pictures.get(name)!
}

/** The companies that a text talks about. */
export const companiesIn = (text: string) => Object.keys(LOGOS).filter((name) => text.includes(name))
