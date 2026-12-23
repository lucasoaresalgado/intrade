<script lang="ts">
  import { game } from '../lib/game.svelte'
  import Modal from '../parts/Modal.svelte'
  import PlayCard from '../parts/PlayCard.svelte'

  let { onclose }: { onclose: () => void } = $props()
  const cards = $derived(game.state!.collection ?? [])
  const KINDS = [['country', 'Countries'], ['product', 'Products'], ['supplier', 'Suppliers'], ['service', 'Services']] as const
  const groups = $derived(KINDS.map(([kind, name]) => ({ kind, name, these: cards.filter((c) => c.kind === kind) })))
  const have = $derived(cards.filter((c) => c.state === 'open').length), soon = $derived(cards.filter((c) => c.state === 'earned').length)
</script>

<Modal title="Your cards" wide {onclose}>
  <div class="stack">
    <p>You have <strong>{have} of {cards.length}</strong>. Do what a card asks in one run, and it is yours from the next run on.{soon ? ` ${soon} ${soon === 1 ? 'is' : 'are'} waiting for the end of this run.` : ''}</p>
    {#each groups as { kind, name, these } (kind)}
      <section class="stack tight"><h3>{name} <span class="muted">{these.filter((c) => c.state === 'open').length} of {these.length}</span></h3>
        <ul>{#each these as c (c.key)}<li><PlayCard card={c} up={c.state === 'open'} small /></li>{/each}</ul></section>
    {/each}
  </div>
</Modal>

<style>
  ul { display: flex; flex-wrap: wrap; gap: 0.9rem; padding: 0.3rem; }
</style>
