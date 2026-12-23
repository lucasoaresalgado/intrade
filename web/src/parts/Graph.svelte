<script lang="ts">
  // One series, as columns or as a line, starting from zero. With the values of each point on hover, by keyboard and in a table.
  export interface Point { label: string; value: number; note?: string }

  let { points, format, title, kind = 'bars', height = 210, from, to, marked = -1, average, averageName = '', every = false }: {
    points: Point[]; format: (x: number) => string; title: string; kind?: 'bars' | 'line'; height?: number
    /** What is written below the first and the last point. */
    from?: string; to?: string
    /** The point drawn in gold. Without one, all are. */
    marked?: number
    average?: number; averageName?: string
    /** Writes the label of every point. */
    every?: boolean
  } = $props()
  let width = $state(600)
  let picked = $state<number | null>(null)

  const GOLD = '#f2ab27'
  const box = $derived({ left: 64, right: average === undefined ? 12 : 62, top: 14, bottom: 28 })
  /** A round number for the top of the scale. */
  const top = $derived.by(() => {
    const most = Math.max(...points.map((p) => p.value), average ?? 0) || 1
    const unit = 10 ** Math.floor(Math.log10(most))
    return unit * [1, 1.5, 2, 3, 4, 5, 6, 8, 10].find((x) => x * unit >= most * 1.02)! || most
  })
  const step = $derived((width - box.left - box.right) / Math.max(1, points.length))
  const x = $derived((i: number) => box.left + step * (i + 0.5))
  const y = $derived((v: number) => box.top + (1 - v / top) * (height - box.top - box.bottom))
  const thick = $derived(Math.max(2, Math.min(34, Math.floor(step) - 2)))
  const last = $derived(points.length - 1)

  function pick(e: PointerEvent) {
    const r = (e.currentTarget as SVGElement).getBoundingClientRect()
    picked = Math.min(last, Math.max(0, Math.floor((e.clientX - r.left - box.left) / step)))
  }
  function keys(e: KeyboardEvent) {
    const move = { ArrowLeft: -1, ArrowRight: 1 }[e.key]
    if (!move) return
    e.preventDefault()
    picked = Math.min(last, Math.max(0, (picked ?? last) + move))
  }
</script>

<div class="chart" bind:clientWidth={width} style:height="{height}px">
  <!-- svelte-ignore a11y_no_noninteractive_tabindex, a11y_no_noninteractive_element_interactions -->
  <svg {width} {height} role="img" aria-label="{title}. The table below has every value." tabindex="0"
    onpointermove={pick} onpointerleave={() => (picked = null)} onkeydown={keys} onblur={() => (picked = null)}>
    {#each [0, 0.5, 1] as t (t)}
      <line x1={box.left} x2={width - box.right} y1={y(top * t)} y2={y(top * t)} stroke="#2a3056" stroke-width="1" />
      <text x={box.left - 8} y={y(top * t) + 5} text-anchor="end">{format(top * t)}</text>
    {/each}
    {#if kind === 'bars'}
      {#each points as p, i (i)}
        {#if p.value > 0}<rect x={Math.round(x(i) - thick / 2)} y={y(p.value)} width={thick} height={Math.max(1, y(0) - y(p.value))} shape-rendering="crispEdges"
          fill={picked === i ? '#f1dfc0' : marked < 0 || marked === i ? GOLD : '#6f86b8'} />{/if}
      {/each}
    {:else}
      <polyline points={points.map((p, i) => `${x(i)},${y(p.value)}`).join(' ')} fill="none" stroke={GOLD} stroke-width="2" />
      {@render dot(picked ?? last, picked === null ? GOLD : '#f1dfc0')}
    {/if}
    {#if average !== undefined}
      <line x1={box.left} x2={width - box.right} y1={y(average)} y2={y(average)} stroke="#f1dfc0" stroke-width="1" stroke-dasharray="4 4" />
      <text x={width - box.right + 6} y={y(average) + 5}>{averageName}</text>
    {/if}
    {#if every}
      {#each points as p, i (i)}<text x={x(i)} y={height - 8} text-anchor="middle" class={[{ now: i === marked }]}>{step < 34 ? p.label[0] : p.label.slice(0, 3)}</text>{/each}
    {:else}
      <text x={box.left} y={height - 8}>{from}</text>
      {#if last > 0}<text x={width - box.right} y={height - 8} text-anchor="end">{to}</text>{/if}
    {/if}
  </svg>
  {#if picked !== null && points[picked]}
    <p class="tip num" style:left="{Math.min(Math.max(x(picked), 120), Math.max(120, width - 120))}px" role="status">{points[picked].label}: <strong>{format(points[picked].value)}</strong>{points[picked].note ? `, ${points[picked].note}` : ''}</p>
  {/if}
</div>
<details>
  <summary>See as a table</summary>
  <div class="numbers"><table><tbody>
    {#each points as p, i (i)}<tr><td>{p.label}</td><td class="n">{format(p.value)}</td><td class="muted">{p.note ?? ''}</td></tr>{/each}
  </tbody></table></div>
</details>

{#snippet dot(i: number, color: string)}
  <rect x={x(i) - 4} y={y(points[i].value) - 4} width="8" height="8" fill={color} stroke="#12152b" stroke-width="2" />
{/snippet}

<style>
  .chart { position: relative; margin-top: 1.1rem; min-width: 0; }
  /* out of the flow, so an old width never holds the page open */
  svg { position: absolute; left: 0; top: 0; touch-action: pan-y; }
  text { fill: var(--text-2); font-family: var(--body); font-size: 14px; font-variant-numeric: tabular-nums; }
  .now { fill: var(--text); font-weight: 600; }
  .tip { position: absolute; top: -20px; transform: translateX(-50%); padding: 0.1rem 0.6rem; background: var(--paper); color: var(--ink); white-space: nowrap; pointer-events: none; }
  .numbers { max-height: 14rem; overflow: auto; }
  summary { cursor: pointer; padding: 0.3rem 0; }
</style>
