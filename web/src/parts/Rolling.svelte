<script lang="ts">
  import { still } from '../lib/talk'

  // A number that runs to its new value.
  let { value, format }: { value: number; format: (x: number) => string } = $props()
  // svelte-ignore state_referenced_locally
  let shown = $state(value)
  // svelte-ignore state_referenced_locally
  let from = value
  let way = $state('')

  $effect(() => {
    const to = value, start = from
    if (to === start) return
    from = to
    if (still()) { shown = to; return }
    way = to > start ? 'up' : 'down'
    const begin = performance.now()
    let frame = requestAnimationFrame(function step(now) {
      const t = Math.min(1, (now - begin) / 650)
      shown = start + (to - start) * (1 - (1 - t) ** 3)
      if (t < 1) frame = requestAnimationFrame(step)
      else way = ''
    })
    return () => cancelAnimationFrame(frame)
  })
</script>

<span class="hidden">{format(value)}</span><span class={['num', way]} aria-hidden="true">{format(shown)}</span>

<style>
  span { display: inline-block; transition: color 0.3s, transform 0.12s; }
  .up { color: var(--good); transform: translateY(-2px); }
  .down { color: var(--bad); transform: translateY(1px); }
</style>
