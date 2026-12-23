<script lang="ts">
  let { country }: { country: string } = $props()
</script>

<span class="flag {country}" aria-hidden="true"></span>

<style>
  .flag { display: inline-block; flex: none; width: 30px; height: 20px; background-color: #fff; box-shadow: 0 0 0 2px #0006; }
  .japan { background-image: radial-gradient(circle at center, #c8323a 6px, transparent 6.5px); }
  .germany { background-image: linear-gradient(#111 33.3%, #d02a2a 33.3% 66.6%, #f2c327 66.6%); }
  .france { background-image: linear-gradient(90deg, #26418f 33.3%, #fff 33.3% 66.6%, #d0323e 66.6%); }
  .argentina { background-image: radial-gradient(circle at center, #f2ab27 3px, transparent 3.5px), linear-gradient(#74b4e3 33.3%, #fff 33.3% 66.6%, #74b4e3 66.6%); }
  .mexico { background-image: radial-gradient(circle at center, #8a5a34 3px, transparent 3.5px), linear-gradient(90deg, #1c7a4a 33.3%, #fff 33.3% 66.6%, #c8323a 66.6%); }
  .canada { background-image: linear-gradient(45deg, transparent 0), conic-gradient(#d0323e 0 0), linear-gradient(90deg, #d0323e 25%, #fff 25% 75%, #d0323e 75%); background-size: 0 0, 8px 8px, 100% 100%; background-position: center; background-repeat: no-repeat; }
  .us { background-image: linear-gradient(#2c3f7d 0 0), repeating-linear-gradient(#c8323a 0 2px, #fff 2px 4px); background-size: 13px 10px, 100% 100%; background-repeat: no-repeat; }
  .china { background-color: #d02a2a; background-image: linear-gradient(#ffd23c 0 0), linear-gradient(#ffd23c 0 0), linear-gradient(#ffd23c 0 0); background-size: 6px 6px, 2px 2px, 2px 2px; background-position: 4px 4px, 13px 3px, 13px 9px; background-repeat: no-repeat; }
  .dubai { background-image: linear-gradient(90deg, #d0323e 8px, transparent 8px), linear-gradient(#1c7a4a 33.3%, #fff 33.3% 66.6%, #111 66.6%); }
</style>
