<script lang="ts">
  import { int, usd, when } from '../lib/format'
  import { game } from '../lib/game.svelte'
  import Badge from '../parts/Badge.svelte'
  import Icon from '../parts/Icon.svelte'

  const s = $derived(game.state!)
  const r = $derived(s.radar)
</script>

<section class="frame panel stack">
  <h2>RADAR</h2>
  <p>It is how much you can import every 26 weeks. The upgrades are automatic, and free.</p>
  {#if r.limit !== null && r.left !== null}
    <div class="meter" role="img" aria-label="{usd(r.limit - r.left)} used of {usd(r.limit)}"><span style:width="{Math.min(100, ((r.limit - r.left) / r.limit) * 100)}%"></span></div>
    <p><strong>{usd(r.left)}</strong> left of {usd(r.limit)}</p>
    {#if r.back.length}<p class="muted">It comes back 26 weeks after each order: {r.back.slice(0, 4).map(([w, x]) => `${usd(x)} on ${when(w, s.week)}`).join(', ')}.</p>{/if}
  {/if}
  <p>You received <strong>{int(r.received)}</strong> shipments and traded <strong>{usd(r.traded)}</strong> in total{r.coming ? `, with ${usd(r.coming)} more on the way` : ''}.</p>
</section>

<section class="frame panel scroll">
  <table>
    <thead><tr><th>Limit</th><th class="n">Shipments</th><th class="n">Traded</th><th>Status</th></tr></thead>
    <tbody>
      {#each r.tiers as t, i (i)}
        <tr><td><strong>{t.limit === null ? 'Unlimited' : usd(t.limit)}</strong></td><td class="n">{int(t.shipments)}</td><td class="n">{usd(t.usd)}</td>
          <td>{#if i === r.tier}<Badge kind="good">Yours now</Badge>{:else if i < r.tier}<span class="muted">passed</span>{:else}<span class="row tight muted"><Icon name="lock" size={12} /> locked</span>{/if}</td></tr>
      {/each}
    </tbody>
  </table>
</section>

{#if s.collection}
  <section class="frame panel row between"><p>Suppliers, products and countries are cards that you win: <strong>{s.collection.filter((c) => c.state === 'open').length} of {s.collection.length}</strong> so far.</p>
    <button class="btn" onclick={() => (game.cardsOpen = true)}>See your cards</button></section>
{/if}

<style>
  .meter { height: 1.4rem; border: 2px solid #8f93b8; background: var(--night); }
  .meter span { display: block; height: 100%; background: var(--gold); }
</style>
