<script lang="ts">
  import type { Mode } from '../lib/types'
  import Icon from './Icon.svelte'

  // A vehicle in its place: sea with waves, road, or sky with clouds. It only moves when the shipment is moving.
  let { mode, moving = true }: { mode: Mode; moving?: boolean } = $props()
  const cloud = 'M4 4h3v-2h6v1h4v2h3v3h-18v-2h2z'
</script>

<div class={['ride', mode, { moving }]} aria-hidden="true">
  <svg class="far" viewBox="0 0 80 40" shape-rendering="crispEdges">
    {#each [0, 40] as x (x)}<path fill="#d4e9f5" transform="translate({x} 2)" d={cloud} /><path fill="#eef7fb" transform="translate({x + 20} 13) scale(.7)" d={cloud} />{/each}
  </svg>
  {#if mode === 'land'}
    <svg class="hills" viewBox="0 0 80 12" shape-rendering="crispEdges">
      {#each [0, 40] as x (x)}<path fill="#4f8a58" transform="translate({x} 0)" d="M0 12v-5h4v-2h5v-2h7v2h5v2h6v-2h4v-1h5v3h4v5z" /><path fill="#2f6b48" transform="translate({x} 0)" d="M22 12v-6h1v-3h3v3h1v6zM33 12v-4h1v-2h2v2h1v4z" />{/each}
    </svg>
  {/if}
  <div class="vehicle"><Icon name={mode} size={92} />
    {#if mode === 'land' && moving}<i class="puff"></i><i class="puff late"></i>{/if}</div>
  {#if mode === 'sea'}
    {#each ['#3f8cc8', '#2f78b4', '#23619a'] as color, i (color)}
      <svg class="wave w{i}" viewBox="0 0 80 10" shape-rendering="crispEdges"><path fill={color} d={Array.from({ length: 10 }, (_, k) => `M${k * 8} 2h2v-1h3v1h3v8h-8z`).join('')} />
        <path fill="#a9d8f0" d={Array.from({ length: 5 }, (_, k) => `M${k * 16 + 2} 1h3v1h-3z`).join('')} /></svg>
    {/each}
  {/if}
</div>

<style>
  .ride { position: relative; display: grid; place-items: center; min-height: 6.5rem; height: 100%; overflow: hidden; background: linear-gradient(#5b9bd0 0 22%, #7db7e0 22% 45%, #a9d2ec 45%); }
  .ride.sea { background: linear-gradient(#5b9bd0 0 22%, #7db7e0 22% 40%, #a9d2ec 40% 60%, #23619a 60%); }
  .ride.land { background: linear-gradient(#5b9bd0 0 22%, #7db7e0 22% 40%, #a9d2ec 40% 58%, #4f8a58 58% 62%, #454a68 62% 64%, #565b78 64%); }
  svg { position: absolute; left: 0; width: 224px; }
  .far { top: 4%; height: 112px; }
  .vehicle { position: relative; z-index: 1; }
  .hills { bottom: 38%; height: 34px; }
  .wave { height: 28px; z-index: 2; }
  .w0 { top: calc(50% + 14px); z-index: 0; } .w1 { top: calc(50% + 22px); } .w2 { top: calc(50% + 32px); }
  .land::after { content: ''; position: absolute; bottom: 12%; left: 0; width: 300%; height: 4px; background: repeating-linear-gradient(90deg, #ffd76b 0 16px, transparent 16px 32px); }
  .puff { position: absolute; left: -2px; bottom: 6px; width: 6px; height: 6px; background: #d5d8e6; opacity: 0; }

  .moving .far { animation: pass 14s linear infinite; }
  .air.moving .far, .courier.moving .far { animation-duration: 4s; }
  .moving .hills { animation: pass 5s linear infinite; }
  .moving .w0 { animation: wave 5s steps(16) infinite reverse; }
  .moving .w1 { animation: wave 3.4s steps(16) infinite; }
  .moving .w2 { animation: wave 2.4s steps(16) infinite; }
  .land.moving::after { animation: road 0.5s steps(8) infinite; }
  .sea .vehicle { animation: float 3s steps(6) infinite alternate; }
  .land.moving .vehicle { animation: shake 0.36s steps(2) infinite; }
  .air .vehicle, .courier .vehicle { animation: fly 2.6s ease-in-out infinite alternate; }
  .puff { animation: puff 0.9s steps(6) infinite; }
  .late { animation-delay: 0.45s; }
  @keyframes pass { to { transform: translateX(-112px); } }
  @keyframes wave { to { transform: translateX(-44.8px); } }
  @keyframes road { to { transform: translateX(-32px); } }
  @keyframes float { from { transform: translateY(-2px) rotate(-1.5deg); } to { transform: translateY(3px) rotate(1.5deg); } }
  @keyframes shake { 50% { transform: translateY(-2px); } }
  @keyframes fly { from { transform: translateY(-5px) rotate(-2deg); } to { transform: translateY(5px) rotate(1deg); } }
  @keyframes puff { from { opacity: 0.9; } to { opacity: 0; transform: translate(-16px, -8px) scale(1.8); } }
</style>
