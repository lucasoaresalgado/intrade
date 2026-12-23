<script lang="ts">
  import { hex, mix } from '../lib/people'
  import { Buf, dots } from '../lib/scenes'
  import { still } from '../lib/talk'
  import type { Warehouse } from '../lib/types'

  let { house, rented = false }: { house: Warehouse; rented?: boolean } = $props()
  let canvas: HTMLCanvasElement
  const W = 240, H = 84
  // each warehouse has more and taller racks: columns, levels, size of a box
  const PLANS = [[2, 2, 13], [4, 3, 11], [6, 4, 9], [9, 5, 8]] as const
  const WALLS = [['#5a3a34', '#7a5040', '#4a3a44'], ['#31405c', '#3f5274', '#3c4252'], ['#26485a', '#326078', '#38444e'], ['#2a2f58', '#3a4278', '#363c50'], ['#54302c', '#743f36', '#4a3c3c']]
  const BOXES = ['#c8935a', '#b0743f', '#d8a868', '#4b8ac0', '#c85a4a', '#5aa05a', '#8c5bb5']
  const own = $derived(house.tiers[house.tier].size)
  const full = $derived(Math.max(0, Math.min(1, rented ? (house.stored - own) / house.rentSize : house.stored / own)))

  $effect(() => {
    const pen = canvas.getContext('2d')!
    const [columns, levels, box] = PLANS[rented ? 3 : house.tier], [wall, light, floor] = WALLS[rented ? 4 : house.tier].map(hex)
    // the boxes have the colors of the products, in the part of the space that each one takes
    const goods = house.goods, all = goods.reduce((sum, g) => sum + g.volume, 0)
    const room = new Buf(W, H), rack = Math.floor((W - 46) / columns), wide = Math.floor((rack - 6) / box), slots = columns * levels * wide, used = Math.ceil(slots * full)
    room.rect(0, 0, W, 62, (x, y) => (y / 62 + dots(x, y) * 0.4 < 0.55 ? wall : light)); for (let x = 0; x < W; x += 24) room.rect(x, 0, 2, 62, mix(wall, 0x12152b, 0.35))
    room.rect(0, 62, W, 22, (x, y) => ((x + y * 2) % 40 < 1 ? mix(floor, 0xffffff, 0.12) : floor)); room.rect(0, 62, W, 2, mix(floor, 0x12152b, 0.5)); room.rect(0, 76, W, 2, 0xe0a030)
    for (let i = 0; i < columns; i++) { const x = 14 + i * rack + rack / 2; room.rect(x - 8, 2, 16, 3, 0x12152b); room.rect(x - 7, 5, 14, 1, 0xfff0b8); room.halo(x, 6, 20, 0xffe8a0, 0.45) }
    let n = 0
    const step = box + 3
    for (let l = 0; l < levels; l++) for (let c = 0; c < columns; c++) {
      const x0 = 8 + c * rack, y = 70 - l * step
      for (let k = 0; k < wide; k++, n++) {
        if (n >= used) continue
        let at = ((n + 0.5) / Math.max(1, used)) * all, g = 0
        while (g < goods.length - 1 && at > goods[g].volume) at -= goods[g++].volume
        const tone = hex(BOXES[g % BOXES.length]), x = x0 + 3 + k * box, h = box - 1 - ((n * 7) % 3 === 0 ? 1 : 0)
        room.rect(x, y - h, box - 1, h, tone); room.rect(x, y - h, box - 1, 1, mix(tone, 0xffffff, 0.4)); room.rect(x + box - 3, y - h, 2, h, mix(tone, 0x2a1540, 0.4)); room.rect(x + box / 2 - 1, y - h, 1, h, mix(tone, 0xfff0c0, 0.5))
      }
      room.rect(x0, y, rack - 2, 2, 0xe2683c); room.rect(x0, y + 1, rack - 2, 1, 0x8a3420)
      room.rect(x0, y - step + 2, 2, step + 6, 0x3f6fb0); room.rect(x0 + rack - 4, y - step + 2, 2, step + 6, 0x2a4a80)
    }
    const paint = () => {
      if (document.hidden) return
      const b = new Buf(W, H); b.px.set(room.px)
      // a forklift goes from one side to the other
      const t = still() ? 3 : performance.now() / 1000, way = (t * 14) % 420, back = way > 210, x = Math.round(back ? 420 - way : way) - 14, y = 80
      const put = (dx: number, dy: number, w: number, h: number, c: number) => b.rect(back ? x + 26 - dx - w : x + dx, y + dy, w, h, c)
      put(2, -8, 15, 7, 0xf2ab27); put(2, -3, 15, 2, 0xb87418); put(4, -17, 1, 9, 0x2a2440); put(14, -17, 1, 9, 0x2a2440); put(3, -18, 13, 2, 0x2a2440)
      put(7, -14, 5, 6, 0x3f6fb0); put(8, -17, 4, 4, 0xe0a47c); put(8, -18, 4, 1, 0xf2ab27); put(18, -19, 2, 18, 0x565b78); put(20, -2, 7, 1, 0x8d93a8)
      if (full > 0) { put(20, -10, 7, 8, 0xc8935a); put(20, -10, 7, 1, 0xe8c090) }
      for (const w of [3, 12]) { put(w, -2, 5, 4, 0x1a1230); put(w + 2, 0, 1, 1, 0x8d93a8) }
      const image = pen.createImageData(W, H)
      b.px.forEach((c, i) => { image.data[i * 4] = c >> 16; image.data[i * 4 + 1] = (c >> 8) & 255; image.data[i * 4 + 2] = c & 255; image.data[i * 4 + 3] = 255 })
      pen.putImageData(image, 0, 0)
    }
    paint()
    if (still()) return
    const timer = setInterval(paint, 90)
    return () => clearInterval(timer)
  })
</script>

<canvas bind:this={canvas} width={W} height={H} aria-hidden="true"></canvas>

<style>
  canvas { display: block; width: 100%; image-rendering: pixelated; border: 3px solid var(--night); }
</style>
