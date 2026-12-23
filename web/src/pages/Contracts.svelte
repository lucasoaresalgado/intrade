<script lang="ts">
  import { int, lc, money, pct, signed, weeks, when } from '../lib/format'
  import { game } from '../lib/game.svelte'
  import { CONTACTS, type Mood } from '../lib/people'
  import Badge from '../parts/Badge.svelte'
  import Flag from '../parts/Flag.svelte'
  import Logo from '../parts/Logo.svelte'
  import Portrait from '../parts/Portrait.svelte'
  import Speech from '../parts/Speech.svelte'

  const s = $derived(game.state!)
  const country = $derived((key: string) => s.countries.find((c) => c.key === key)!.name)
  const FEELINGS: Record<Mood, string> = { joy: 'very happy', good: 'happy', info: 'calm', bad: 'worried', upset: 'upset' }
</script>

{#snippet person(company: string, mood: Mood, says: string)}
  {#if CONTACTS[company]}
    <div class="face"><Portrait who={CONTACTS[company].who} {mood} line={says} name={CONTACTS[company].name} /></div>
    <p class={['bubble', mood]}><span class="hidden">{CONTACTS[company].name}, {FEELINGS[mood]}: </span><Speech text={says} /></p>
  {/if}
{/snippet}

<section class="frame panel stack tight">
  <h2>Big customers</h2>
  <p class="muted">Companies that buy your product every week at a fixed price. If you don't deliver, they leave.</p>
  {#if !s.customers.length}<p>{s.team.kind === 'partner' ? "None yet. Your partner can't bring them: hire Intersales or a sales manager (Company)." : 'None yet. They show up when your product has a good customer base.'}</p>{/if}
</section>
<div class="cards wide">
  {#each s.customers as c (c.key + c.proposal)}
    <article class={['frame panel deal', { paper: c.proposal || c.asking }]}>
      {@render person(c.name, c.feeling, c.says)}
      <div class="stack tight rest">
        <div class="row between"><div class="row tight title"><Logo name={c.name} size={48} /><div><h3>{c.name}</h3><span class="small muted">{c.about}</span></div></div>
          {#if c.proposal}<Badge>Proposal, until {when(c.expires, s.week)}</Badge>{/if}</div>
        <p><strong>{int(c.qty)} {c.product}</strong> per week, at {money(c.price)} LC each.</p>
        <dl class="lines"><div><dt>Market price</dt><dd>{money(c.market)} LC</dd></div><div><dt>Your cost now</dt><dd>{c.cost ? `${money(c.cost)} LC` : '-'}</dd></div>
          {#if !c.proposal}<div><dt>Satisfaction</dt><dd>{s.week < c.start ? `starts on ${when(c.start, s.week)}` : pct(c.mood)}</dd></div>{/if}</dl>
        {#if c.proposal}<div class="row"><button class="btn main" disabled={game.busy} onclick={() => game.act('customer', { key: c.key })}>Sign, deliveries start in {weeks(s.costs.accountStart)}</button></div>
          <p class="small muted">To refuse, just let it expire.</p>{/if}
        {#if c.asking}
          <p>They want 5% off: {money(c.price)} → {money(c.price * 0.95)} LC. If you refuse, they may leave.</p>
          <div class="row"><button class="btn main" disabled={game.busy} onclick={() => game.act('discount', { key: c.key, accept: true })}>Give 5% off</button>
            <button class="btn" disabled={game.busy} onclick={() => game.act('discount', { key: c.key, accept: false })}>Refuse</button></div>
        {/if}
      </div>
    </article>
  {/each}
  {#each s.gone ?? [] as c (c.name + c.week)}
    <article class="frame panel deal">
      {@render person(c.name, 'upset', c.says)}
      <div class="stack tight rest"><div class="row between"><div class="row tight title"><Logo name={c.name} size={48} /><h3>{c.name}</h3></div><Badge kind="bad">Contract lost</Badge></div>
        <p>{c.name} {c.reason}, on {when(c.week, s.week)}.</p></div>
    </article>
  {/each}
</div>

<section class="frame panel stack tight">
  <h2>Shipments you coordinate</h2>
  <p class="muted">You pay your freight forwarder, and the company pays you back with a small margin. The products are theirs. Cargo lost, robbed or 5 weeks late upsets them: twice in 6 months and
    they never hire you again.</p>
  {#if !s.clients.length}<p>None yet. Companies look for you after you receive a few shipments of your own.</p>{/if}
</section>
<div class="cards wide">
  {#each s.clients as c (c.name)}
    <article class={['frame panel deal', { paper: !!c.answer }]}>
      {@render person(c.name, c.feeling, c.says)}
      <div class="stack tight rest">
        <div class="row between"><div class="row tight title"><Logo name={c.name} size={48} /><h3>{c.name}</h3></div>
          {#if c.lost}<Badge kind="bad">Will never hire you again</Badge>{:else if c.answer}<Badge>Proposal, until {when(c.answer, s.week)}</Badge>
          {:else if c.upset}<Badge kind="bad">One more problem and they leave</Badge>{:else}<Badge kind="good">Until {when(c.until, s.week)}</Badge>{/if}</div>
        <p class="row tight"><Flag country={c.country} /> {c.cargo} from {country(c.country)}, by air every {weeks(c.every)}.</p>
        {#if c.answer}
          <dl class="lines"><div><dt>Each shipment costs you, about</dt><dd>{lc(c.cost!)}</dd></div><div><dt>They pay on arrival, about</dt><dd>{lc(c.pays!)}</dd></div>
            <div><dt><strong>For you</strong></dt><dd class={c.pays! > c.cost! ? 'good' : 'bad'}><strong>{lc(c.pays! - c.cost!)}</strong> ({signed(c.pays! / c.cost! - 1)})</dd></div></dl>
          <p class="small muted">You pay {s.forwarder.monthly ? 'on the next invoice' : 'when it leaves'}, for {weeks(s.costs.clientWeeks)}. You have {lc(s.cash)}.</p>
          <div class="row"><button class="btn main" disabled={game.busy} onclick={() => game.act('client', { name: c.name, accept: true })}>Accept for {weeks(s.costs.clientWeeks)}</button>
            <button class="btn" disabled={game.busy} onclick={() => game.act('client', { name: c.name, accept: false })}>Refuse</button></div>
        {:else if c.until}<p>Margin of {pct(c.margin)} over the shipment.</p>{/if}
      </div>
    </article>
  {/each}
</div>

<style>
  .wide { grid-template-columns: repeat(auto-fill, minmax(min(100%, 27rem), 1fr)); }
  .deal { display: grid; grid-template-columns: auto minmax(0, 1fr); gap: 0.7rem 1rem; align-content: start; align-items: center; }
  .rest { grid-column: 1 / -1; }
  .title { flex-wrap: nowrap; }
  .face { border: 3px solid var(--night); }
  .bubble { position: relative; padding: 0.7rem 0.9rem; background: #fff8e8; color: var(--ink); font-size: 1.1rem; box-shadow: 0 0 0 3px var(--night); }
  .bubble::before { content: ''; position: absolute; left: -11px; top: calc(50% - 8px); border: 8px solid transparent; border-right-color: var(--night); border-left: 0; }
  .bubble::after { content: ''; position: absolute; left: -7px; top: calc(50% - 6px); border: 6px solid transparent; border-right-color: #fff8e8; border-left: 0; }
  .bubble.joy { background: #fff0b8; }
  .bubble.joy::after { border-right-color: #fff0b8; }
  .bubble.upset { background: #ffd0c8; }
  .bubble.upset::after { border-right-color: #ffd0c8; }
</style>
