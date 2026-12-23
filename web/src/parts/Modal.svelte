<script lang="ts">
  import type { Snippet } from 'svelte'
  import Icon from './Icon.svelte'

  let { title, onclose, children, wide = false }: { title: string; onclose: () => void; children: Snippet; wide?: boolean } = $props()
  let dialog: HTMLDialogElement

  // the browser keeps the focus inside, closes on Escape and gives the focus back
  $effect(() => {
    const before = document.activeElement as HTMLElement | null
    dialog.showModal()
    return () => before?.focus()
  })
</script>

<dialog bind:this={dialog} class={['frame', { wide }]} aria-labelledby="modal-title" {onclose}>
  <header class="row between">
    <h2 id="modal-title">{title}</h2>
    <button class="btn" aria-label="Close" onclick={() => dialog.close()}><Icon name="close" size={14} /></button>
  </header>
  {@render children()}
</dialog>

<style>
  dialog { margin: auto; padding: 1.1rem 1.3rem 1.3rem; border: 0; color: var(--text); width: min(34rem, calc(100vw - 2rem)); max-height: calc(100dvh - 3rem); overflow: auto; }
  dialog.wide { width: min(52rem, calc(100vw - 2rem)); }
  dialog::backdrop { background: #0a0c1acc; }
  header { margin-bottom: 0.8rem; flex-wrap: nowrap; }
</style>
