<script lang="ts">
  import { untrack } from 'svelte'
  import { still, talkTime } from '../lib/talk'

  // Writes the text letter by letter. The space for all of it is there from the start, and a screen reader gets it at once.
  let { text, before = 0, total }: { text: string; /** Letters of the lines said before this one, and of all lines. */ before?: number; total?: number } = $props()
  let shown = $state(0)

  $effect(() => {
    const size = text.length
    if (still()) { shown = size; return }
    const [first, all] = untrack(() => [before, total ?? size])
    const start = performance.now(), speed = all / (talkTime(all) * 1000)
    shown = 0
    let frame = requestAnimationFrame(function step(now) {
      shown = Math.max(0, Math.min(size, Math.floor((now - start) * speed) - first))
      if (shown < size) frame = requestAnimationFrame(step)
    })
    return () => cancelAnimationFrame(frame)
  })
</script>

<span class="hidden">{text}</span><span aria-hidden="true">{text.slice(0, shown)}<span class="later">{text.slice(shown)}</span></span>

<style>
  .later { visibility: hidden; }
</style>
