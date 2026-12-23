<script lang="ts" generics="T extends string">
  let { tabs, value = $bindable(), label }: { tabs: [T, string][]; value: T; label: string } = $props()
</script>

<div class="row tight" role="group" aria-label={label}>
  {#each tabs as [key, name] (key)}
    <button class={['btn', { main: value === key }]} aria-pressed={value === key} onclick={() => (value = key)}>{name}</button>
  {/each}
</div>
