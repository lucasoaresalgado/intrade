<script lang="ts">
  import { date, rate } from '../lib/format'

  let { data, week }: { data: number[]; week: number } = $props()
  let width = $state(600)
  let picked = $state<number | null>(null)

  const height = 220
  const box = { left: 44, right: 62, top: 14, bottom: 28 }
  const first = $derived(week - data.length + 1)
  const low = $derived(Math.floor((Math.min(...data) - 0.05) * 5) / 5)
  const high = $derived(Math.ceil((Math.max(...data) + 0.05) * 5) / 5)
  const x = $derived((i: number) => box.left + (data.length > 1 ? (i / (data.length - 1)) * (width - box.left - box.right) : 0))
  const y = $derived((v: number) => box.top + ((high - v) / (high - low)) * (height - box.top - box.bottom))
  const ticks = $derived([0, 1, 2, 3].map((i) => low + ((high - low) * i) / 3))
  const last = $derived(data.length - 1)

  function pick(e: PointerEvent) {
    const r = (e.currentTarget as SVGElement).getBoundingClientRect()
    picked = Math.min(last, Math.max(0, Math.round(((e.clientX - r.left - box.left) / (width - box.left - box.right)) * last)))
  }
  function keys(e: KeyboardEvent) {
    const step = { ArrowLeft: -1, ArrowRight: 1 }[e.key]
    if (!step) return
    e.preventDefault()
    picked = Math.min(last, Math.max(0, (picked ?? last) + step))
  }
</script>

<div class="chart" bind:clientWidth={width}>
  <!-- svelte-ignore a11y_no_noninteractive_tabindex, a11y_no_noninteractive_element_interactions -->
  <svg {width} {height} role="img" aria-label="Price of the dollar from {date(first)} to {date(week)}, now {rate(data[last])} LC. The table below has every week."
    tabindex="0" onpointermove={pick} onpointerleave={() => (picked = null)} onkeydown={keys} onblur={() => (picked = null)}>
    {#each ticks as t (t)}
      <line x1={box.left} x2={width - box.right} y1={y(t)} y2={y(t)} stroke="#2a3056" stroke-width="1" />
      <text x={box.left - 8} y={y(t) + 5} text-anchor="end">{rate(t)}</text>
    {/each}
    <text x={box.left} y={height - 6}>{date(first)}</text>
    {#if last > 0}<text x={width - box.right} y={height - 6} text-anchor="end">{date(week)}</text>{/if}
    <polyline points={data.map((v, i) => `${x(i)},${y(v)}`).join(' ')} fill="none" stroke="#f2ab27" stroke-width="2" />
    <rect x={x(last) - 4} y={y(data[last]) - 4} width="8" height="8" fill="#f2ab27" stroke="#12152b" stroke-width="2" />
    <text class="now" x={x(last) + 10} y={y(data[last]) + 5}>{rate(data[last])}</text>
    {#if picked !== null}
      <line x1={x(picked)} x2={x(picked)} y1={box.top} y2={height - box.bottom} stroke="#b9b6d3" stroke-width="1" />
      <rect x={x(picked) - 4} y={y(data[picked]) - 4} width="8" height="8" fill="#f1dfc0" stroke="#12152b" stroke-width="2" />
    {/if}
  </svg>
  {#if picked !== null}
    <p class="tip num" style:left="{Math.min(Math.max(x(picked), 70), width - 70)}px" role="status">{date(first + picked)}: {rate(data[picked])} LC</p>
  {/if}
</div>
<details>
  <summary>See as a table</summary>
  <div class="numbers">
    <table><thead><tr><th>Week</th><th class="n">1 USD in LC</th></tr></thead>
      <tbody>{#each data as v, i (i)}<tr><td>{date(first + i)}</td><td class="n">{rate(v)}</td></tr>{/each}</tbody></table>
  </div>
</details>

<style>
  .chart { position: relative; min-width: 0; }
  /* out of the flow, so an old width never holds the page open */
  .chart { height: 220px; }
  svg { position: absolute; left: 0; top: 0; touch-action: pan-y; }
  text { fill: var(--text-2); font-family: var(--body); font-size: 14px; font-variant-numeric: tabular-nums; }
  .now { fill: var(--text); font-weight: 600; font-size: 16px; }
  .tip { position: absolute; top: -10px; transform: translateX(-50%); padding: 0.1rem 0.6rem; background: var(--paper); color: var(--ink); white-space: nowrap; pointer-events: none; }
  .numbers { max-height: 14rem; overflow: auto; }
  summary { cursor: pointer; padding: 0.4rem 0; }
</style>
