<script lang="ts">
  import { untrack } from 'svelte'
  import { HEIGHT, scene, view, WIDTH } from '../lib/scenes'
  import { still } from '../lib/talk'

  // The place behind everything. It changes every 4 weeks, one pixel at a time.
  let { week }: { week: number } = $props()
  let canvas: HTMLCanvasElement
  let wide = $state(innerWidth), tall = $state(innerHeight)

  const now = $derived(view(week))
  const place = $derived(now.place), hour = $derived(now.hour)
  // whole numbers only, so all pixels have the same size
  const scale = $derived(Math.max(1, Math.ceil(Math.max(wide / WIDTH, tall / HEIGHT) - 0.02)))
  let shown: Uint32Array | null = null
  const turn = Uint8Array.from({ length: 4096 }, () => Math.random() * 255)

  $effect(() => {
    const frame = scene(place, hour), pen = canvas.getContext('2d')!, calm = untrack(still)
    const old = calm ? null : shown, begin = performance.now(), start = Math.random() * 40
    const picture = new ImageData(WIDTH, HEIGHT), all = new Uint32Array(picture.data.buffer)
    const paint = () => {
      if (document.hidden) return
      const passed = (performance.now() - begin) / 1000
      all.set(new Uint32Array(frame(calm ? 5 : start + passed).buffer))
      if (old && passed < 1.4) for (let i = 0; i < all.length; i++) if (turn[(i + (i >> 9) * 1237) & 4095] > (passed / 1.4) * 255) all[i] = old[i]
      pen.putImageData(picture, 0, 0)
      shown = all
    }
    paint()
    if (calm) return
    const timer = setInterval(paint, 100)
    return () => clearInterval(timer)
  })
</script>

<svelte:window bind:innerWidth={wide} bind:innerHeight={tall} />
<canvas bind:this={canvas} width={WIDTH} height={HEIGHT} aria-hidden="true" style:width="{WIDTH * scale}px" style:height="{HEIGHT * scale}px"></canvas>

<style>
  canvas { position: fixed; left: 50%; bottom: 0; z-index: -1; transform: translateX(-50%); image-rendering: pixelated; }
</style>
