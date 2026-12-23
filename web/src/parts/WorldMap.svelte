<script lang="ts">
  import { game } from '../lib/game.svelte'
  import { COLORS, ICONS } from '../lib/icons'
  import { HEIGHT, HOME, LAND_PATH, PORTS, WIDTH } from '../lib/map'
  import type { Cargo, Shipment } from '../lib/types'

  let { shipments, cargos }: { shipments: Shipment[]; cargos: Cargo[] } = $props()
  const week = $derived(game.state!.week)

  const moving = $derived([
    ...shipments.map((s) => {
      const waiting = s.state === 'supplier' || s.state === 'warehouse'
      const done = s.state === 'transit' ? Math.min(0.94, Math.max(0.05, (week - s.ordered) / Math.max(1, s.arrives - s.ordered))) : waiting ? 0 : 1
      return { id: s.id, country: s.country, mode: s.mode, done, name: `#${s.id}: ${s.name}` }
    }),
    ...cargos.map((c) => ({ id: c.id, country: c.country, mode: 'air' as const, done: Math.min(0.9, Math.max(0.1, 1 - (c.arrives - week) / 2)), name: `#${c.id}: ${c.cargo} of ${c.client}` })),
  ].map((x) => {
    const [x0, y0] = PORTS[x.country]
    return { ...x, x: x0 + (HOME[0] - x0) * x.done, y: y0 + (HOME[1] - y0) * x.done }
  }))
  /** Those of the same kind too close to tell apart are drawn as one. Different kinds make room for each other. */
  const drawn = $derived.by(() => {
    const out: { id: number; x: number; y: number; mode: string; names: string[] }[] = []
    for (const m of moving) {
      const near = out.find((o) => o.mode === m.mode && Math.hypot(o.x - m.x, o.y - m.y) < 8)
      if (near) near.names.push(m.name)
      else out.push({ id: m.id, x: m.x, y: m.y, mode: m.mode, names: [m.name] })
    }
    out.forEach((o, i) => {
      const free = (y: number) => y > 5 && y < HEIGHT - 1.5 && !out.slice(0, i).some((other) => Math.abs(other.x - o.x) < 10 && Math.abs(other.y - y) < 5)
      const move = [0, 5, -5, 10, -10, 15, -15].find((d) => free(o.y + d))
      if (move) o.y += move
    })
    return out
  })
  const routes = $derived([...new Set(moving.map((x) => x.country))])

  const sprite = (mode: string) => ICONS[mode as 'sea'].flatMap((row, y) =>
    [...row.matchAll(/([^.])\1*/g)].map((m) => ({ d: `M${m.index} ${y}h${m[0].length}v1h-${m[0].length}z`, color: COLORS[m[1]] })))
</script>

<svg viewBox="0 0 {WIDTH} {HEIGHT}" role="img" aria-label="World map with {moving.length} shipments on the way" shape-rendering="crispEdges">
  <rect width={WIDTH} height={HEIGHT} fill="#0f2f3c" />
  <path d={LAND_PATH} fill="#6f9a6b" />
  {#each routes as c (c)}
    <line x1={PORTS[c][0]} y1={PORTS[c][1]} x2={HOME[0]} y2={HOME[1]} stroke="#f1dfc0" stroke-width=".5" stroke-dasharray="1 1" />
    <rect x={PORTS[c][0] - 1.5} y={PORTS[c][1] - 1.5} width="3" height="3" fill="#c8323a" stroke="#f1dfc0" stroke-width=".7" />
  {/each}
  <rect x={HOME[0] - 1.5} y={HOME[1] - 1.5} width="3" height="3" fill="#4fae46" stroke="#f1dfc0" stroke-width=".7" />
  {#each drawn as m (m.id)}
    <g transform="translate({m.x - 4.6} {m.y - 4}) scale(.4)">
      <title>{m.names.join('\n')}</title>
      {#each sprite(m.mode) as p (p.d)}<path d={p.d} fill={p.color} />{/each}
    </g>
    <text x={m.x > WIDTH - 24 ? m.x - 5.2 : m.x + 5.2} text-anchor={m.x > WIDTH - 24 ? 'end' : 'start'} y={m.y + 1} font-size="3.4" fill="#fff" stroke="#12152b" stroke-width=".9" paint-order="stroke">{m.names.length > 1 ? `${m.names.length} shipments` : `#${m.id}`}</text>
  {/each}
</svg>

<style>
  svg { display: block; width: 100%; height: auto; }
  text { font-family: var(--body); font-weight: 600; }
</style>
