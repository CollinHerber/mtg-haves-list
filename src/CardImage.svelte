<script>
  import { imageUrl } from './catalog'
  let { card, face = 0, large = false, thumb = false } = $props()
  let failed = $state(false)
  let size = $derived(large ? 'display' : thumb ? 'thumb' : 'grid')
</script>

{#if failed}
  <span class="fallback"><img src="./mark.svg" width="46" alt="" />{card.name}</span>
{:else}
  <img
    class="scan"
    src={imageUrl(card.images[face], size)}
    alt={large ? card.name : ''}
    loading={large ? 'eager' : 'lazy'}
    onerror={() => (failed = true)}
  />
{/if}

<style>
  .scan,
  .fallback {
    display: flex;
    width: 100%;
    aspect-ratio: 488/680;
    border-radius: 4.7% / 3.4%;
    color: white;
    background: #16213a;
    box-shadow:
      0 2px 5px #0a102335,
      0 1px 2px #0a102326;
  }
  .fallback {
    flex-direction: column;
    align-items: center;
    justify-content: center;
    font-family: var(--serif);
    font-size: clamp(11px, 1.5vw, 22px);
    text-align: center;
    overflow: hidden;
    padding: 8%;
    gap: 10px;
    overflow-wrap: anywhere;
  }
</style>
