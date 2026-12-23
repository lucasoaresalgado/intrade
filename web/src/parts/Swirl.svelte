<script lang="ts">
  import { still } from '../lib/talk'

  let { tones = [0x1c1440, 0x3a2470, 0x1f5a7c, 0x2f8a8c] }: { tones?: number[] } = $props()
  let canvas: HTMLCanvasElement
  const W = 128, H = 80

  // slow paint going around, in big pixels
  $effect(() => {
    const pen = canvas.getContext('2d')!, image = pen.createImageData(W, H), colors = tones
    const paint = () => {
      if (document.hidden) return
      const t = still() ? 3 : performance.now() / 4000
      for (let y = 0, i = 0; y < H; y++) for (let x = 0; x < W; x++, i += 4) {
        let u = (x - W / 2) / H, v = (y - H / 2) / H
        const far = Math.hypot(u, v), turn = Math.atan2(v, u) + 1.6 * Math.sin(t * 0.5) - far * 4
        u = Math.cos(turn) * far * 5; v = Math.sin(turn) * far * 5
        for (let n = 0; n < 3; n++) { const a = u + Math.sin(v + t + n), b = v + Math.cos(u * 0.9 - t * 0.8); u = a; v = b }
        const at = Math.max(0, Math.min(colors.length - 1, Math.floor((Math.sin(u + v) * 0.5 + 0.5) * colors.length))), c = colors[at], dim = 1 - Math.min(0.7, far * 0.75)
        image.data[i] = (c >> 16) * dim; image.data[i + 1] = ((c >> 8) & 255) * dim; image.data[i + 2] = (c & 255) * dim; image.data[i + 3] = 255
      }
      pen.putImageData(image, 0, 0)
    }
    paint()
    if (still()) return
    const timer = setInterval(paint, 80)
    return () => clearInterval(timer)
  })
</script>

<canvas bind:this={canvas} width={W} height={H} aria-hidden="true"></canvas>

<style>
  canvas { position: fixed; inset: 0; z-index: -1; width: 100%; height: 100%; image-rendering: pixelated; }
</style>
