<script lang="ts">
  import { date, int, lc, monthName, pct, weeks } from '../lib/format'
  import { game } from '../lib/game.svelte'
  import { productIcon } from '../lib/icons'
  import type { Product, SalesWeek } from '../lib/types'
  import Graph from '../parts/Graph.svelte'
  import Icon from '../parts/Icon.svelte'

  /** The product being looked at, empty for the whole company. */
  let { chosen = $bindable('') }: { chosen?: string } = $props()

  const s = $derived(game.state!)
  const sales = $derived(s.sales ?? [])
  const one = $derived(sales.find((x) => x.key === chosen))
  const product = $derived(s.products.find((p) => p.key === one?.key))
  const month = $derived(Math.floor(((s.week % 52) * 12) / 52))

  /** The weeks of the product, or of everything added up. */
  const rows = $derived.by(() => {
    if (one) return one.weeks
    const all = new Map<number, SalesWeek>()
    for (const x of sales)
      for (const w of x.weeks) {
        const sum = all.get(w.week) ?? { week: w.week, units: 0, value: 0, market: 0, left: 0, cost: 0 }
        all.set(w.week, { ...sum, units: sum.units + w.units, value: sum.value + w.value, cost: sum.cost + w.cost })
      }
    return [...all.values()].sort((a, b) => a.week - b.week)
  })
  const total = (list: SalesWeek[], what: 'units' | 'value' | 'cost') => list.reduce((sum, w) => sum + w[what], 0)
  const recent = $derived(rows.slice(-4))
  const before = $derived(rows.slice(-8, -4))
  const change = $derived(before.length === 4 && total(before, 'value') > 0 ? total(recent, 'value') / total(before, 'value') - 1 : null)
  const margin = $derived(total(recent, 'value') > 0 ? 1 - total(recent, 'cost') / total(recent, 'value') : null)
  const pace = $derived(total(recent, 'units') / Math.max(1, recent.length))
  const empty = $derived(rows.filter((w) => w.left === 0 && w.units === 0).length)
  const ranking = $derived(sales.map((x) => ({ key: x.key, name: x.name, value: total(x.weeks.filter((w) => w.week > s.week - 12), 'value') })).filter((x) => x.value > 0).sort((a, b) => b.value - a.value))
  const short = (x: number) => (x >= 1e6 ? `${+(x / 1e6).toFixed(2)}M` : x >= 1e4 ? `${+(x / 1e3).toFixed(1)}k` : int(x))
  const share = (x: number) => `${+(x * 100).toFixed(1)}%`
  const seasons = $derived(s.products.filter((p) => p.season && p.season.weeks > 0).sort((a, b) => b.season!.weeks - a.season!.weeks))
  const best = (p: Product) => p.season!.months!.map((x, i) => (x > 1.15 ? monthName(i + 1) : '')).filter(Boolean).join(', ')
</script>

{#snippet progress(p: Product)}
  <progress max={p.season!.need} value={p.season!.weeks} aria-label="Weeks selling {p.name}"></progress>
  <span class="small muted">{p.season!.weeks} of {weeks(p.season!.need)} with sales</span>
{/snippet}

{#if !sales.length}
  <p class="frame panel">The graphs start with your first sale.</p>
{:else}
  <label class="frame panel row">Look at
    <select bind:value={chosen}><option value="">The whole company</option>{#each sales as x (x.key)}<option value={x.key}>{x.name}</option>{/each}</select></label>

  <dl class="tiles">
    <div class="frame panel"><dt>Sales, last {weeks(recent.length)}</dt><dd>{lc(total(recent, 'value'))}</dd>
      <dd class="small {change === null ? 'muted' : change >= 0 ? 'good' : 'bad'}">{change === null ? 'nothing to compare yet' : `${pct(Math.abs(change))} ${change >= 0 ? 'more' : 'less'} than the 4 before`}</dd></div>
    <div class="frame panel"><dt>Margin over the products</dt><dd>{margin === null ? '-' : pct(margin)}</dd><dd class="small muted">before salaries and fixed costs</dd></div>
    {#if one && product}
      <div class="frame panel"><dt>Stock lasts</dt><dd>{!product.qty ? 'Sold out' : pace ? weeks(Math.round(product.qty / pace)) : '-'}</dd><dd class="small muted">selling {int(pace)} per week</dd></div>
      <div class="frame panel"><dt>Weeks without stock</dt><dd>{empty}</dd><dd class="small muted">of the last {rows.length}</dd></div>
    {:else}
      <div class="frame panel"><dt>Best seller</dt><dd>{ranking[0]?.name ?? '-'}</dd><dd class="small muted">in the last 12 weeks</dd></div>
      <div class="frame panel"><dt>Products selling</dt><dd>{ranking.length}</dd><dd class="small muted">in the last 12 weeks</dd></div>
    {/if}
  </dl>

  <div class="two">
    <section class="frame panel stack tight"><h3>Sales per week, in LC</h3>
      <Graph title="Sales per week" format={short} from={date(rows[0].week)} to={date(rows.at(-1)!.week)}
        points={rows.map((w) => ({ label: date(w.week), value: w.value, note: one ? `${int(w.units)} units` : undefined }))} /></section>

    {#if one && product}
      {#if product.share !== undefined}
      <section class="frame panel stack tight"><h3>Your share of the market</h3>
        <Graph title="Market share per week" kind="line" format={share} from={date(rows[0].week)} to={date(rows.at(-1)!.week)}
          points={rows.map((w) => ({ label: date(w.week), value: w.market ? w.units / w.market : 0, note: `${int(w.units)} of ${int(w.market)}` }))} /></section>
      {:else}
      <section class="frame panel stack tight"><h3>Units sold per week</h3>
        <Graph title="Units sold per week" kind="line" format={short} from={date(rows[0].week)} to={date(rows.at(-1)!.week)}
          points={rows.map((w) => ({ label: date(w.week), value: w.units }))} /></section>
      {/if}

      <section class="frame panel stack tight wide"><h3>When it sells best</h3>
        {#if product.season?.months}
          <Graph title="Demand of each month compared to the average" every marked={month} average={1} averageName="average" format={(x) => pct(x)}
            points={product.season.months.map((x, i) => ({ label: monthName(i + 1), value: x, note: i === month ? 'now' : undefined }))} />
          <p class="muted">{best(product) ? `Best: ${best(product)}.` : 'It sells about the same all year.'} The month we are in is gold, and 100% is the average of the year.</p>
        {:else if product.season}
          <p class="row"><Icon name="lock" size={16} /> Keep selling {product.name} to learn its seasons.</p>
          <div class="row">{@render progress(product)}</div>
        {/if}
      </section>
    {:else}
      <section class="frame panel stack tight"><h3>Sales by product, last 12 weeks</h3>
        <ul class="ranking">
          {#each ranking.slice(0, 8) as r (r.key)}
            <li><button onclick={() => (chosen = r.key)} title="See {r.name}"><Icon name={productIcon(r.key)} size={22} /><span class="name">{r.name}</span>
              <span class="bar"><span style:width="{Math.max(1, (r.value / ranking[0].value) * 100)}%"></span></span><span class="num value">{short(r.value)}</span></button></li>
          {:else}<li class="muted">Nothing sold in the last 12 weeks.</li>{/each}
        </ul>
        {#if ranking.length > 8}<p class="small muted">And {ranking.length - 8} more, in the list above.</p>{/if}
      </section>
      <section class="frame panel stack wide"><h3>Seasons</h3>
        <p class="muted">In which months does each product sell best? You learn it by selling.</p>
        <ul class="cards">
          {#each seasons as p (p.key)}
            <li class="season"><Icon name={productIcon(p.key)} size={26} /><div><strong>{p.name}</strong>
              <p class="row tight">{#if p.season!.months}<Icon name="good" size={14} /> <span>{best(p) || 'the same all year'}</span>{:else}{@render progress(p)}{/if}</p></div></li>
          {/each}
        </ul>
      </section>
    {/if}
  </div>
{/if}

<style>
  .tiles { display: grid; grid-template-columns: repeat(auto-fit, minmax(12rem, 1fr)); gap: 0.9rem; }
  .tiles dt { color: var(--text-2); font-size: 0.95rem; }
  .tiles dd:not(.small) { font: 400 1.75rem/1.1 var(--title); }
  .two { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 25rem), 1fr)); gap: 0.9rem; }
  .two > section { min-width: 0; }
  .wide { grid-column: 1 / -1; }
  .ranking button { display: grid; grid-template-columns: 22px minmax(0, 9.5rem) minmax(3rem, 1fr) 3.6rem; align-items: center; gap: 0.6rem; width: 100%; min-height: 1.9rem; padding: 0; border: 0; background: none; text-align: left; }
  .ranking button:hover .name { text-decoration: underline; }
  .name { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
  .bar span { display: block; height: 1rem; background: var(--gold); }
  .value { text-align: right; }
  .season { display: flex; align-items: center; gap: 0.7rem; padding: 0.5rem 0.7rem; background: var(--night-2); }
  .season :global(svg) { color: var(--good); }
  progress { appearance: none; width: 9rem; height: 0.8rem; border: 2px solid #8f93b8; background: var(--night); }
  progress::-webkit-progress-bar { background: var(--night); }
  progress::-webkit-progress-value { background: var(--gold); }
  progress::-moz-progress-bar { background: var(--gold); }
</style>
