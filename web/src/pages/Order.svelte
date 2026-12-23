<script lang="ts">
  import { int, lc, money, monthName, pct, rate, signed, usd, weeks, when } from '../lib/format'
  import { game } from '../lib/game.svelte'
  import { productIcon } from '../lib/icons'
  import type { Mode, Quote } from '../lib/types'
  import Flag from '../parts/Flag.svelte'
  import Icon from '../parts/Icon.svelte'
  import Logo from '../parts/Logo.svelte'
  import Selling from '../parts/Selling.svelte'
  import Tabs from '../parts/Tabs.svelte'
  import Consolidate from './Consolidate.svelte'

  const s = $derived(game.state!)
  const d = game.draft

  // What is chosen, corrected when a choice stops being possible (another country, a closed supplier...)
  const country = $derived(s.countries.find((c) => c.key === d.country && c.available) ?? s.countries.find((c) => c.available)!)
  const products = $derived(s.products.filter((p) => p.origins[country.key] != null))
  const product = $derived(products.find((p) => p.key === d.key) ?? products[0])
  const suppliers = $derived(s.suppliers.filter((x) => x.country === country.key && product && x.prices[product.key] != null))
  const supplier = $derived(suppliers.find((x) => x.id === d.supplier) ?? suppliers[0])
  const modes = $derived(product ? ([
    { key: 'sea', name: 'Maritime', note: weeks(country.sea) },
    ...(country.land ? [{ key: 'land', name: 'Truck', note: `${weeks(country.land)}, the cheapest, robbed more often` }] : []),
    { key: 'air', name: 'Airfreight', note: '1 to 2 weeks, expensive' },
    ...(product.courierMax ? [{ key: 'courier', name: 'FDS courier', note: `1 to 2 weeks, cheap, one tax of ${pct(s.courier.tax)}, off the record` }] : []),
  ] as { key: Mode; name: string; note: string }[]) : [])
  const mode = $derived(modes.some((m) => m.key === d.mode) ? d.mode : 'sea')
  const courier = $derived(mode === 'courier')
  const trick = $derived(!product ? 'none' : courier ? (product.prohibited ? 'disguise' : 'none')
    : (product.declarations.find((x) => x.key === d.trick) ?? product.declarations[0]).key)
  const radarMax = $derived(supplier && s.radar.left !== null ? Math.max(0, Math.floor(s.radar.left / supplier.prices[product.key])) : null)

  const order = $derived(supplier && d.qty ? {
    country: country.key, key: product.key, supplier: supplier.id, qty: Math.floor(d.qty), mode, term: courier ? 'fob' : d.term,
    insured: !courier && d.term === 'fob' && d.insured, trick,
  } : null)

  let quote = $state.raw<Quote | null>(null)
  let problem = $state('')
  let asked = 0
  $effect(() => {
    const [body, id] = [order, ++asked]
    void s                                   // the prices change every week
    if (!body) {
      quote = null
      problem = 'Write how many units you want.'
      return
    }
    const timer = setTimeout(async () => {
      try {
        const answer = await game.request<Quote>('quote', body)
        if (id === asked) [quote, problem] = [answer, '']
      } catch (e) {
        if (id === asked) [quote, problem] = [null, (e as Error).message]
      }
    }, 120)
    return () => clearTimeout(timer)
  })

  const margin = $derived(quote ? quote.market / quote.unit - 1 : 0)
  async function confirm() {
    if (order && (await game.act('order', order))) game.section = 'ships'
  }
</script>

<div class="row between">
  <Tabs label="Kind of order" tabs={[['single', 'One order'], ['group', 'Consolidate several']]} bind:value={d.tab} />
</div>

{#if d.tab === 'group' && s.locks?.consolidation}
  <section class="frame panel stack tight">
    <p class="row tight"><Icon name="lock" size={14} /> Still locked</p>
    <p>Several orders from one country in a single shipment pay up to 35% less freight. To have it from the next run on: {s.locks.consolidation.toLowerCase()}.</p>
  </section>
{:else if d.tab === 'group'}
  <Consolidate />
{:else}
  <div class="order">
    <div class="paper frame panel form">
      <div class="stack">
        <fieldset>
          <legend>Country</legend>
          <div class="countries">
            {#each s.countries as c (c.key)}
              <label class={['pick', { on: c.key === country.key, off: !c.available }]} title={c.available ? '' : `Locked. ${c.unlock}`}>
                <input class="hidden" type="radio" name="country" value={c.key} checked={c.key === country.key} disabled={!c.available} onchange={() => (d.country = c.key)} />
                <Flag country={c.key} /><span>{c.name}</span>{#if !c.available}<Icon name="lock" size={12} /><span class="hidden">locked: {c.unlock}</span>{/if}
              </label>
            {/each}
          </div>
        </fieldset>

        <fieldset>
          <legend>Product</legend>
          <div class="products">
            {#each products as p (p.key)}
              <label class={['pick', { on: p.key === product.key }]}>
                <input class="hidden" type="radio" name="product" value={p.key} checked={p.key === product.key} onchange={() => (d.key = p.key)} />
                <Icon name={productIcon(p.key)} size={28} />
                <span class="grow">{p.name}
                  <span class="small tags">
                    {#if p.prohibited}<b>Prohibited</b>{/if}{#if p.legalUntil}<b>Legal until {when(p.legalUntil, s.week)}</b>{/if}{#if p.needsLicense && p.license !== 'ok'}<b>License: {p.license}</b>{/if}
                    {#if p.cold}<b>Refrigerated</b>{/if}{#if p.shelf}<b>Lasts {p.shelf} weeks</b>{/if}
                  </span></span>
                <span class="small num right">USD {money(p.origins[country.key]!)}<br />sells for {money(p.market)} LC</span>
              </label>
            {:else}<p>Nobody there sells anything you can buy right now.</p>{/each}
          </div>
        </fieldset>
      </div>

      {#if product}
        <div class="stack">
          <fieldset>
            <legend>Supplier</legend>
            <div class="stack tight">
              {#each suppliers as x (x.id)}
                <label class={['pick', { on: x.id === supplier.id }]}>
                  <input class="hidden" type="radio" name="supplier" value={x.id} checked={x.id === supplier.id} onchange={() => (d.supplier = x.id)} />
                  <Logo name={x.name} size={48} />
                  <span class="grow"><strong>{x.name}</strong><span class="small sub">{pct(x.deposit)} deposit · delays {x.delays} · defects {x.defects}
                    {#if x.minimum}· from {usd(x.minimum)}{/if}{#if x.loyalty}· {pct(x.loyalty)} loyalty discount{/if}</span></span>
                  <strong class="num right">USD {rate(x.prices[product.key])}{#if x.moves?.[product.key]}<br /><span class="small {x.moves[product.key] > 0 ? 'bad' : 'good'}" title="Last change">{x.moves[product.key] > 0 ? '▲' : '▼'} {signed(x.moves[product.key])}</span>{/if}</strong>
                </label>
              {/each}
            </div>
            <p class="small note">{#if product.range?.[country.key] && country.review}Prices in {country.name} stay between USD {rate(product.range[country.key][0])} and {rate(product.range[country.key][1])}, and can change on {when(country.review, s.week)}.{:else}Prices in {country.name} never change.{/if}
              {#if s.nextBatch}New suppliers may arrive on {when(s.nextBatch, s.week)}.{/if}</p>
          </fieldset>

          <fieldset>
            <legend><label for="qty">Quantity</label></legend>
            <div class="row tight">
              <input id="qty" type="number" min="1" step="1" inputmode="numeric" bind:value={d.qty} />
              {#if quote && quote.affordable > 0}<button class="btn" title="Goods, freight and taxes, with the cash you have now" onclick={() => (d.qty = quote!.affordable)}>All my cash: {int(quote.affordable)}</button>{/if}
              {#if courier}<button class="btn" onclick={() => (d.qty = product.courierMax)}>Fits in a package: {int(product.courierMax!)}</button>
              {:else if quote?.fits}<button class="btn" title="Counting what is already on the way" onclick={() => (d.qty = quote!.fits!)}>Fits in the warehouse: {int(quote.fits)}</button>{/if}
              {#if !courier && radarMax}<button class="btn" onclick={() => (d.qty = radarMax)}>RADAR limit: {int(radarMax)}</button>{/if}
            </div>
          </fieldset>

          <fieldset>
            <legend>Freight</legend>
            {#each modes as m (m.key)}
              <label class="line"><input type="radio" name="mode" value={m.key} checked={m.key === mode} onchange={() => (d.mode = m.key)} />
                <span class="ride"><Icon name={m.key} size={38} /></span>
                <span><strong>{m.name}</strong> <span class="small muted">{m.note}</span></span></label>
            {/each}
            {#if courier}
              <p class="small note">You hire FDS directly. Officially it has nothing to do with your company: no RADAR, no insurance. {usd(s.courier.left)} of products left
                for these {s.courier.weeks} weeks, and one package has up to {s.courier.kg} kg and {s.courier.liters} liters.</p>
            {/if}
          </fieldset>

          {#if !courier}
            <fieldset>
              <legend>Term</legend>
              <label class="line"><input type="radio" name="term" value="fob" bind:group={d.term} /> <span><strong>FOB</strong> <span class="small muted">you arrange the freight, with {s.forwarder.name}</span></span></label>
              {#if d.term === 'fob'}<label class="line inner"><input type="checkbox" bind:checked={d.insured} /> <span>Insurance, 1.5% of the products</span></label>{/if}
              <label class="line"><input type="radio" name="term" value="cif" bind:group={d.term} /> <span><strong>CIF</strong> <span class="small muted">the supplier arranges freight and insurance, more expensive</span></span></label>
            </fieldset>

            {#if product.declarations.length > 1}
              <details open={product.prohibited || trick !== 'none'}>
                <summary>The papers: {product.declarations.find((x) => x.key === trick)!.label}</summary>
                {#each product.declarations as x (x.key)}
                  <label class="line"><input type="radio" name="trick" value={x.key} checked={x.key === trick} onchange={() => (d.trick = x.key)} />
                    <span><strong>{x.label}</strong> <span class="small muted">{x.note}</span></span></label>
                {/each}
              </details>
            {/if}
          {/if}
        </div>
      {/if}
    </div>

    {#if product}
      <aside class="stack" aria-label="Cost of the order">
        <section class="frame panel stack cost">
          <h3>Will it make money?</h3>
          {#if quote}
            <div class="versus">
              <div><span class="small muted">Costs you</span><strong class="num">{money(quote.unit)}</strong></div>
              <div><span class="small muted">Sells for</span><strong class="num">{money(quote.market)}</strong></div>
            </div>
            <p class="row tight {margin > 0 ? 'good' : 'bad'}"><Icon name={margin > 0 ? 'good' : 'bad'} size={16} /> <strong>{signed(margin)}</strong> over the cost, in LC per unit</p>
            <dl class="lines">
              <div><dt>Goods</dt><dd>{lc(quote.goods)}</dd></div>
              {#if quote.monthly}<div><dt>Freight and taxes, about<br /><span class="small muted">on the next invoice</span></dt><dd>{lc(quote.services)}</dd></div>
              {:else}<div><dt>Freight{order?.insured ? ' and insurance' : ''}</dt><dd>{lc(quote.freight!)}</dd></div><div><dt>Taxes</dt><dd>{lc(quote.taxes!)}</dd></div>{/if}
              <div class="total"><dt>Total</dt><dd>{lc(quote.total)}</dd></div>
              <div><dt>Deposit, now</dt><dd>{lc(quote.deposit)}</dd></div>
              <div><dt>On arrival, about</dt><dd>{lc(quote.total - quote.deposit)}</dd></div>
              {#if quote.volume !== undefined}<div><dt>Space it takes</dt><dd>{quote.volume < 10 ? quote.volume.toFixed(1) : int(quote.volume)} of {int(Math.max(0, quote.free!))} m³ free</dd></div>{/if}
              {#if quote.committed > 0}<div><dt>Others on the way</dt><dd>{lc(quote.committed)}</dd></div>{/if}
            </dl>
            <p class="small muted">The rest is paid at that day's dollar and freight.</p>
            {#if quote.refused}<p class="warn bad"><Icon name="bad" size={16} /> {quote.refused}</p>
            {:else}{#each quote.warnings as w (w)}<p class="warn"><Icon name="bad" size={16} /> {w}</p>{/each}{/if}
          {:else}<p class="muted">{problem || 'Counting…'}</p>{/if}
          <button class="btn {quote?.warnings.length ? 'danger' : 'main'}" disabled={!quote || !!quote.refused || game.busy || !!s.over} onclick={confirm}>
            {quote?.warnings.length && !quote.refused ? 'Order anyway' : 'Confirm order'}</button>
        </section>

        <section class="frame panel stack tight">
          <div class="row"><Icon name={productIcon(product.key)} size={36} /><h3>{product.name}</h3></div>
          <dl class="lines">
            <div><dt>In stock</dt><dd>{int(product.qty)}</dd></div>
            {#if product.port}<div><dt>At the port, no space</dt><dd>{int(product.port)}</dd></div>{/if}
            <div><dt>Sold last week</dt><dd>{int(product.sold)}</dd></div>
            {#if product.demand !== undefined}
              <div><dt>Demand per week</dt><dd>{int(product.demand)}{#if product.trend} ({signed(product.trend)}){/if}</dd></div>
              {#if product.share !== undefined}<div><dt>Your share</dt><dd>{pct(product.share)}</dd></div>{/if}
            {/if}
            {#if product.bestMonth}<div><dt>Best month</dt><dd>{monthName(product.bestMonth)}</dd></div>{/if}
          </dl>
          <p><Selling {product} /></p>
          {#if !s.analyst}<p class="small muted">A data analyst would show the demand (Company).</p>{/if}
        </section>
      </aside>
    {/if}
  </div>
{/if}

<style>
  .note { margin-top: 0.4rem; }
  .order { display: grid; grid-template-columns: minmax(0, 1fr) 19rem; gap: 0.9rem; align-items: start; }
  .form { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 21rem), 1fr)); gap: 1.2rem; }
  fieldset { min-width: 0; margin: 0; padding: 0; border: 0; }
  legend, summary { padding: 0 0 0.35rem; font: 400 1.55rem/1 var(--title); }
  summary { cursor: pointer; font-size: 1.35rem; }
  .countries { display: grid; grid-template-columns: repeat(auto-fill, minmax(8.6rem, 1fr)); gap: 0.5rem; }
  .products { display: grid; gap: 0.45rem; max-height: 21rem; overflow-y: auto; padding: 3px; }
  .pick { position: relative; display: flex; align-items: center; gap: 0.6rem; min-height: 2.5rem; padding: 0.35rem 0.6rem; background: #fffaf0; box-shadow: 0 0 0 2px #8c736d; cursor: pointer; line-height: 1.2; }
  .pick { transition: transform 0.08s; }
  .pick:not(.off):hover { background: #fff1d2; transform: translate(3px, -2px); }
  .pick:not(.off):active { transform: translate(0, 1px); }
  .pick.on { background: var(--gold); box-shadow: 0 0 0 3px var(--ink); --text-2: var(--ink); }
  .pick.off { background: #d8c7a8; cursor: not-allowed; }
  .pick:has(:focus-visible) { outline: 3px solid #1c5c9c; outline-offset: 3px; }
  .grow { flex: 1; }
  .right { text-align: right; }
  .sub { display: block; }
  .tags { display: block; }
  .tags b { font-weight: 600; margin-right: 0.5rem; color: var(--bad); }
  .pick.on .tags b { color: var(--ink); }
  .line { display: flex; align-items: center; gap: 0.6rem; min-height: 2.3rem; cursor: pointer; line-height: 1.2; }
  .ride { display: grid; place-items: center; width: 48px; height: 30px; background: #2f4d86; }
  .inner { margin-left: 1.8rem; }
  .note { padding: 0.5rem 0.7rem; background: var(--paper-2); }
  #qty { width: 8rem; font-size: 1.4rem; font-weight: 600; }
  .versus { display: grid; grid-template-columns: 1fr 1fr; gap: 0.6rem; }
  .versus div { display: grid; padding: 0.4rem 0.7rem; background: var(--night-2); }
  .versus strong { font: 400 2.2rem/1 var(--title); }
  .total { padding: 0.3rem 0; border-block: 2px solid var(--night-3); font-weight: 600; font-size: 1.15rem; }
  .cost .btn { min-height: 3rem; font-size: 1.6rem; }
  .warn { display: grid; grid-template-columns: auto 1fr; gap: 0.6rem; padding: 0.5rem 0.6rem; background: #4a1a26; color: #ffe1dc; line-height: 1.25; }
  @media (max-width: 80rem) { .form { grid-template-columns: minmax(0, 1fr); } }
  @media (max-width: 48rem) { .order { grid-template-columns: minmax(0, 1fr); } }
</style>
