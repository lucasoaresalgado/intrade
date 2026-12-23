<script lang="ts">
  import { draw, SIZE, type Mood, type Person } from '../lib/people'
  import { still, talkTime } from '../lib/talk'

  let { who, mood = 'info', line = '', name = '', locked = false }: {
    who: Person; mood?: Mood
    /** What they are saying: the mouth moves, and they react when it changes. */
    line?: string
    /** Written on the picture. */
    name?: string
    locked?: boolean
  } = $props()
  let canvas: HTMLCanvasElement
  let card: HTMLElement
  let quietAt = 0

  $effect(() => {
    if (!line) return
    quietAt = performance.now() + talkTime(line.length) * 1000
    if (still()) return
    const jump = mood === 'upset' ? [0, -7, 7, -6, 6, -3, 0].map((x) => ({ transform: `translateX(${x}px)` }))
      : mood === 'bad' ? [0, -4, 4, -4, 2, 0].map((x) => ({ transform: `translateX(${x}px)` }))
      : (mood === 'joy' ? [0, -14, 0, -10, 0, -5, 0] : [0, mood === 'good' ? -10 : -4, 0, mood === 'good' ? -4 : 0, 0]).map((y) => ({ transform: `translateY(${y}px)` }))
    canvas.animate(jump, { duration: mood === 'joy' ? 700 : 420, easing: 'steps(8)' })
  })

  $effect(() => {
    const pen = canvas.getContext('2d')!
    // everybody blinks, breathes and looks around at their own time
    const own = Math.random() * 20
    let blink = own % 3, look = 2, gaze = 0
    const paint = () => {
      if (document.hidden) return
      const now = performance.now(), time = now / 1000 + own
      const t = now / 1000 - blink
      if (t > 0.3) blink = now / 1000 + 1.8 + Math.random() * 3.5
      if (now / 1000 > look) {
        look = now / 1000 + 1 + Math.random() * 3
        gaze = Math.random() < 0.6 ? 0 : Math.random() < 0.5 ? -1 : 1
      }
      const talking = now < quietAt
      const pose = still() ? { mood, lids: 0, mouth: 0, gaze: 0, body: 0, head: 0, time: 0.7 } : {
        mood, gaze: talking ? 0 : gaze, time,
        lids: t < 0 || t > 0.3 ? 0 : t > 0.1 && t < 0.2 ? 2 : 1,
        mouth: talking ? [1, 2, 0, 2, 1, 0, 1][Math.floor(time * 9) % 7] : 0,
        body: Math.sin(time * 1.7) > 0 ? 1 : 0, head: Math.sin(time * 1.7 - 0.7) > 0 ? 1 : 0,
        // laughs and bounces, or breathes fast and says no with the head
        ...(mood === 'joy' ? { body: Math.sin(time * 7) > 0 ? 1 : 0, head: [0, 1, 2, 1][Math.floor(time * 4.5) % 4], ...(time % 4.2 < 1.9 && !talking ? { lids: 2, mouth: Math.floor(time * 7) % 2 ? 2 : 1 } : {}) } : {}),
        ...(mood === 'upset' ? { body: Math.sin(time * 5) > 0 ? 1 : 0, head: Math.sin(time * 5 - 0.6) > 0 ? 1 : 0, turn: time % 3.4 < 1.4 ? [-1, -2, -1, 0, 1, 2, 1, 0][Math.floor(time * 11) % 8] : 0, ...(time % 3.4 < 1.4 ? { lids: 2, gaze: 0 } : {}) } : {}),
      }
      pen.putImageData(new ImageData(draw(who, pose), SIZE, SIZE), 0, 0)
    }
    paint()
    if (still() || locked) return
    const timer = setInterval(paint, 90)
    return () => clearInterval(timer)
  })

  /** The card leans to where the mouse is. */
  function lean(e: PointerEvent) {
    if (still() || e.pointerType === 'touch') return
    const r = card.getBoundingClientRect()
    const x = (e.clientX - r.left) / r.width - 0.5, y = (e.clientY - r.top) / r.height - 0.5
    card.style.transform = `perspective(400px) rotateY(${x * 26}deg) rotateX(${-y * 26}deg) scale(1.05)`
  }
</script>

<!-- only decoration: what they say is written next to them -->
<div class={['holder', { locked }]} role="presentation" onpointermove={lean} onpointerleave={() => (card.style.transform = '')}>
  <div class="card" bind:this={card}>
    <canvas bind:this={canvas} width={SIZE} height={SIZE} aria-hidden="true"></canvas>
    {#if name}<span class="name" aria-hidden="true">{name}</span>{/if}
  </div>
</div>

<style>
  .holder { flex: none; width: var(--portrait, 128px); height: var(--portrait, 128px); }
  .card { position: relative; width: 100%; height: 100%; overflow: hidden; background: var(--night); transition: transform 0.15s; }
  canvas { display: block; width: 100%; height: 100%; image-rendering: pixelated; }
  .locked canvas { filter: grayscale(1) brightness(0.35); }
  .name { position: absolute; inset: auto 0 0; padding: 0 0.3rem; background: #12152bcc; color: var(--gold-2); font: 400 1.05rem/1.2 var(--title); text-align: center; white-space: nowrap; }
</style>
