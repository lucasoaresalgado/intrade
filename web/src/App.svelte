<script lang="ts">
  import { onMount, type Component } from 'svelte'
  import { date, int, lc, monthOf, rate, usd, weekOf, weeks, when, yearOf } from './lib/format'
  import { game } from './lib/game.svelte'
  import type { Person } from './lib/people'
  import type { Section } from './lib/types'
  import { tilt } from './lib/tilt'
  import Logo from './parts/Logo.svelte'
  import { companiesIn } from './lib/logos'
  import Icon from './parts/Icon.svelte'
  import Modal from './parts/Modal.svelte'
  import Portrait from './parts/Portrait.svelte'
  import Rolling from './parts/Rolling.svelte'
  import Scene from './parts/Scene.svelte'
  import Speech from './parts/Speech.svelte'
  import Collection from './pages/Collection.svelte'
  import Company from './pages/Company.svelte'
  import Contracts from './pages/Contracts.svelte'
  import Dashboard from './pages/Dashboard.svelte'
  import Market from './pages/Market.svelte'
  import Order from './pages/Order.svelte'
  import Radar from './pages/Radar.svelte'
  import RunOver from './pages/RunOver.svelte'
  import Ships from './pages/Ships.svelte'

  const SECTIONS: [Section, string, Component][] = [
    ['order', 'Order', Order], ['market', 'Market', Market], ['ships', 'Ships', Ships], ['radar', 'RADAR', Radar],
    ['dashboard', 'Dashboard', Dashboard], ['contracts', 'Contracts', Contracts], ['company', 'Company', Company],
  ]
  let history = $state(false)
  let main = $state<HTMLElement>()
  /** Only the view, without the game in front of it. */
  let looking = $state(false)
  let more = $state(false)

  const s = $derived(game.state)
  const Page = $derived(SECTIONS.find(([key]) => key === game.section)![2])
  /** The last week of the last year is where a run that reaches the end stops. */
  const today = $derived(Math.min(s?.week ?? 0, 519))
  const fresh = $derived(s ? s.news.filter((n) => n.week === s.week) : [])
  const heard = $derived(fresh.toReversed())
  const said = $derived(heard.map((n) => n.text).join('') || (s?.week === 0 ? 'Welcome! Order something that sells for more than it costs to bring, and watch the cash until it arrives.' : 'A quiet week. Nothing new.'))
  const newsMood = $derived(heard.some((n) => n.mood === 'bad') ? 'bad' : heard.some((n) => n.mood === 'good') ? 'good' : 'info')
  const q = $derived(game.question)
  const legal = $derived(s?.products.filter((p) => p.legalUntil) ?? [])
  const waiting = $derived((key: Section) => s?.needs.filter((n) => n.section === key).length ?? 0)

  onMount(() => game.load())
  $effect(() => {
    void game.section
    main?.scrollTo(0, 0)
  })
  // there are no scroll bars, so an arrow says when there is more below
  const measure = () => (more = !!main && main.scrollHeight - main.scrollTop - main.clientHeight > 24)
  $effect(() => {
    if (!main) return
    const watch = new MutationObserver(measure)
    watch.observe(main, { childList: true, subtree: true })
    measure()
    return () => watch.disconnect()
  })

  function keys(e: KeyboardEvent) {
    const target = e.target as HTMLElement
    if (e.ctrlKey || e.metaKey || e.altKey || e.repeat || target.closest('input, select, textarea, dialog')) return
    if (looking) { looking = false; return }
    const section = SECTIONS[Number(e.key) - 1]
    if (section) game.section = section[0]
    else if (e.key.toLowerCase() === 'n') game.next()
    else if (e.key.toLowerCase() === 'v') looking = true
  }

  function agree() {
    const act = game.question?.act        // before closing, which forgets the question
    game.question = null
    act?.()
  }
  function restart() {
    if (s!.over) { game.endOpen = true; return }
    const earned = (s!.collection ?? []).filter((c) => c.state === 'earned').length
    game.question = {
      title: 'End this run?', yes: 'End this run', no: 'Keep playing', danger: true,
      text: [`This company, in ${when(s!.week, -1)} with ${lc(s!.cash)}, is gone for good.`, earned ? `You get ${earned} new card${earned === 1 ? '' : 's'}.` : 'You have no new cards to get yet.', 'You can also just close the page: the run is saved after every move.'],
      act: () => void game.act('quit'),
    }
  }
</script>

<svelte:window onkeydown={keys} onresize={measure} />
<svelte:document onpointermove={tilt} />
{#if s}<Scene week={s.week} />{/if}

{#if !s}
  <div class="loading frame panel stack">
    {#if game.offline}
      <h2>The game isn't running</h2>
      <p>Start it with <code>python3 server.py</code>, in the project folder.</p>
      <div><button class="btn main" onclick={() => game.load()}>Try again</button></div>
    {:else}<p>Loading…</p>{/if}
  </div>
{:else}
  {#if looking}<button class="btn back" {@attach (b) => b.focus()} onclick={() => (looking = false)}>Back to the game</button>{/if}
  <div class={['app', { plain: game.plain, away: looking }]} inert={looking}>
    <header class="logo">
      <h1>INTRADE</h1>
      <p>You import, {s.team.kind === 'partner' ? 'your partner sells' : 'your team sells'}. Try to build a company worth buying.</p>
    </header>

    <dl class="top">
      <div class="frame"><Icon name="coin" size={34} /><dt>Cash</dt><dd class={[{ bad: s.cash < 0 }]}><Rolling value={s.cash} format={lc} /></dd>
        <dd class="sub">{s.invoice ? `invoice ${when(s.invoice.week, s.week)}: ~${lc(s.invoice.owed)}` : s.committed > 0 ? `${lc(s.committed)} still to pay` : ''}</dd></div>
      <div class="frame"><Icon name="dollar" size={28} /><dt>1 USD</dt><dd>{rate(s.usd)} LC</dd><dd class="sub">{s.wallet.usd >= 1 ? `${usd(s.wallet.usd)} ${s.wallet.pays === false ? 'kept' : 'in your wallet'}` : ''}</dd></div>
      <div class="frame"><Icon name="radar" size={32} /><dt>RADAR left</dt>
        <dd>{s.radar.left === null ? 'Unlimited' : `USD ${int(s.radar.left)}`}</dd><dd class="sub">{s.radar.limit ? `of ${int(s.radar.limit)}` : ''}</dd></div>
      <div class="frame"><Icon name="calendar" size={30} /><dt>Year {yearOf(today)} of 10</dt><dd>Week {weekOf(today)}</dd><dd class="sub">{monthOf(today)}</dd></div>
    </dl>

    <nav aria-label="Sections">
      {#each SECTIONS as [key, name], i (key)}
        <button class={['frame', { open: game.section === key }]} aria-current={game.section === key ? 'page' : undefined} title="Key {i + 1}" onclick={() => (game.section = key)}>
          <Icon name={key} size={30} /><span>{name}</span>
          {#if waiting(key)}<span class="count" title="Needs you">{waiting(key)}<span class="hidden"> waiting for you</span></span>
          {:else if game.section === key}<Icon name="arrow" size={12} />{/if}
        </button>
      {/each}
      <div class="tools">
        <button class="deck" onclick={() => (game.cardsOpen = true)}><span class="fan" aria-hidden="true"><i></i><i></i><i></i></span> Cards <span class="num">{(s.collection ?? []).filter((c) => c.state === 'open').length}/{(s.collection ?? []).length}</span></button>
        <label class="row tight small"><input type="checkbox" checked={game.plain} onchange={(e) => game.setPlain(e.currentTarget.checked)} /> Plain font</label>
        <button class="link" title="Key V" onclick={() => (looking = true)}>View</button>
        <button class="link" onclick={restart}>End run</button>
      </div>
    </nav>

    <main bind:this={main} onscroll={measure} aria-label={SECTIONS.find(([key]) => key === game.section)![1]}>
      {#if s.frozen !== null || legal.length || s.saved === false || s.election.left !== null || s.needs.length || game.offline}
        <section class="frame panel alerts" aria-label="Needs you">
          {#if game.offline}<p class="row tight bad"><Icon name="bad" size={16} /> The game stopped answering. Is server.py running?</p>{/if}
          {#if s.frozen !== null}<p class="row tight bad"><Icon name="bad" size={16} /> The police froze your account until {when(s.frozen, s.week)}: no imports, contracts or dollars.</p>{/if}
          {#if s.saved === false}<p class="row tight bad"><Icon name="bad" size={16} /> The run couldn't be saved. Is the disk full?</p>{/if}
          {#if legal.length}<p class="row tight"><Icon name="info" size={16} /> Legal until {when(legal[0].legalUntil!, s.week)}: {legal.map((p) => p.name).join(', ')}.</p>{/if}
          {#if s.election.left !== null}<p class="row tight"><Icon name="info" size={16} /> Elections in {weeks(s.election.left)}.</p>{/if}
          {#each s.needs as n (n.text)}
            <p class="row tight"><Icon name="bad" size={16} /> <button class="link" onclick={() => (game.section = n.section)}>{n.text}</button></p>
          {/each}
        </section>
      {/if}
      <Page />
    </main>
    {#if more}<button class="btn main more" aria-label="See what is below" title="There is more below" onclick={() => main?.scrollBy({ top: main.clientHeight * 0.8, behavior: 'smooth' })}><Icon name="arrow" size={12} /></button>{/if}

    <footer>
      <section class="frame news" aria-label="News">
        <div class="face"><Portrait who={s.forwarder.key as Person} mood={newsMood} line={said + ' '.repeat(s.week % 2)} name={s.forwarder.name} /></div>
        <ul aria-live="polite">
          {#each heard as n, i (n.id)}
            <li class={n.mood}><Icon name={n.mood} size={15} />{@render logos(n.text)}<span><span class="hidden">{n.mood === 'bad' ? 'Bad news: ' : n.mood === 'good' ? 'Good news: ' : ''}</span><Speech text={n.text} before={heard.slice(0, i).reduce((sum, x) => sum + x.text.length, 0)} total={said.length} /></span></li>
          {:else}
            <li>{#key s.week}<Speech text={said} />{/key}</li>
          {/each}
        </ul>
        {#if s.news.length}<button class="btn" onclick={() => (history = true)}>All news</button>{/if}
      </section>
      <div class="turn">
        {#if s.over}
          <button class="btn main big" onclick={() => (game.endOpen = true)}>See the result</button>
        {:else if s.offer !== null}
          <button class="btn main big" onclick={() => (game.offerOpen = true)}>Answer the offer</button>
        {:else}
          <button class="btn main big" title="Key N" disabled={game.busy} onclick={() => game.next()}>Next week <Icon name="arrow" size={14} /></button>
          <button class="btn" disabled={game.busy} title="Goes on until something happens, 10 weeks at most" onclick={() => game.next(10)}>Skip to news</button>
        {/if}
      </div>
    </footer>

    <div class="toast" role="status">
      {#if game.toast}
        <p class={['frame', { wrong: game.toast.bad }]}><Icon name={game.toast.bad ? 'bad' : 'good'} size={16} /> {game.toast.text}
          <button class="link" aria-label="Close the message" onclick={() => (game.toast = null)}><Icon name="close" size={12} /></button></p>
      {/if}
    </div>
  </div>

  <div class={[{ plain: game.plain }]}>
    {#if history}
      <Modal title="All news" wide onclose={() => (history = false)}>
        <ul class="history">
          {#each s.news.toReversed() as n (n.id)}<li class={n.mood}><span class="muted num">{date(n.week)}</span><Icon name={n.mood} size={14} />{@render logos(n.text)}<span>{n.text}</span></li>{/each}
        </ul>
      </Modal>
    {/if}

    {#if s.offer !== null && game.offerOpen}
      <Modal title="An offer for your company" onclose={() => (game.offerOpen = false)}>
        <div class="stack">
          {#if s.buyer}<div class="buyer"><Logo name={s.buyer} size={128} /></div>{/if}
          <p><strong>{s.buyer ?? 'A multinational'}</strong> offers</p>
          <p class="price">{lc(s.offer)}</p>
          <p>{s.lastOffer ? 'This is their last offer. If you refuse, the company closes and you get nothing.' : 'If you refuse, they start selling below cost, and come back in 4 weeks with a lower offer.'}</p>
          <div class="row">
            <button class="btn main" disabled={game.busy} onclick={() => game.act('offer', { accept: true })}>Sell for {lc(s.offer)}</button>
            <button class="btn danger" disabled={game.busy} onclick={() => game.act('offer', { accept: false })}>{s.lastOffer ? 'Refuse and close the company' : 'Refuse'}</button>
          </div>
        </div>
      </Modal>
    {/if}

    {#if s.over && game.endOpen}<RunOver onclose={() => (game.endOpen = false)} />{/if}
    {#if game.cardsOpen}<Collection onclose={() => (game.cardsOpen = false)} />{/if}

    {#if q}
      <Modal title={q.title} onclose={() => (game.question = null)}>
        <div class="stack">
          {#each q.text as t (t)}<p>{t}</p>{/each}
          <div class="row">
            <button class={['btn', { main: !q.danger, danger: q.danger }]} onclick={agree}>{q.yes}</button>
            <button class="btn" onclick={() => (game.question = null)}>{q.no ?? 'Cancel'}</button>
          </div>
        </div>
      </Modal>
    {/if}
  </div>
{/if}

{#snippet logos(text: string)}{#if companiesIn(text).length}<span class="logos">{#each companiesIn(text).slice(0, 5) as name (name)}<Logo {name} size={24} />{/each}</span>{/if}{/snippet}

<style>
  .logos { display: inline-flex; flex: none; gap: 3px; }
  .buyer { display: grid; justify-items: center; padding: 0.8rem; background: var(--night); }
  .loading { width: min(30rem, 90vw); margin: 20vh auto; padding: 1.5rem; }
  .app {
    display: grid; grid-template: 'logo top' auto 'nav main' minmax(0, 1fr) 'foot foot' auto / 14.5rem minmax(0, 1fr);
    gap: 0.8rem 1rem; height: 100dvh; max-width: 104rem; margin: 0 auto; padding: 0.8rem;
  }
  .app { transition: opacity 0.3s; }
  .app.away { opacity: 0; }
  .back { position: fixed; right: 1rem; bottom: 1rem; z-index: 9; }
  .more { grid-area: main; place-self: end center; z-index: 3; min-height: 1.5rem; margin-bottom: -0.8rem; padding: 0 1.1rem; animation: nod 1.2s steps(4) infinite alternate; }
  .more :global(svg) { transform: rotate(90deg); }
  @keyframes nod { to { translate: 0 5px; } }
  .logo { grid-area: logo; padding: 0.3rem 0.6rem 0.4rem; background: var(--glass); }
  h1 { font: 400 3.3rem/.85 var(--title); color: var(--paper); text-shadow: 3px 3px 0 #12152b; }
  .logo p { font-size: 0.95rem; text-shadow: 1px 1px 0 #12152b; }
  .top { grid-area: top; display: grid; grid-template-columns: repeat(4, 1fr); gap: 0.8rem; }
  .top > div { display: grid; grid-template-columns: auto 1fr; align-content: center; column-gap: 0.8rem; padding: 0.35rem 0.9rem; }
  .top > div > :global(svg) { grid-row: 1 / 4; align-self: center; color: var(--paper); }
  .top dt { color: var(--text-2); font-size: 0.95rem; line-height: 1.1; }
  .top dd { font: 400 1.8rem/1 var(--title); white-space: nowrap; }
  .top .sub { min-height: 1.1em; font: 400 0.9rem/1.1 var(--body); color: var(--text-2); }

  nav { grid-area: nav; display: flex; flex-direction: column; gap: min(0.55rem, 0.9vh); min-height: 0; }
  nav > button {
    display: flex; align-items: center; gap: 0.9rem; flex: 0 1 3.1rem; min-height: 1.7rem; padding: 0 0.9rem; border: 0; --line: #4d8391;
    background: #17343fe0; color: var(--text); font: 400 1.6rem var(--title); text-align: left;
  }
  nav > button span:first-of-type { flex: 1; }
  nav > button:hover { background: #21505f; }
  nav > button:hover :global(svg:first-child) { animation: wiggle 0.4s steps(6); }
  @keyframes wiggle { 25% { transform: rotate(-12deg) scale(1.15); } 75% { transform: rotate(12deg) scale(1.15); } }
  nav > button.open { background: var(--gold); color: var(--ink); --line: #ffe0a0; }
  .count { min-width: 1.6rem; padding: 0 0.4rem; background: var(--bad-bg); color: #fff; font: 600 1rem/1.6rem var(--body); text-align: center; }
  .deck { flex: 1 0 100%; display: flex; align-items: center; gap: 0.7rem; min-height: 2rem; padding: 0 0.2rem; border: 0; background: none; color: var(--gold-2); font: 400 1.35rem var(--title); }
  .deck .num { margin-left: auto; }
  .fan { position: relative; width: 1.7rem; height: 1.5rem; }
  .fan i { position: absolute; left: 0.45rem; bottom: 0; width: 0.85rem; height: 1.25rem; background: var(--gold); border: 2px solid #12152b; transform-origin: 50% 120%; transition: rotate 0.2s; }
  .fan i:first-child { rotate: -18deg; background: #7a4fb0; } .fan i:last-child { rotate: 18deg; background: #2f78b8; }
  .deck:hover .fan i:first-child { rotate: -32deg; } .deck:hover .fan i:last-child { rotate: 32deg; }
  .tools { display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 0.5rem; margin: auto 3px 3px; padding: 0.1rem 0.5rem; background: var(--glass); }
  .link { min-height: 1.8rem; padding: 0 0.2rem; border: 0; background: none; text-decoration: underline; text-underline-offset: 3px; text-align: left; }

  main { grid-area: main; overflow-y: auto; margin: -6px; padding: 6px; display: grid; gap: 0.9rem; align-content: start; grid-auto-rows: max-content; }
  .alerts { display: flex; flex-wrap: wrap; gap: 0.1rem 1.6rem; padding: 0.35rem 1rem; --line: var(--gold); }
  .alerts p { flex-wrap: nowrap; }
  .alerts :global(svg) { color: var(--gold); }

  footer { grid-area: foot; display: grid; grid-template-columns: minmax(0, 1fr) auto; gap: 1rem; }
  .news { display: flex; align-items: center; gap: 1rem; height: 128px; padding-right: 0.8rem; }
  .face { align-self: stretch; }
  .news ul { flex: 1; align-self: stretch; overflow-y: auto; padding: 0.5rem 0; }
  .news li, .history li { display: flex; align-items: baseline; gap: 0.6rem; padding: 0.12rem 0; }
  .news li :global(svg), .history li :global(svg) { position: relative; top: 2px; }
  li.good :global(svg) { color: var(--good); }
  li.bad :global(svg) { color: var(--bad); }
  li.info :global(svg) { color: var(--info); }
  .history li { padding: 0.35rem 0; border-bottom: 2px solid var(--night-3); }
  .history .muted { flex: none; width: 4.6rem; }
  .turn { display: grid; gap: 0.3rem; align-content: center; }
  .big { min-height: 3.5rem; padding: 0 1.8rem; font-size: 1.95rem; }
  .price { font: 400 2.8rem var(--title); color: var(--gold-2); }

  .toast { position: fixed; left: 50%; bottom: 10.2rem; z-index: 5; transform: translateX(-50%); width: max-content; max-width: 90vw; }
  .toast p { display: flex; align-items: center; gap: 0.7rem; padding: 0.6rem 1rem; background: var(--good-bg); color: #fff; font-weight: 600; }
  .toast p { animation: pop 0.25s steps(5); }
  @keyframes pop { from { transform: translateY(14px) scale(0.9); opacity: 0; } }
  .toast p.wrong { background: var(--bad-bg); }

  @media (max-width: 68rem) {
    .app { grid-template: 'logo' auto 'top' auto 'nav' auto 'main' 1fr 'foot' auto / minmax(0, 1fr); height: auto; min-height: 100dvh; }
    .top { grid-template-columns: repeat(auto-fit, minmax(10.5rem, 1fr)); }
    nav { flex-flow: row wrap; overflow: visible; }
    .more { display: none; }
    nav > button { flex: 1 0 auto; min-height: 2.75rem; gap: 0.5rem; font-size: 1.35rem; }
    .tools { margin: 3px; flex: 1 0 auto; }
    main { overflow: visible; }
    footer { position: sticky; bottom: 0; z-index: 4; padding: 0.4rem 0; background: linear-gradient(transparent, #2a1840 1rem); }
  }
  @media (max-height: 48rem) { .news { height: 96px; --portrait: 96px; } .toast { bottom: 8.2rem; } }
  @media (max-width: 40rem) {
    footer { grid-template-columns: minmax(0, 1fr); gap: 0.4rem; }
    .face, .top > div > :global(svg) { display: none; }
    .top { grid-template-columns: 1fr 1fr; }
    .top > div { grid-template-columns: 1fr; min-width: 0; }
    .top dd { font-size: 1.5rem; }
    .top .sub { white-space: normal; }
    .news { height: 5rem; padding-left: 0.8rem; }
    .turn { grid-template-columns: 1fr auto; }
    .big { min-height: 2.75rem; font-size: 1.5rem; }
    .toast { bottom: 11rem; }
  }
</style>
