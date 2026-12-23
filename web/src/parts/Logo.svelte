<script lang="ts">
  import { logoImage } from '../lib/logos'

  // Decoration: the name of the company is always written next to it.
  let { name, size = 32 }: { name: string; size?: number } = $props()
  const image = $derived(logoImage(name))
</script>

{#if image}<img src={image} width={size} height={size} alt="" title={name} />{/if}

<style>
  img { flex: none; display: block; image-rendering: pixelated; }
</style>
