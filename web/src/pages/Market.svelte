<script lang="ts">
  import { int, lc, money, monthName, monthOf, pct, signed, weeks, when } from '../lib/format'
  import { game } from '../lib/game.svelte'
  import { productIcon } from '../lib/icons'
  import type { Product } from '../lib/types'
  import Badge from '../parts/Badge.svelte'
  import Flag from '../parts/Flag.svelte'
  import Logo from '../parts/Logo.svelte'
  import Icon from '../parts/Icon.svelte'
  import Portrait from '../parts/Portrait.svelte'
  import Tabs from '../parts/Tabs.svelte'
  import Analyst from './Analyst.svelte'
  import Selling from '../parts/Selling.svelte'
  import Sales from './Sales.svelte'
  import Share from './Share.svelte'

  const s = $derived(game.state!)
  let tab = $state<'mine' | 'share' | 'sales' | 'catalog' | 'advice'>(game.state!.products.some((p) => p.mine) ? 'mine' : 'catalog')
  let search = $state('')
  let chosen = $state('')
  const mine = $derived(s.products.filter((p) => p.mine))
  const found = $derived(s.products.filter((p) => p.name.toLowerCase().includes(search.trim().toLowerCase())))
  const country = $derived((key: string) => s.countries.find((c) => c.key === key)!)
  let auto = $state(1)

  function setPrice(e: SubmitEvent, p: Product) {
    e.preventDefault()
    const price = Number(new FormData(e.currentTarget as HTMLFormElement).get('price'))
    void game.act('price', { key: p.key, price })
  }
</script>

{#snippet license(p: Product)}
  {#if p.license === 'missing'}
    <button class="btn" disabled={game.busy} onclick={() => game.act('license', { key: p.key })}>Request license, {lc(s.costs.license)}</button>
  {:else if p.license === 'prohibited'}<Badge kind="bad">Prohibited</Badge>
  {:else if p.legalUntil}<Badge kind="good">Legal until {when(p.legalUntil, s.week)}</Badge>
  {:else if p.license === 'ok'}<Badge kind="good">License ok</Badge>
  {:else if p.license === 'not needed'}<span class="muted">not needed</span>
  {:else}<Badge>{p.license}</Badge>{/if}
{/snippet}

{#if s.talk}<Analyst onshow={(key) => { chosen = key; tab = 'sales' }} />{/if}
<Tabs label="Market" tabs={[['mine', 'Your products'], ...(s.categories ? [['share', 'Market share'] as ['share', string]] : []), ...(s.sales ? [['sales', 'Sales graphs'] as ['sales', string]] : []), ['catalog', 'What you can import'], ...(s.supply ? [['advice', "Analyst's advice"] as ['advice', string]] : [])]} bind:value={tab} />

{#if s.police}
  <section class="frame panel row"><Icon name="bad" size={20} />
    <p>Prohibited products: <strong>{pct(s.police.share)}</strong> of their markets, added up. {s.police.raids >= 2 ? 'The police will arrest you' : 'The police comes'} at {pct(s.police.limit)}. Raids so far: {s.police.raids}.</p></section>
{/if}
{#each s.oxidized.slice(0, 1) as lot (lot.name)}
  <section class="paper frame panel stack">
    <h3>{int(lot.qty)} oxidized {lot.name}</h3>
    <p>If you sell them anyway, the demand for your product only falls from now on. {lot.insured ? 'They are insured.' : 'They have no insurance.'}</p>
    <div class="row"><button class="btn" disabled={game.busy} onclick={() => game.act('oxidized', { sell: false })}>Throw them away</button>
      <button class="btn danger" disabled={game.busy} onclick={() => game.act('oxidized', { sell: true })}>Sell them anyway</button></div>
  </section>
{/each}

{#if tab === 'mine'}
  {#if mine.length}
    <div class="frame panel scroll">
      <table>
        <thead><tr><th>Product</th><th class="n">Stock</th><th class="n">Cost</th><th>Your price</th><th class="n">Market</th><th class="n">Sold/week</th><th>License</th>
          {#if s.analyst}{#if mine[0].share !== undefined}<th class="n">Share</th>{/if}<th class="n">Demand/week</th><th class="n">Trend</th>{/if}{#if s.analyst === 'omega' || s.analyst === 'km'}<th class="n">In {s.analyst === 'km' ? 12 : 8} weeks</th>{/if}</tr></thead>
        <tbody>
          {#each mine as p (p.key)}
            <tr>
              <td><span class="row tight name"><Icon name={productIcon(p.key)} size={28} /><span>{p.name}
                <br /><span class="small"><Selling product={p} /></span>
                {#if p.port}<br /><span class="small bad">{int(p.port)} waiting at the port, no space</span>{/if}
                {#if p.sellBy}<br /><span class="small muted">sell by {when(p.sellBy, s.week)}</span>{/if}
                {#if p.trust < 1}<br /><span class="small bad">customer trust {pct(p.trust)}, falling</span>{/if}
                {#if p.factory}<br /><span class="small bad">{p.factory.open ? `factory sells for ${money(p.factory.price!)}, took ${pct(p.factory.taken)} of your sales` : `a factory opens on ${when(p.factory.opens, s.week)}`}</span>{/if}</span></span></td>
              <td class="n">{int(p.qty)}</td><td class="n">{p.cost ? money(p.cost) : '-'}</td>
              <td>{#key p.price}<form class="row tight price" onsubmit={(e) => setPrice(e, p)}>
                <input name="price" type="number" min="0.01" step="0.01" required value={Math.round(p.price * 100) / 100} aria-label="Price of {p.name} in LC" /><button class="btn" disabled={game.busy}>Set</button></form>{/key}
                {#if p.cost}<span class="small {p.price > p.cost ? 'good' : 'bad'}">{signed(p.price / p.cost - 1)} over the cost</span>{/if}
                {#if p.usual && p.price > p.usual * 1.005}<br /><span class="small {p.extra ? 'bad' : 'muted'}">{pct(p.price / p.usual)} of the usual price</span>{/if}</td>
              <td class="n">{money(p.market)}</td><td class="n">{int(p.sold)}</td><td>{@render license(p)}</td>
              {#if s.analyst}{#if p.share !== undefined}<td class="n">{pct(p.share)}</td>{/if}<td class="n">{int(p.demand!)}</td><td class="n">{p.trend == null ? '-' : signed(p.trend)}</td>{/if}
              {#if s.analyst === 'omega' || s.analyst === 'km'}<td class="n">{p.forecast == null ? '-' : int(p.forecast)}</td>{/if}
            </tr>
          {/each}
        </tbody>
      </table>
    </div>
    {#if s.pricing}<p class="frame panel">Set any price you want: cheaper sells faster. {s.team.kind === 'partner' ? 'Your partner' : s.team.kind === 'intersales' ? 'Intersales' : 'Your sales manager'} finds it harder to sell above {pct(s.pricing.start)} of the usual price, and at {pct(s.pricing.stop)} nobody buys.</p>{/if}
    <p class="frame panel">Sales in the last year: <strong>{lc(s.yearSales)}</strong>. It is {monthOf(s.week)}. Selling costs you {lc(s.salesCost)} per month.
      {#if !s.analyst}A data analyst would show the demand, your share of each market and graphs of your sales (Company).{/if}</p>
  {:else}
    <div class="frame panel stack"><h3>You don't sell anything yet</h3><p>Look at what you can import, and place your first order.</p>
      <div><button class="btn main" onclick={() => (tab = 'catalog')}>See what you can import</button></div></div>
  {/if}
{:else if tab === 'share' && s.categories}
  <Share />
{:else if tab === 'sales' && s.sales}
  <Sales bind:chosen />
{:else if tab === 'catalog'}
  <label class="frame panel row">Find a product <input type="search" bind:value={search} /></label>
  <div class="cards">
    {#each found as p (p.key)}
      <article class="frame panel stack tight">
        <div class="row nowrap"><Icon name={productIcon(p.key)} size={36} /><div><h3>{p.name}</h3><p class="small muted">sells for <strong class="num">{money(p.market)} LC</strong></p></div></div>
        <p class="small muted">
          {[p.bestMonth ? `sells best in ${monthName(p.bestMonth)}` : '', p.cold ? 'refrigerated' : '', p.shelf ? `must be sold within ${weeks(p.shelf)} of the order` : '', p.courierMax ? 'fits in a courier' : ''].filter(Boolean).join(' · ')}</p>
        <div class="row tight">
          {#each Object.entries(p.origins) as [c, fob] (c)}
            {#if fob !== null}
              <button class="btn origin" onclick={() => game.orderFrom(c, p.key)}><Flag country={c} /><span class="hidden">Order from {country(c).name}</span> USD {money(fob)}</button>
            {:else}<span class="row tight small muted"><Flag country={c} />{country(c).name}: {country(c).available ? 'nobody sells it now' : 'locked'}</span>{/if}
          {/each}
        </div>
        <p class="small"><Selling product={p} /></p>
        {#if p.license !== 'not needed'}<div>{@render license(p)}</div>{/if}
      </article>
    {:else}<p class="frame panel">No product with that name.</p>{/each}
  </div>
{:else if s.supply}
  <section class="frame person">
    <Portrait who="supply" mood={s.supply.back === null && s.supply.mood !== 'calm' ? 'bad' : 'info'} locked={s.supply.back !== null} />
    <div class="stack">
    <div class="row between"><h3>{s.supply.senior ? 'Senior supply chain analyst' : 'Supply chain analyst'}</h3>
      {#if s.supply.back !== null}<Badge>Resting until {when(s.supply.back, s.week)}</Badge>{:else}<Badge kind={s.supply.mood === 'calm' ? 'good' : 'bad'}>{s.supply.mood}</Badge>{/if}</div>
    {#if s.supply.back === null}
      <div class="row">
        <label class="row tight">Let the analyst order for you, for <select bind:value={auto}>{#each Array.from({ length: 10 }, (_, i) => i + 1) as n (n)}<option value={n}>{weeks(n)}</option>{/each}</select></label>
        <button class="btn main" disabled={game.busy} onclick={() => game.act('auto', { weeks: auto })}>Start</button>
        <button class="btn" disabled={game.busy} onclick={() => game.act('supply', { what: 'rest' })}>Give paid rest</button>
      </div>
      <p class="small muted">The predictions aren't perfect, and problems make the analyst impulsive. Too much stress, and they quit. It stops when something is yours to decide.</p>
    {/if}
    </div>
  </section>
  {#if s.insights?.advice.length}
    <div class="frame panel scroll"><table>
      <thead><tr><th>Product</th><th>Class</th><th class="n">Sold/week</th><th class="n">Stock</th><th class="n">Coming</th><th class="n">Safe stock</th><th class="n">Order at</th><th>What to do</th></tr></thead>
      <tbody>{#each s.insights.advice as a (a.key)}
        <tr><td>{a.name}</td><td>{a.abc}</td><td class="n">{int(a.week)}</td><td class="n">{int(a.stock)}</td><td class="n">{int(a.coming)}</td><td class="n">{int(a.safety)}</td><td class="n">{int(a.point)}</td>
          <td>{#if a.doomed}Don't import more, the new factory is cheaper{:else if a.wait === null}No sales lately, don't import more{:else if a.wait}Order in about {weeks(a.wait)}
            {:else}<button class="btn main" onclick={() => game.orderFrom(a.country, a.key, a.supplier, a.qty)}>Order {int(a.qty)} now</button> <span class="row tight small muted"><Logo name={a.supplierName} size={24} /> {a.supplierName}, about {money(a.unit)} LC each</span>{/if}
            {#if a.license}<span class="small bad">needs a license</span>{/if}</td></tr>{/each}</tbody></table></div>
  {/if}
  {#if s.insights?.ideas.length}
    <h3 class="frame panel">Products worth a look</h3>
    <div class="cards">{#each s.insights.ideas as i (i.key)}
      <article class="frame panel stack tight"><div class="row nowrap"><Icon name={productIcon(i.key)} size={32} /><h3>{i.name}</h3></div>
        <p>About {money(i.unit)} LC landed, {pct(i.margin)} margin. {i.license ? 'Needs a license. ' : ''}{i.perishable ? 'Perishable.' : ''}</p>
        <div><button class="btn" onclick={() => game.orderFrom(i.country, i.key, i.supplier)}><Logo name={i.supplierName} size={24} /> <Flag country={i.country} /> {i.supplierName}</button></div></article>{/each}</div>
  {/if}
{/if}

<style>
  .person { display: grid; grid-template-columns: auto minmax(0, 1fr); gap: 1rem; padding-right: 1rem; }
  .person > .stack { padding: 0.8rem 0; }
  .nowrap { flex-wrap: nowrap; }
  .name { flex-wrap: nowrap; min-width: 11rem; }
  .price { flex-wrap: nowrap; }
  .price input { width: 6.5rem; }
  .origin { font-family: var(--body); }
</style>
