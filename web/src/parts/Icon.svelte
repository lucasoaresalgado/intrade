<script lang="ts">
  import { COLORS, ICONS, type IconName } from '../lib/icons'

  let { name, size = 24 }: { name: IconName; size?: number } = $props()

  const drawing = $derived.by(() => {
    const rows = ICONS[name]
    const paths: Record<string, string> = {}
    rows.forEach((row, y) => {
      for (const m of row.matchAll(/([^.])\1*/g)) paths[m[1]] = `${paths[m[1]] ?? ''}M${m.index} ${y}h${m[0].length}v1h-${m[0].length}z`
    })
    return { width: Math.max(...rows.map((r) => r.length)), height: rows.length, paths: Object.entries(paths) }
  })
</script>

<svg viewBox="0 0 {drawing.width} {drawing.height}" width={size} height={(size * drawing.height) / drawing.width} aria-hidden="true" shape-rendering="crispEdges">
  {#each drawing.paths as [color, d] (color)}<path fill={COLORS[color]} {d} />{/each}
</svg>

<style>
  svg { flex: none; display: block; }
</style>
