<script lang="ts">
  import { int, lc, weekOf, yearOf } from '../lib/format'
  import { game } from '../lib/game.svelte'
  import Logo from '../parts/Logo.svelte'
  import PlayCard from '../parts/PlayCard.svelte'
  import Swirl from '../parts/Swirl.svelte'

  let { onclose }: { onclose: () => void } = $props()
  const s = $derived(game.state!)
  const ENDINGS = {
    sold: ['You won!', () => `You sold the company${s.buyer ? ` to ${s.buyer}` : ''} for ${lc(s.score)}.`],
    bankrupt: ['Bankrupt', () => 'The money ran out.'],
    closed: ['The company closed', () => 'You refused the last offer, and got nothing.'],
    arrested: ['Arrested', () => 'You were arrested for smuggling, and lost everything.'],
    retired: ['Retirement', () => `You retire with a company worth ${lc(s.value ?? 0)}, but you never sold it.`],
    quit: ['Run over', () => `You closed a company worth ${lc(s.value ?? 0)}.`],
  } as const
  const TONES = { sold: [0x4a2c10, 0x8a5a18, 0x1f6a54, 0xc89030], arrested: [0x1c0c1c, 0x5a1428, 0x2a1840, 0x8a2430], bankrupt: [0x1c0c1c, 0x5a1428, 0x2a1840, 0x8a2430] }
  const won = $derived((s.collection ?? []).filter((c) => c.state === 'earned'))
  const near = $derived((s.collection ?? []).filter((c) => c.state === 'locked' && c.goal > 1 && c.now > 0).sort((a, b) => b.now / b.goal - a.now / a.goal).slice(0, 3))
  let turned = $state<string[]>([])
  let dialog: HTMLDialogElement

  $effect(() => dialog.showModal())
  const turn = (key: string) => { if (!turned.includes(key)) turned.push(key) }
  const turnAll = () => won.filter((c) => !turned.includes(c.key)).forEach((c, i) => setTimeout(() => turn(c.key), i * 110))
  const again = () => game.act('new').then((ok) => { if (ok) game.section = 'order' })
</script>

<dialog bind:this={dialog} aria-labelledby="over-title" {onclose}>
  <Swirl tones={(TONES as Record<string, number[]>)[s.over!]} />
  <div class="page">
    <header>{#if s.over === 'sold' && s.buyer}<div class="buyer"><Logo name={s.buyer} size={96} /></div>{/if}<h2 id="over-title">{ENDINGS[s.over!][0]}</h2><p>{ENDINGS[s.over!][1]()}</p>
      <dl><div><dt>Year {yearOf(Math.min(s.week, 519))}</dt><dd>Week {weekOf(Math.min(s.week, 519))}</dd></div><div><dt>Sold in total</dt><dd>{lc(s.sales_total ?? s.yearSales)}</dd></div><div><dt>Shipments</dt><dd>{int(s.radar.received)}</dd></div></dl></header>
    {#if won.length}
      <p class="call" aria-live="polite">{turned.length < won.length ? `${won.length === 1 ? 'A new card' : `${won.length} new cards`} for your next runs. Turn ${won.length === 1 ? 'it' : 'them'}!` : 'All yours, from the next run on.'}</p>
      <ul>{#each won as c, i (c.key)}<li style:--i={i}><PlayCard card={c} order={i} up={turned.includes(c.key)} onflip={() => turn(c.key)} /></li>{/each}</ul>
    {:else}<p class="call">No new cards this time.</p>{/if}
    {#if near.length}<p class="near">Almost there: {near.map((c) => `${c.name} (${int(c.now)} of ${int(c.goal)})`).join(', ')}.</p>{/if}
    <div class="row">
      {#if turned.length < won.length}<button class="btn big" onclick={turnAll}>Turn all</button>{/if}
      <button class="btn main big" disabled={game.busy} onclick={again}>Start a new run</button>
      <button class="btn" onclick={() => dialog.close()}>Look at the company</button>
    </div>
  </div>
</dialog>

<style>
  dialog { width: 100vw; height: 100dvh; max-width: none; max-height: none; padding: 0; border: 0; background: #12152b; color: var(--text); overflow: auto; }
  dialog::backdrop { background: #12152b; }
  .buyer { display: grid; justify-items: center; margin-bottom: 0.6rem; }
  .page { min-height: 100%; display: grid; gap: 1.1rem; align-content: safe center; justify-items: center; padding: 1.4rem 1rem; text-align: center; }
  h2 { font-size: clamp(2.8rem, 7vw, 5rem); color: var(--gold-2); text-shadow: 4px 4px 0 #12152b; animation: drop 0.5s steps(8); }
  header p, .call, .near { text-shadow: 2px 2px 0 #12152b; }
  header p { font-size: 1.25rem; }
  dl { display: flex; flex-wrap: wrap; justify-content: center; gap: 0.4rem 0.8rem; margin-top: 0.7rem; }
  dl div { padding: 0.25rem 0.9rem; background: var(--glass); }
  dt { font-size: 0.95rem; color: var(--text-2); }
  dd { font: 400 1.6rem/1 var(--title); }
  .call { font: 400 1.8rem/1.1 var(--title); }
  ul { display: flex; flex-wrap: wrap; justify-content: center; gap: 1.3rem; max-width: 92rem; padding: 0.5rem; }
  li { animation: deal 0.55s cubic-bezier(0.2, 1.2, 0.4, 1) calc(0.25s + min(var(--i), 14) * 0.08s) backwards; }
  .row { justify-content: center; position: sticky; bottom: 0; z-index: 5; padding: 0.5rem 1rem; background: #12152be0; }
  .big { min-height: 3.2rem; padding: 0 1.6rem; font-size: 1.7rem; }
  @media (max-width: 40rem) { ul { gap: 0.8rem; padding: 0; } .big { min-height: 2.75rem; padding: 0 0.9rem; font-size: 1.35rem; } }
  @keyframes deal { from { transform: translate(30vw, 70vh) rotate(50deg); opacity: 0; } }
  @keyframes drop { from { transform: translateY(-4rem) scale(1.5); opacity: 0; } }
</style>
