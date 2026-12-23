<script lang="ts">
  import type { Snippet } from 'svelte'
  import Icon from './Icon.svelte'

  let { kind = 'info', children }: { kind?: 'good' | 'bad' | 'info' | 'quiet'; children: Snippet } = $props()
</script>

<span class="badge {kind}">{#if kind !== 'quiet'}<Icon name={kind} size={12} />{/if}{@render children()}</span>

<style>
  .badge { display: inline-flex; align-items: center; gap: 0.35rem; padding: 0.1rem 0.5rem; color: #fff; font-weight: 600; font-size: 0.95rem; }
  .good, .info, .quiet { white-space: nowrap; }
  .good { background: var(--good-bg); }
  .bad { background: var(--bad-bg); }
  .info { background: var(--info-bg); }
  .quiet { background: var(--night-3); }
</style>
