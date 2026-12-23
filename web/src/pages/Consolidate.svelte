<script lang="ts">
  import { lc, rate, usd, weeks } from '../lib/format'
  import { game } from '../lib/game.svelte'
  import type { GroupQuote } from '../lib/types'
  import Logo from '../parts/Logo.svelte'
  import Icon from '../parts/Icon.svelte'

  interface Row { id: number; key: string; supplier: string; qty: number | null; trick: string }

  const s = $derived(game.state!)
  let country = $state('us')
  let insured = $state(true)
  let ids = 2
  let rows = $state<Row[]>([{ id: 1, key: '', supplier: '', qty: 100, trick: '' }, { id: 2, key: '', supplier: '', qty: 100, trick: '' }])

  const products = $derived(s.products.filter((p) => p.origins[country] != null))
  const filled = $derived(rows.map((r, i) => {
    const product = products.find((p) => p.key === r.key) ?? products[i % Math.max(1, products.length)]
    const suppliers = product ? s.suppliers.filter((x) => x.country === country && x.prices[product.key] != null) : []
    const supplier = suppliers.find((x) => x.id === r.supplier) ?? suppliers[0]
    const trick = product?.declarations.find((x) => x.key === r.trick) ?? product?.declarations[0]
    return { row: r, product, suppliers, supplier, trick }
  }))
  const orders = $derived(filled.every((f) => f.supplier && f.row.qty)
    ? filled.map((f) => ({ country, key: f.product.key, supplier: f.supplier.id, qty: Math.floor(f.row.qty!), trick: f.trick!.key, insured })) : null)
  const goods = $derived(filled.reduce((sum, f) => sum + (f.supplier ? f.supplier.prices[f.product.key] * (f.row.qty ?? 0) : 0), 0))

  let quote = $state.raw<GroupQuote | null>(null)
  let problem = $state('')
  let asked = 0
  $effect(() => {
    const [body, id] = [orders, ++asked]
    void s
    if (!body) {
      quote = null
      problem = 'Fill in every order.'
      return
    }
    const timer = setTimeout(async () => {
      try {
        const answer = await game.request<GroupQuote>('groupQuote', { orders: body })
        if (id === asked) [quote, problem] = [answer, '']
      } catch (e) {
        if (id === asked) [quote, problem] = [null, (e as Error).message]
      }
    }, 150)
    return () => clearTimeout(timer)
  })

  async function confirm() {
    if (orders && (await game.act('consolidate', { orders }))) game.section = 'ships'
  }
</script>

<div class="paper frame panel stack">
  <p>Several maritime orders from the same country in one shipment pay less freight: 25% less with 2 orders, 35% with 3 or more. They wait for each other
    in the warehouse, up to {weeks(s.costs.groupWeeks)}, and clear customs together: one problem holds everything.</p>
  <div class="row">
    <label class="row tight">Country <select bind:value={country}>{#each s.countries.filter((c) => c.available) as c (c.key)}<option value={c.key}>{c.name}</option>{/each}</select></label>
    <label class="row tight"><input type="checkbox" bind:checked={insured} /> Insurance</label>
  </div>
  {#each filled as f, i (f.row.id)}
    <fieldset class="row">
      <legend>Order {i + 1}</legend>
      {#if f.product && f.supplier}
        <label>Product<select value={f.product.key} onchange={(e) => (f.row.key = e.currentTarget.value)}>{#each products as p (p.key)}<option value={p.key}>{p.name}</option>{/each}</select></label>
        <Logo name={f.supplier.name} size={44} />
        <label>Supplier<select value={f.supplier.id} onchange={(e) => (f.row.supplier = e.currentTarget.value)}>
          {#each f.suppliers as x (x.id)}<option value={x.id}>{x.name}, USD {rate(x.prices[f.product.key])}{x.minimum ? `, from ${usd(x.minimum)}` : ''}</option>{/each}</select></label>
        <label>Quantity<input type="number" min="1" step="1" inputmode="numeric" bind:value={f.row.qty} /></label>
        {#if f.product.declarations.length > 1}
          <label>Papers<select value={f.trick!.key} onchange={(e) => (f.row.trick = e.currentTarget.value)}>{#each f.product.declarations as x (x.key)}<option value={x.key}>{x.label}</option>{/each}</select></label>
        {/if}
        {#if rows.length > 2}<button class="btn" aria-label="Remove order {i + 1}" onclick={() => (rows = rows.filter((r) => r !== f.row))}><Icon name="close" size={12} /></button>{/if}
      {:else}<p>Nobody there sells anything you can buy right now.</p>{/if}
    </fieldset>
  {/each}
  {#if rows.length < s.costs.groupMax}
    <div><button class="btn" onclick={() => rows.push({ id: ++ids, key: '', supplier: '', qty: 100, trick: '' })}>Add another order</button></div>
  {/if}
</div>
<section class="frame panel stack">
  {#if quote}
    <dl class="lines">
      <div><dt>Goods</dt><dd>{usd(goods)}</dd></div>
      <div><dt>Freight together</dt><dd class="good">{lc(quote.freight)}</dd></div>
      <div><dt>Freight one by one</dt><dd>{lc(quote.full)}</dd></div>
      {#if !quote.refused}<div><dt>Deposits, now</dt><dd>{lc(quote.deposit)}</dd></div>{/if}
    </dl>
    {#if quote.refused}<p class="row tight bad"><Icon name="bad" size={16} /> {quote.refused}</p>
    {:else}{#each quote.warnings as w (w)}<p class="row tight bad"><Icon name="bad" size={16} /> {w}</p>{/each}{/if}
  {:else}<p class="muted">{problem || 'Counting…'}</p>{/if}
  <div><button class="btn {quote?.warnings.length ? 'danger' : 'main'}" disabled={!quote || !!quote.refused || game.busy} onclick={confirm}>
    {quote?.warnings.length && !quote.refused ? 'Consolidate anyway' : `Consolidate ${rows.length} orders`}</button></div>
</section>

<style>
  fieldset { margin: 0; padding: 0.5rem 0.8rem 0.8rem; border: 2px solid #8c736d; align-items: end; }
  legend { font: 400 1.35rem var(--title); padding: 0 0.4rem; }
  fieldset label { display: grid; gap: 0.15rem; font-size: 0.95rem; min-width: 0; }
  fieldset select { max-width: 100%; width: 15rem; }
  fieldset input { width: 7rem; }
  .lines { max-width: 26rem; }
</style>
