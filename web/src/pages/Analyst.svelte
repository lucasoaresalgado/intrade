<script lang="ts">
  import { game } from '../lib/game.svelte'
  import { ANALYSTS } from '../lib/people'
  import Icon from '../parts/Icon.svelte'
  import Portrait from '../parts/Portrait.svelte'
  import Speech from '../parts/Speech.svelte'

  let { onshow }: { onshow: (key: string) => void } = $props()

  const s = $derived(game.state!)
  const lines = $derived(s.talk ?? [])
  // starts from the first line again when the week changes
  let at = $state({ week: game.state!.week, line: 0 })
  const now = $derived(at.week === s.week ? Math.min(at.line, lines.length - 1) : 0)
  const line = $derived(lines[now])
  const canShow = $derived(line?.key && s.sales?.some((x) => x.key === line.key))
  const go = (step: number) => (at = { week: s.week, line: (now + step + lines.length) % lines.length })
</script>

{#if line}
  <section class="frame talk" aria-label="Your data analyst">
    <Portrait who={ANALYSTS[s.analyst ?? 'regular'].who} mood={line.mood} line={line.text} />
    <div class="words">
      <p class="who">{ANALYSTS[s.analyst ?? 'regular'].title}</p>
      <p class="line {line.mood}" aria-live="polite"><Icon name={line.mood} size={16} /><span><Speech text={line.text} /></span></p>
    </div>
    <div class="row tight actions">
      {#if canShow}<button class="btn" onclick={() => onshow(line.key!)}>Show me</button>{/if}
      {#if lines.length > 1}
        <button class="btn main" onclick={() => go(1)}>{now === lines.length - 1 ? 'Start again' : 'Go on'} <span class="num">{now + 1}/{lines.length}</span></button>
      {/if}
    </div>
  </section>
{/if}

<style>
  .talk { display: grid; grid-template-columns: auto minmax(0, 1fr) auto; align-items: center; gap: 1.1rem; min-height: 8rem; padding-right: 1rem; }
  .words { padding: 0.5rem 0; }
  .who { font: 400 1.35rem/1.1 var(--title); color: var(--gold-2); }
  .line { display: flex; align-items: baseline; gap: 0.6rem; font-size: 1.15rem; }
  .line :global(svg) { position: relative; top: 2px; }
  .good :global(svg) { color: var(--good); }
  .bad :global(svg) { color: var(--bad); }
  .info :global(svg) { color: var(--info); }
  @media (max-width: 48rem) {
    .talk { grid-template-columns: auto minmax(0, 1fr); gap: 0.6rem; }
    .actions { grid-column: 1 / -1; padding: 0 0 0.6rem 0.8rem; }
  }
</style>
