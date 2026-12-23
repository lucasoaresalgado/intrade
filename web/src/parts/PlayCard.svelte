<script lang="ts">
  import { int } from '../lib/format'
  import { picture } from '../lib/cards'
  import { SIZE } from '../lib/people'
  import { still } from '../lib/talk'
  import type { Card } from '../lib/types'
  import Flag from './Flag.svelte'
  import Logo from './Logo.svelte'
  import Icon from './Icon.svelte'

  let { card, up = true, order = 0, onflip, small = false }: {
    card: Card
    /** Showing its front. A card that is down can be turned by who has onflip. */
    up?: boolean
    order?: number
    onflip?: () => void
    small?: boolean
  } = $props()
  const KINDS = { country: 'Country', product: 'Product', supplier: 'Supplier', service: 'Service' }
  let canvas = $state<HTMLCanvasElement>()
  let holder: HTMLElement
  let near = $state(false)

  $effect(() => {
    if (!canvas || !up) return
    const pen = canvas.getContext('2d')!
    const paint = () => { if (!document.hidden) pen.putImageData(new ImageData(picture(card, still() ? 1 : performance.now() / 1000 + order), SIZE, SIZE), 0, 0) }
    paint()
    // in the collection there are dozens of them, so only the one under the mouse moves
    if (still() || (small && !near)) return
    const timer = setInterval(paint, 100)
    return () => clearInterval(timer)
  })

  function lean(e: PointerEvent) {
    if (e.pointerType === 'touch' || still()) return
    near = true
    const r = holder.getBoundingClientRect(), x = (e.clientX - r.left) / r.width, y = (e.clientY - r.top) / r.height
    holder.style.setProperty('--ry', `${(x - 0.5) * 34}deg`)
    holder.style.setProperty('--rx', `${(0.5 - y) * 28}deg`)
    holder.style.setProperty('--mx', `${x * 100}%`)
    holder.style.setProperty('--my', `${y * 100}%`)
  }
  function leave() {
    near = false
    for (const name of ['--rx', '--ry', '--mx', '--my']) holder.style.removeProperty(name)
  }
</script>

<div class={['holder', card.key === 'ecig' ? 'danger' : card.kind, { small, near, up }]} style:--order={order} bind:this={holder} role="presentation" onpointermove={lean} onpointerleave={leave}>
  <div class="lean"><div class="body">
    {#each [1, 2, 3, 4] as z (z)}<span class="edge" style:--z="{-z}px"></span>{/each}
    <article class="side front" aria-hidden={!up}>
      <header>{card.name}</header>
      <div class="art"><canvas bind:this={canvas} width={SIZE} height={SIZE} aria-hidden="true"></canvas>
        {#if card.kind === 'country' || card.country}<span class="corner"><Flag country={card.country ?? card.key} /></span>{/if}
        {#if card.kind === 'supplier'}<span class="brand"><Logo name={card.name} size={small ? 40 : 48} /></span>{/if}</div>
      <span class="kind">{card.key === 'ecig' ? 'Prohibited' : KINDS[card.kind]}</span>
      <p>{card.about}</p>
      <span class="foil"></span>
    </article>
    <div class="side back" aria-hidden={up}>
      <div class="pattern">{#if card.state === 'open' || onflip}<span class="mark">INTRADE</span>{:else}<Icon name={card.state === 'earned' ? 'good' : 'lock'} size={30} />{/if}</div>
      {#if !onflip && card.state !== 'open'}
        <div class="goal"><strong>{card.name}</strong><span>{card.state === 'earned' ? 'Done! You get this card when the run is over.' : `${card.how}.`}</span>
          {#if card.state === 'locked' && card.goal > 1}<span class="meter"><span style:width="{(card.now / card.goal) * 100}%"></span></span><span class="num">{int(card.now)} of {int(card.goal)}</span>{/if}</div>
      {/if}
      <span class="foil"></span>
    </div>
  </div></div>
  {#if onflip && !up}<button class="flip" aria-label="Turn card {order + 1}" onclick={onflip}></button>{/if}
</div>

<style>
  .brand { position: absolute; left: -0.6rem; top: -0.6rem; }
  .holder { --w: 12.5rem; --a: #b4541c; --b: #ffe0a0; flex: none; width: var(--w); height: calc(var(--w) * 1.52); perspective: 900px; }
  .holder.small { --w: 10.8rem; font-size: 0.88em; }
  @media (max-width: 40rem) { .holder, .holder.small { --w: min(10.8rem, 44vw); font-size: 0.86em; } }
  .country { --a: #2f78b8; --b: #b8e4ff; }
  .supplier { --a: #7a4fb0; --b: #e0c8ff; }
  .service { --a: #26764c; --b: #c8f8c0; }
  .danger { --a: #b02838; --b: #ffb0a8; }
  .lean, .body { position: relative; width: 100%; height: 100%; transform-style: preserve-3d; }
  .lean { transform: rotateX(var(--rx, 0deg)) rotateY(var(--ry, 0deg)); transition: transform 0.25s ease-out; }
  .near .lean { transform: translateZ(26px) rotateX(var(--rx, 0deg)) rotateY(var(--ry, 0deg)); transition-duration: 0.07s; }
  .near { z-index: 3; }
  .body { transform: rotateY(180deg); transition: transform 0.7s cubic-bezier(0.3, 1.5, 0.5, 1); }
  .up .body { transform: none; }
  .holder:not(.small, .near) .lean { animation: sway 5s ease-in-out calc(var(--order) * -0.7s) infinite; }
  @keyframes sway { 0%, 100% { transform: translateY(0) rotateZ(-0.8deg) rotateY(-5deg); } 50% { transform: translateY(-7px) rotateZ(0.8deg) rotateY(5deg); } }

  .side, .edge { position: absolute; inset: 0; clip-path: polygon(0 6px, 3px 6px, 3px 3px, 6px 3px, 6px 0, calc(100% - 6px) 0, calc(100% - 6px) 3px, calc(100% - 3px) 3px, calc(100% - 3px) 6px, 100% 6px, 100% calc(100% - 6px), calc(100% - 3px) calc(100% - 6px), calc(100% - 3px) calc(100% - 3px), calc(100% - 6px) calc(100% - 3px), calc(100% - 6px) 100%, 6px 100%, 6px calc(100% - 3px), 3px calc(100% - 3px), 3px calc(100% - 6px), 0 calc(100% - 6px)); }
  /* the cardboard between the two sides */
  .edge { transform: translateZ(var(--z)); background: #b89a74; }
  .side { backface-visibility: hidden; display: flex; flex-direction: column; align-items: center; background: var(--paper); color: var(--ink); }
  .front { gap: 0.3rem; padding: 0.55rem; box-shadow: inset 0 0 0 5px var(--a), inset 0 0 0 7px #12152b; text-align: center; }
  .back { transform: translateZ(-5px) rotateY(180deg); padding: 0.5rem; background: var(--a); color: #fff; }
  header { width: 100%; min-height: 2.1em; display: grid; place-items: center; font: 400 1.35em/1 var(--title); text-wrap: balance; }
  .art { position: relative; width: 74%; aspect-ratio: 1; border: 3px solid #12152b; }
  canvas { display: block; width: 100%; height: 100%; image-rendering: pixelated; }
  .corner { position: absolute; right: -9px; bottom: -9px; }
  .kind { padding: 0 0.6rem; background: var(--a); color: #fff; font: 400 1.1em/1.35 var(--title); }
  .front p { font-size: 0.86em; line-height: 1.15; color: var(--ink); overflow: hidden; display: -webkit-box; -webkit-box-orient: vertical; line-clamp: 5; -webkit-line-clamp: 5; }
  .pattern { flex: 1; align-self: stretch; display: grid; place-items: center; border: 3px solid var(--b); background: conic-gradient(#12152b 25%, #232a52 0 50%, #12152b 0 75%, #232a52 0) 0 0 / 16px 16px; color: var(--b); }
  .mark { padding: 0.1rem 0.5rem; background: var(--a); color: #fff; font: 400 1.8em/1 var(--title); transform: rotate(-24deg); box-shadow: 0 0 0 3px #12152b; }
  .goal { align-self: stretch; display: grid; gap: 0.15rem; justify-items: center; align-content: start; min-height: 58%; padding-top: 0.45rem; text-align: center; font-size: 0.95em; line-height: 1.15; }
  .goal strong { font: 400 1.35em/1 var(--title); }
  .meter { width: 90%; height: 0.6rem; margin-top: 0.2rem; background: #12152b; }
  .meter span { display: block; height: 100%; background: var(--b); }
  /* the shine follows the mouse, with the colors of a foil card */
  .foil { position: absolute; inset: 0; pointer-events: none; opacity: 0; transition: opacity 0.2s; mix-blend-mode: hard-light;
    background: radial-gradient(circle 9rem at var(--mx, 50%) var(--my, 50%), #fff9, transparent 70%), repeating-linear-gradient(115deg, #ff5a7a44 0 14px, #ffd76b44 14px 28px, #6be0a044 28px 42px, #6bb0ff44 42px 56px, #c08aff44 56px 70px) var(--mx, 0) var(--my, 0) / 170% 170%; }
  .near .foil { opacity: 0.75; }
  .flip { position: absolute; inset: 0; transform: translateZ(60px); border: 0; background: none; }
</style>
