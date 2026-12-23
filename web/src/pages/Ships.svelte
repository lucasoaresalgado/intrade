<script lang="ts">
  import { int, lc, weeks, when } from '../lib/format'
  import { game } from '../lib/game.svelte'
  import type { Shipment } from '../lib/types'
  import { productIcon } from '../lib/icons'
  import Badge from '../parts/Badge.svelte'
  import Flag from '../parts/Flag.svelte'
  import Logo from '../parts/Logo.svelte'
  import Icon from '../parts/Icon.svelte'
  import Ride from '../parts/Ride.svelte'
  import WorldMap from '../parts/WorldMap.svelte'

  const s = $derived(game.state!)
  const country = $derived((key: string) => s.countries.find((c) => c.key === key)!.name)
  const MODES = { sea: 'Maritime', air: 'Airfreight', land: 'Truck', courier: 'Courier' }
  const where = (x: Shipment): { kind: 'good' | 'bad' | 'info'; text: string } =>
    x.due ? { kind: 'bad', text: 'Tariff to pay' }
      : x.state === 'held' ? { kind: 'bad', text: 'Held: needs a license' }
        : x.state === 'customs' ? { kind: 'info', text: `In customs until ${when(x.release, s.week)}` }
          : x.state === 'supplier' ? { kind: 'info', text: 'Going to the warehouse' }
            : x.state === 'warehouse' ? { kind: 'info', text: 'In the warehouse' }
              : { kind: 'info', text: 'On the way' }
  const done = (x: Shipment) => Math.min(1, (s.week - x.ordered) / Math.max(1, x.arrives - x.ordered))
</script>

<div class="two">
<section class="frame map"><WorldMap shipments={s.shipments} cargos={s.cargos} /></section>

<div class="stack list">
{#each s.groups.filter((g) => g.asked) as g (g.id)}
  <section class="paper frame panel stack">
    <h3>Consolidation #{g.id} from {country(g.country)}: a supplier is late</h3>
    <p>{g.ready} of {g.total} orders are in the warehouse. You can also just wait for everything.</p>
    <div class="row">
      <button class="btn" disabled={game.busy || g.ready < 2} title={g.ready < 2 ? 'At least 2 orders must be in the warehouse' : ''} onclick={() => game.act('group', { id: g.id, choice: 'ship' })}>Ship what is there together</button>
      <button class="btn" disabled={game.busy} onclick={() => game.act('group', { id: g.id, choice: 'separate' })}>Ship each one alone, at full price</button>
    </div>
  </section>
{/each}

{#if s.cargos.some((c) => c.tell)}
  <section class="paper frame panel row between"><p>Clients don't know yet that their shipments are late.</p>
    <button class="btn main" disabled={game.busy} onclick={() => game.act('inform')}>Tell them</button></section>
{/if}

<div class="cards">
  {#each s.shipments as x (x.id)}
    <article class="frame panel ship">
      <Ride mode={x.mode} moving={x.state === 'transit' && !x.due} />
      <div class="stack tight">
        <h3>#{x.id} {x.name}</h3>
        <p class="row tight"><Icon name={productIcon(x.product)} size={20} /> {int(x.qty)} units <Flag country={x.country} /> {country(x.country)}</p>
        <div><Badge kind={where(x).kind}>{where(x).text}</Badge></div>
        {#if x.due}
          <p>Pay {lc(x.due)} before {when(x.deadline, s.week)}, or lose it for good.</p>
          <div><button class="btn main" disabled={game.busy} onclick={() => game.act('release', { id: x.id })}>Pay {lc(x.due)}</button></div>
        {:else if x.state === 'transit'}
          <progress value={done(x)} aria-label="Journey of shipment #{x.id}"></progress>
          <p>Arrives on <strong>{when(x.arrives, s.week)}</strong>{x.arrives > s.week ? `, in ${weeks(x.arrives - s.week)}` : ''}</p>
        {:else if x.state === 'supplier'}<p>Expected there on {when(x.arrives, s.week)}</p>
        {:else if x.state === 'held'}<p>Request the license in Market. Storage is charged every week.</p>{/if}
        <p class="row tight small"><Logo name={x.supplier} size={28} /> {x.supplier}</p>
        <p class="small muted">{MODES[x.mode]} with {x.carrier}. {x.insured ? 'Insured' : 'No insurance'}{x.group ? `, consolidation #${x.group}` : ''}</p>
      </div>
    </article>
  {/each}
  {#each s.cargos as c (c.id)}
    <article class="frame panel ship">
      <Ride mode="air" />
      <div class="stack tight">
        <h3>#{c.id} {c.cargo}</h3>
        <p class="row tight"><Flag country={c.country} /> {country(c.country)}, for {c.client}</p>
        <div><Badge kind={c.late ? 'bad' : 'info'}>{c.late ? `${weeks(c.late)} late` : 'On the way'}</Badge></div>
        <p>Arrives on <strong>{when(c.arrives, s.week)}</strong></p>
      </div>
    </article>
  {/each}
</div>
{#if !s.shipments.length && !s.cargos.length}
  <section class="frame panel row between"><p>Nothing on the way.</p><button class="btn main" onclick={() => (game.section = 'order')}>Place an order</button></section>
{/if}
</div>
</div>

<style>
  .two { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1.05fr); gap: 0.9rem; align-items: start; }
  .map { order: 1; position: sticky; top: 3px; }
  @media (max-width: 80rem) { .two { grid-template-columns: minmax(0, 1fr); } .map { order: 0; position: static; } }
  .ship { display: grid; grid-template-columns: 7rem minmax(0, 1fr); gap: 1rem; }
  progress { appearance: none; width: 100%; height: 0.9rem; border: 2px solid #8f93b8; background: var(--night); }
  progress::-webkit-progress-bar { background: var(--night); }
  progress::-webkit-progress-value { background: #2f8fe0; }
  progress::-moz-progress-bar { background: #2f8fe0; }
</style>
