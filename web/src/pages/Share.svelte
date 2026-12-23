<script lang="ts">
  import { pct, weeks } from '../lib/format'
  import { game } from '../lib/game.svelte'
  import { productIcon } from '../lib/icons'
  import Icon from '../parts/Icon.svelte'

  const s = $derived(game.state!)
  const goal = $derived(s.goal ?? 0.45)
  const list = $derived((s.categories ?? []).toSorted((a, b) => b.share - a.share))
  const studied = $derived(s.studied ?? [])
  // the scale goes a bit beyond the goal, so small shares can be seen
  const top = $derived(Math.max(0.6, ...list.map((c) => c.share)))
</script>

<section class="frame panel stack">
  <h2>Your share of each market</h2>
  <p class="muted">Every product belongs to a category, some to two, and some count much more than others. Which ones? Nobody will tell you for free.</p>
  <ul class="bars">
    {#each list as c (c.key)}
      <li><span class="name">{c.name}</span>
        <span class="bar"><span class={['fill', { won: c.share >= goal }]} style:width="{(c.share / top) * 100}%"></span><span class="goal" style:left="{(goal / top) * 100}%"></span></span>
        <strong class="num">{pct(c.share)}</strong></li>
    {/each}
  </ul>
  <p class="row tight small"><span class="goal key"></span> {pct(goal)} of one category, with enough sales in the year, makes a multinational want your company.</p>
</section>

<section class="frame panel stack">
  <h3>Market studies</h3>
  {#if studied.length}
    <ul class="cards">
      {#each studied as p (p.key)}
        <li class="study"><Icon name={productIcon(p.key)} size={30} /><div><strong>{p.name}</strong>
          {#each p.weighs as w, i (w.category)}<p class={[{ muted: i > 0 }]}>{pct(w.part)} of {w.category}{p.weighs.length > 1 ? (i ? ', secondary' : ', main') : ''}</p>{/each}</div></li>
      {/each}
    </ul>
  {/if}
  <p class="muted">{s.nextStudy ? `Your analyst studies 2 more products ${s.nextStudy <= s.week + 1 ? 'next week' : `in ${weeks(s.nextStudy - s.week)}`}.` : "Omega's supply chain analyst and Keller + Müller's data analyst find out how much 2 products count, once a year."}</p>
</section>

<style>
  .bars { display: grid; gap: 0.6rem; }
  .bars li { display: grid; grid-template-columns: minmax(7rem, 13rem) minmax(4rem, 1fr) 3rem; align-items: center; gap: 0.8rem; }
  .bars strong { text-align: right; }
  .bar { position: relative; height: 1.3rem; background: var(--night-2); }
  .fill { display: block; height: 100%; background: var(--gold); transition: width 0.5s steps(12); }
  .fill.won { background: var(--good); }
  .goal { position: absolute; top: -3px; bottom: -3px; width: 3px; background: var(--paper); }
  .goal.key { position: static; flex: none; height: 1rem; }
  .study { display: flex; align-items: flex-start; gap: 0.7rem; padding: 0.6rem 0.8rem; background: var(--night-2); }
</style>
