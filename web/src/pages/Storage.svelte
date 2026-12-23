<script lang="ts">
  import { int, lc, pct } from '../lib/format'
  import { game } from '../lib/game.svelte'
  import { productIcon } from '../lib/icons'
  import type { Warehouse } from '../lib/types'
  import Badge from '../parts/Badge.svelte'
  import Icon from '../parts/Icon.svelte'
  import Shelves from '../parts/Shelves.svelte'

  let { house }: { house: Warehouse } = $props()
  const s = $derived(game.state!)
  const now = $derived(house.tiers[house.tier]), next = $derived(house.tiers[house.tier + 1])
  const mine = $derived(Math.min(house.stored, now.size)), theirs = $derived(Math.max(0, house.stored - now.size))
  const coming = $derived(house.stored + house.coming), over = $derived(coming > house.capacity)
  const buy = () => (game.question = { title: `Buy the ${next.name.toLowerCase()}?`, yes: `Pay ${lc(next.price)}`, act: () => void game.act('warehouse', { what: 'buy' }),
    text: [`From ${int(now.size)} to ${int(next.size)} m³, right away. You have ${lc(s.cash)}${s.committed > 0 ? `, and ${lc(s.committed)} still to pay` : ''}.`] })
</script>

{#snippet meter(used: number, size: number, label: string)}
  <div class="meter" role="img" aria-label="{label}: {int(used)} of {int(size)} cubic meters"><span class={[{ full: used > size * 0.9 }]} style:width="{Math.min(100, (used / size) * 100)}%"></span></div>
  <p><strong class="num">{int(used)} of {int(size)} m³</strong> <span class="muted">{pct(used / size)} full</span></p>
{/snippet}

<section class="frame panel"><h2>Warehouse</h2></section>
<div class="house">
  <article class="frame panel stack tight">
    <div class="row between"><h3>{now.name}</h3><Badge>Tier {house.tier + 1} of {house.tiers.length}</Badge></div>
    <Shelves {house} />
    {@render meter(mine, now.size, now.name)}
    {#if house.coming}<p class={['row tight', { bad: over }]}>{#if over}<Icon name="bad" size={14} />{/if} {int(house.coming)} m³ more on the way{over ? ', more than what is free now' : ''}.</p>{/if}
    {#if house.port.length}
      <div class="port"><p class="row tight bad"><Icon name="bad" size={14} /> <strong>Waiting at the port, for {pct(house.portFee)} of the cost per week</strong></p>
        <ul>{#each house.port as x, i (i)}<li>{int(x.qty)} {x.name}, {int(x.volume)} m³: {lc(x.fee)} per week</li>{/each}</ul></div>
    {/if}
    {#if house.goods.length}<ul class="goods">{#each house.goods.toSorted((a, b) => b.volume - a.volume) as g (g.key)}<li><Icon name={productIcon(g.key)} size={20} /> {g.name} <span class="muted num">{int(g.volume)} m³</span></li>{/each}</ul>{/if}
  </article>
  <article class="frame panel stack tight">
    <h3>More space</h3>
    <ol>{#each house.tiers as t, i (t.name)}
      <li class={[{ on: i === house.tier, past: i < house.tier }]}><span>{t.name}</span><strong class="num">{int(t.size)} m³</strong><span class="num">{i <= house.tier ? (i === house.tier ? 'yours' : '') : lc(t.price)}</span></li>{/each}</ol>
    {#if next}<div><button class="btn main" disabled={game.busy || s.cash < next.price} onclick={buy}>Buy the {next.name.toLowerCase()}, {lc(next.price)}</button></div>
      {#if s.cash < next.price}<p class="small muted">You need {lc(next.price - s.cash)} more.</p>{/if}{/if}
    <h3>Keller + Müller's warehouse</h3>
    {#if house.rented}<Shelves {house} rented />{@render meter(theirs, house.rentSize, "Keller + Müller's warehouse")}
      <div><button class="btn" disabled={game.busy || theirs > 0} onclick={() => game.act('warehouse', { what: 'leave' })}>Stop renting</button></div>
      {#if theirs > 0}<p class="small muted">You can leave when it is empty.</p>{/if}
    {:else}<p>{int(house.rentSize)} m³ more, filled after yours is full.</p>
      {#if s.forwarder.key === 'km'}<div><button class="btn" disabled={game.busy} onclick={() => game.act('warehouse', { what: 'rent' })}>Rent, {lc(house.rent)} per month</button></div>
      {:else}<p class="row tight muted"><Icon name="lock" size={14} /> Only for Keller + Müller's clients, {lc(house.rent)} per month</p>{/if}{/if}
  </article>
</div>

<style>
  .house { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 24rem), 1fr)); gap: 0.9rem; align-items: start; }
  .meter { height: 1.1rem; background: var(--night); border: 2px solid #8f93b8; }
  .meter span { display: block; height: 100%; background: var(--gold); transition: width 0.4s steps(10); }
  .meter .full { background: #d84a4a; }
  .goods { display: flex; flex-wrap: wrap; gap: 0.2rem 1rem; }
  .goods li { display: flex; align-items: center; gap: 0.4rem; }
  .port { padding: 0.5rem 0.7rem; background: var(--night-2); }
  ol li { display: grid; grid-template-columns: 1fr 5.5rem 7rem; gap: 0.5rem; padding: 0.25rem 0.6rem; }
  ol li > :nth-child(n + 2) { text-align: right; }
  ol li.on { background: var(--gold); color: var(--ink); }
  ol li.past { color: var(--text-2); }
</style>
