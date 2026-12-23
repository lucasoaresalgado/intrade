<script lang="ts">
  import { pct } from '../lib/format'
  import type { Product } from '../lib/types'

  let { product }: { product: Product } = $props()
  const NAMES = { water: 'Sells like water', easy: 'Easy to sell', medium: 'Medium to sell', hard: 'Hard to sell' }
  const LEVEL = { water: 0, easy: 1, medium: 2, hard: 3 }
  const d = $derived(product.difficulty)
</script>

{#if d}
  <span class="selling {d.level}"><span class="bars" aria-hidden="true">{#each [1, 2, 3] as n (n)}<i class={[{ on: n <= LEVEL[d.level] }]}></i>{/each}</span>{NAMES[d.level]}{#if (product.extra ?? 0) >= 1}<span class="small bad">, nobody buys at this price</span>{:else if d.blocked}<span class="small bad">, your partner can't sell it</span>{:else if (d.base || product.extra) && d.now !== null}<span class="small">{d.now >= 0.005 ? `, up to ${pct(d.now)} less sales` : ', no problem for you'}</span>{/if}</span>
{/if}

<style>
  .selling { white-space: nowrap; }
  .bars { display: inline-flex; align-items: flex-end; gap: 2px; margin-right: 0.4rem; }
  i { width: 4px; height: 5px; background: #8d93a866; }
  i:nth-child(2) { height: 9px; } i:nth-child(3) { height: 13px; }
  .water i { background: #4fb0ff; height: 5px; }
  .easy i.on { background: #4fae46; } .medium i.on { background: #e0902a; } .hard i.on { background: #d84a4a; }
</style>
