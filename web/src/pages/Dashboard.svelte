<script lang="ts">
  import { lc, pct, rate, signed, usd, weeks, when } from '../lib/format'
  import { game } from '../lib/game.svelte'
  import Badge from '../parts/Badge.svelte'
  import Logo from '../parts/Logo.svelte'
  import Icon from '../parts/Icon.svelte'
  import DollarChart from '../parts/DollarChart.svelte'

  const s = $derived(game.state!)
  const w = $derived(s.wallet)
  let amount = $state<number | null>(1000)
  const most = $derived(Math.max(0, Math.floor(s.cash / w.buy)))
  const result = $derived((w.sell - w.cost) * (amount ?? 0))
  const cheaper = $derived.by(() => {
    const year = s.dollar?.slice(-52) ?? []
    return year.filter((x) => x < s.usd).length / Math.max(1, year.length)
  })
  const d = $derived(s.dashboard)
  const home = $derived(s.dashboard?.governments.find((g) => g.key === 'home'))
</script>

<div class="two">
  <section class="frame panel stack">
    <h2>The dollar</h2>
    {#if s.dollar}
      <DollarChart data={s.dollar} week={s.week} />
      <p>It was cheaper than now in {pct(cheaper)} of the last {weeks(Math.min(52, s.dollar.length))}. Your president is {home?.side} wing: the dollar tends to {home?.side === 'left' ? 'rise' : 'fall'}.</p>
    {:else}
      <p>1 USD costs <strong>{rate(s.usd)} LC</strong> today.</p>
      <p class="muted">A data analyst would show how it is moving, the governments, their taxes and the laws in force.</p>
      <div><button class="btn" onclick={() => (game.section = 'company')}>See the analysts</button></div>
    {/if}
  </section>

  <section class="paper frame panel stack">
    <h3>Dollar wallet</h3>
    {#if s.locks?.wallet}
      <p class="row tight"><Icon name="lock" size={14} /> Still locked</p>
      <p>Buy dollars when they are cheap, and pay your suppliers with them later. To have it from the next run on: {s.locks.wallet.toLowerCase()}.</p>
    {:else}
    <p class="big num">{usd(w.usd)}</p>
    {#if w.usd >= 1}<p>Bought at {rate(w.cost)} LC each.</p>{/if}
    {#if w.pays !== undefined}
      <button class="switch" role="switch" aria-checked={w.pays} disabled={game.busy} onclick={() => game.act('wallet', { pays: !w.pays })}>
        <span class="track"><span class="knob"></span></span><strong>Pay with my dollars</strong></button>
    {/if}
    <p class="small muted">{w.pays === false ? 'Your dollars are kept. Suppliers and freight are paid in LC, at the price of the day.' : 'Suppliers and freight are paid with your dollars first, and in LC when they run out.'} Taxes, salaries and monthly invoices are always in LC.</p>
    <label class="row tight">USD <input type="number" min="1" step="1" inputmode="numeric" bind:value={amount} /></label>
    <div class="row">
      <button class="btn main" disabled={game.busy || !amount} onclick={() => game.act('dollars', { buy: true, usd: amount })}>Buy for {lc((amount ?? 0) * w.buy)}</button>
      <button class="btn" disabled={game.busy || !amount || w.usd <= 0} onclick={() => game.act('dollars', { buy: false, usd: amount })}>Sell for {lc((amount ?? 0) * w.sell)}</button>
    </div>
    <p class="small">You buy at {rate(w.buy)} (up to {usd(most)}) and sell at {rate(w.sell)}, after {pct(w.iof)} of IOF.
      {#if w.usd >= 1 && amount}Selling now would be a <strong class={result >= 0 ? 'good' : 'bad'}>{result >= 0 ? 'profit' : 'loss'} of {lc(Math.abs(result))}</strong>.{/if}</p>
    {/if}
  </section>
</div>

{#if d}
  <section class="frame panel stack">
    <h3>Governments</h3>
    <p class="muted">{s.election.left !== null ? `Elections in ${weeks(s.election.left)}. Only laws that help the trade pass until then.` : `Next election period: ${when(s.election.next, s.week)}, ${weeks(s.election.length)} long.`}
      Tense relations: prices 5% higher, more delays, more yellow and red channel.</p>
    <div class="scroll"><table>
      <thead><tr><th>Country</th><th>President</th><th>Relations</th>{#if s.election.left !== null}<th>Polls</th>{/if}<th>Extra taxes on what you buy from there</th></tr></thead>
      <tbody>{#each d.governments as g (g.key)}
        <tr><td><strong>{g.name}</strong></td><td>{g.side} wing</td><td>{#if g.key === 'home'}<span class="muted">-</span>{:else if g.tense}<Badge kind="bad">Tense</Badge>{:else}<Badge kind="good">Good</Badge>{/if}</td>
          {#if s.election.left !== null}<td>{g.right === null ? '-' : `${g.right >= 0.5 ? 'right' : 'left'} ${pct(Math.max(g.right, 1 - g.right))}`}</td>{/if}
          <td>{#if g.taxes.length}{g.taxes.slice(0, 3).map((t) => `${t.name} ${signed(t.rate)}`).join(', ')}{g.key === 'home' ? ' (on all imports)' : ''}
            {#if g.taxes.length > 3}<details><summary>{g.taxes.length - 3} more</summary>{g.taxes.slice(3).map((t) => `${t.name} ${signed(t.rate)}`).join(', ')}</details>{/if}{:else}<span class="muted">none</span>{/if}</td></tr>{/each}</tbody>
    </table></div>
    <p class="muted">No elections: {d.noElections.join(', ')}.</p>
  </section>
  {#if d.laws.length || d.closed.length}
    <div class="cards">
      {#if d.laws.length}<section class="frame panel stack tight"><h3>Laws in force</h3><ul>{#each d.laws as l, i (i)}<li>{l.name}: import duty {signed(l.rate)} until {when(l.until, s.week)}</li>{/each}</ul></section>{/if}
      {#if d.closed.length}<section class="frame panel stack tight"><h3>Suppliers out of business</h3><ul>{#each d.closed as c (c.name)}<li class="row tight"><Logo name={c.name} size={24} /> {c.name}, until about {when(c.until, s.week)}</li>{/each}</ul></section>{/if}
    </div>
  {/if}
{/if}

<style>
  .two { display: grid; grid-template-columns: minmax(0, 1fr) 21rem; gap: 0.9rem; align-items: start; }
  .big { font: 400 2.4rem/1 var(--title); }
  input { width: 9rem; }
  .switch { display: flex; align-items: center; gap: 0.7rem; min-height: 2.75rem; padding: 0; border: 0; background: none; color: inherit; font: inherit; text-align: left; cursor: pointer; }
  .track { position: relative; flex: none; width: 3.5rem; height: 1.8rem; background: #8d93a8; border: 3px solid var(--night); transition: background 0.15s steps(3); }
  .knob { position: absolute; inset: 2px auto 2px 2px; width: 1.2rem; background: var(--paper); box-shadow: inset -3px -3px 0 rgb(0 0 0 / 0.2); transition: left 0.15s steps(4); }
  .switch[aria-checked='true'] .track { background: var(--good); }
  .switch[aria-checked='true'] .knob { left: calc(100% - 1.2rem - 2px); }
  summary { cursor: pointer; }
  @media (max-width: 60rem) { .two { grid-template-columns: minmax(0, 1fr); } }
</style>
