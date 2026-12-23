<script lang="ts">
  import { lc, weeks, when } from '../lib/format'
  import { game } from '../lib/game.svelte'
  import Badge from '../parts/Badge.svelte'
  import Storage from './Storage.svelte'
  import { ANALYSTS, type Person } from '../lib/people'
  import Icon from '../parts/Icon.svelte'
  import Portrait from '../parts/Portrait.svelte'

  const s = $derived(game.state!)
  const c = $derived(s.costs)
  let salary = $state<number | null>(20000)
  let salesmen = $state(game.state!.team.salesmen)

  function forwarder(f: (typeof s.forwarders)[number]) {
    const text = [
      ...(f.monthly ? [`The contract lasts ${weeks(c.contractWeeks)}: you can't change before that.`] : []),
      ...(s.analyst === 'omega' ? ["Omega's data analyst leaves, and a regular one takes their place."] : []),
      ...(s.warehouse?.rented ? ["You stop using Keller + Müller's warehouse, which has to be empty first."] : []),
      ...(s.analyst === 'km' ? ["Keller + Müller's data analyst leaves, and a regular one takes their place."] : []),
      ...(s.supply ? ['Your supply chain analyst leaves.'] : []),
      ...(s.forwarder.credit === 'on' ? ['You lose the invoice every 8 weeks.'] : []),
    ]
    const act = () => void game.act('forwarder', { key: f.key })
    if (text.length) game.question = { title: `Work with ${f.name}?`, text, yes: `Hire ${f.name}`, act }
    else act()
  }
  function team(kind: 'intersales' | 'manager') {
    const act = () => void game.act('team', { kind, salary })
    const name = kind === 'intersales' ? 'Intersales' : `a manager for ${lc(salary ?? 0)} per month`
    if (s.team.kind === 'partner')
      game.question = { title: 'Buy your partner out?', danger: true, yes: `Pay ${lc(c.buyout)} and hire ${kind === 'intersales' ? 'Intersales' : 'the manager'}`, no: 'Keep your partner', act,
        text: [`It costs ${lc(c.buyout)} now, and your partner never comes back.`, `Then ${name} sells for you.`] }
    else act()
  }
  function analyst(kind: 'regular' | 'omega' | 'km') {
    const pay = lc(kind === 'km' ? c.kmAnalyst : kind === 'omega' ? c.omegaAnalyst : c.analyst)
    game.question = { title: 'Hire a data analyst?', yes: `Hire for ${pay} per month`, act: () => void game.act('analyst', { kind }),
      text: [`${pay} per month, and the first month is paid now.`, "You can't fire them later, or go back to having none."] }
  }
  const buyRoom = () => (game.question = { title: 'Buy a refrigerated room?', yes: `Pay ${lc(c.room)}`, act: () => void game.act('room'),
    text: [`${lc(c.room)} now, plus ${lc(c.energy)} of energy per month. You have ${lc(s.cash)}.`, 'It can break, and a broken room ruins the stock.'] })
  const fire = () => (game.question = { title: 'Fire the supply chain analyst?', yes: 'Fire', danger: true, text: ['A new one starts from zero, without the experience of this one.'], act: () => void game.act('supply', { what: 'fire' }) })
</script>

{#if s.forwarder.credit === 'offered'}
  <section class="paper frame panel row between"><p>Keller + Müller offers to send the invoice every 8 weeks instead of 4. More time to sell before paying, but each invoice is bigger.</p>
    <button class="btn main" disabled={game.busy} onclick={() => game.act('credit')}>Accept 8 weeks</button></section>
{/if}

<section class="frame panel stack tight"><h2>Freight forwarder</h2>
  <p class="muted">They bring your shipments and deal with customs. What is already on the way stays with the old one.{s.forwarder.until ? ` Your contract goes until ${when(s.forwarder.until, s.week)}.` : ''}</p></section>
<div class="cards">
  {#each s.forwarders as f (f.key)}
    <article class={['frame panel stack between', { paper: f.key === s.forwarder.key }]}>
      <div class="meet"><Portrait who={f.key as Person} locked={!f.available} /><div class="stack tight"><div class="row between"><h3>{f.name}</h3>{#if f.key === s.forwarder.key}<Badge kind="good">Yours now</Badge>{/if}</div><p>{f.about}</p></div></div>
      {#if !f.available}<p class="row tight muted"><Icon name="lock" size={14} /> {f.unlock}</p>
      {:else if f.key !== s.forwarder.key}<div><button class="btn" disabled={game.busy || s.forwarder.until !== null} onclick={() => forwarder(f)}>Hire {f.name}</button></div>{/if}
    </article>
  {/each}
</div>

<section class="frame seller"><Portrait who={s.team.kind} /><div class="stack tight"><h2>Who sells for you</h2>
  <p>{s.team.kind === 'partner' ? 'Your partner' : s.team.kind === 'intersales' ? 'Intersales' : `A manager for ${lc(s.team.salary)} per month, with ${s.team.salesmen} salesmen`}: <strong>{lc(s.salesCost)}</strong> per month in total.</p></div></section>
<div class="cards">
  {#if s.team.kind !== 'intersales'}
    <article class="frame panel stack"><div class="meet"><Portrait who="intersales" /><div class="stack tight"><h3>Intersales</h3><p>12,000 LC per month. Sells faster, keeps customers during delays and brings big customers. Takes away half of the difficulty of hard products.</p></div></div>
      <div><button class="btn" disabled={game.busy} onclick={() => team('intersales')}>Hire Intersales</button></div></article>
  {/if}
  <article class="frame panel stack"><div class="meet"><Portrait who="manager" /><div class="stack tight"><h3>{s.team.kind === 'manager' ? 'Another sales manager' : 'Sales manager'}</h3><p>You get what you pay for. Brings big customers, and can have salesmen. With 5 of them, no product is hard to sell.</p></div></div>
    <label class="row tight">LC per month <input type="number" min="5000" max="20000" step="500" bind:value={salary} /></label>
    <div><button class="btn" disabled={game.busy || !salary} onclick={() => team('manager')}>Hire this manager</button></div></article>
  {#if s.team.kind === 'manager'}
    <article class="frame panel stack"><h3>Salesmen</h3><p>2,000 LC to hire each one, then 3,000 LC per month.</p>
      <label class="row tight">How many <input type="number" min="0" max="10" step="1" bind:value={salesmen} /></label>
      <div><button class="btn" disabled={game.busy || salesmen === s.team.salesmen || salesmen == null} onclick={() => game.act('team', { kind: 'salesmen', salesmen })}>Change from {s.team.salesmen} to {salesmen}</button></div></article>
  {/if}
</div>

{#if s.warehouse}<Storage house={s.warehouse} />{/if}

<section class="frame panel"><h2>Analysts and equipment</h2></section>
<div class="cards">
  <article class="frame panel stack"><div class="meet"><Portrait who={ANALYSTS[s.analyst ?? 'regular'].who} /><div class="stack tight"><h3>Data analyst</h3>
    <p>Shows the demand, your share of each market, the dollar and the governments. No company makes an offer for yours without one.</p></div></div>
    {#if s.analyst}<div><Badge kind="good">{s.analyst === 'km' ? "Keller + Müller's, the most precise" : s.analyst === 'omega' ? "Omega's, with forecasts" : 'Hired'}</Badge></div>
    {:else}<div><button class="btn" disabled={game.busy} onclick={() => analyst('regular')}>Hire, {lc(c.analyst)} per month</button></div>{/if}
    {#if s.forwarder.key === 'km' && s.analyst !== 'km' && c.kmAnalyst}<p>Keller + Müller's sees further, knows your share of each product, and studies how much 2 products weigh in their market every year. Leaves if you leave them.</p>
      <div><button class="btn" disabled={game.busy} onclick={() => analyst('km')}>Hire Keller + Müller's, {lc(c.kmAnalyst)} per month</button></div>{/if}
    {#if s.forwarder.key === 'omega' && s.analyst !== 'omega' && !s.locks?.omega_analysts}<p>Omega's also forecasts the demand. Leaves if you leave Omega.</p><div><button class="btn" disabled={game.busy} onclick={() => analyst('omega')}>Hire Omega's, {lc(c.omegaAnalyst)} per month</button></div>{/if}
  </article>
  <article class="frame panel stack"><div class="meet"><Portrait who="supply" locked={!s.supply && (s.forwarder.key !== 'omega' || !!s.locks?.omega_analysts)} mood={s.supply && s.supply.mood !== 'calm' ? 'bad' : 'info'} /><div class="stack tight"><h3>Supply chain analyst</h3><p>Says what, when and how much to import, can place the orders for you, and studies how much 2 products weigh in their market every year.</p></div></div>
    {#if s.supply}<div class="row"><Badge kind="good">{s.supply.senior ? 'Senior' : 'Hired'}</Badge><button class="btn" onclick={() => (game.section = 'market')}>See the advice (Market)</button><button class="btn danger" disabled={game.busy} onclick={fire}>Fire</button></div>
    {:else if s.forwarder.key !== 'omega'}<p class="row tight muted"><Icon name="lock" size={14} /> Only for Omega Trading's clients</p>
    {:else if s.locks?.omega_analysts}<p class="row tight muted"><Icon name="lock" size={14} /> {s.locks.omega_analysts}</p>
    {:else if s.supplyWait !== null}<p class="muted">Another one is available on {when(s.supplyWait, s.week)}.</p>
    {:else}<div><button class="btn" disabled={game.busy} onclick={() => game.act('supply', { what: 'hire' })}>Hire, {lc(c.supply)} per month</button></div>{/if}
  </article>
  <article class="frame panel stack"><h3>Refrigerated room</h3><p>Needed for test kits and frozen food. Their freight costs more.</p>
    {#if !s.room.owned}{#if s.radar.tier === 0}<p class="row tight muted"><Icon name="lock" size={14} /> After the first RADAR upgrade</p>{:else}<div><button class="btn" disabled={game.busy} onclick={buyRoom}>Buy, {lc(c.room)}</button></div>{/if}
    {:else if s.room.repairing}<div><Badge>Technician on the way</Badge></div>
    {:else if s.room.broken}<div class="row"><Badge kind="bad">Broken</Badge><button class="btn main" disabled={game.busy} onclick={() => game.act('repair')}>Call a technician, {lc(c.repair)}</button></div>
    {:else}<div><Badge kind="good">Working</Badge></div>{/if}
  </article>
</div>

<style>
  .cards { grid-template-columns: repeat(auto-fill, minmax(min(100%, 25rem), 1fr)); }
  .meet, .seller { display: grid; grid-template-columns: auto minmax(0, 1fr); gap: 1rem; align-items: start; }
  .seller { align-items: center; padding-right: 1rem; }
  input { width: 7.5rem; }
  .between { align-content: space-between; }
</style>
