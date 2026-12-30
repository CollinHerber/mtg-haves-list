<script>
  import { onMount } from 'svelte'
  import { X, Bookmark, ArrowUpRight, RefreshCw, Link2 } from '@lucide/svelte'
  import { finishes, money } from './catalog'
  import CardImage from './CardImage.svelte'
  let { card, date, close, saved, toggle, share } = $props()
  let dialog
  let face = $state(0)
  const enc = encodeURIComponent
  let shops = $derived([
    [
      'TCGplayer',
      money(card.usd),
      card.tcg
        ? 'https://www.tcgplayer.com/product/' + card.tcg
        : 'https://www.tcgplayer.com/search/magic/product?productLineName=magic&q=' + enc(card.name),
    ],
    [
      'Cardmarket',
      money(card.eur, 'EUR'),
      card.market
        ? 'https://www.cardmarket.com/en/Magic/Products?idProduct=' + card.market
        : 'https://www.cardmarket.com/en/Magic/Products/Search?searchString=' + enc(card.name),
    ],
    [
      'Card Kingdom',
      'Check price',
      'https://www.cardkingdom.com/catalog/search?search=header&filter%5Bname%5D=' + enc(card.name),
    ],
  ])
  onMount(() => {
    dialog.showModal()
    return () => dialog?.close()
  })
</script>

<dialog
  bind:this={dialog}
  aria-labelledby="card-title"
  oncancel={close}
  onpointerdown={(e) => {
    if (e.target === dialog) close()
  }}
>
  <div class="details">
    <button class="close icon" aria-label="Close card" onclick={close}><X size={22} /></button>
    <section class="visual">
      {#key face}<CardImage {card} {face} large />{/key}
      {#if card.images.length > 1}
        <button class="btn" onclick={() => (face = 1 - face)}><RefreshCw size={16} /> Flip card</button>
      {/if}
    </section>
    <div class="info">
      <div class="flex items-center gap-2 text-sm font-bold text-slate-500 uppercase">
        <i class={'ss ss-' + card.set}></i>
        {card.set} · #{card.number} · {card.rarity}
      </div>
      <h2 id="card-title">{card.name}</h2>
      <p class="text-sm text-slate-600">{card.edition}</p>
      <div class="tags flex flex-wrap gap-1.5 my-4">
        {#each [card.owner, card.count + ' for trade', finishes[card.finish], card.condition, card.language, ...(card.alter ? ['Altered'] : [])] as label}
          <span>{label}</span>
        {/each}
      </div>
      <div class="flex gap-2">
        <button class="btn primary grow" onclick={() => toggle(card)} aria-pressed={saved}>
          <Bookmark size={17} fill={saved ? 'currentColor' : 'none'} />
          {saved ? 'Saved to shortlist' : 'Save to shortlist'}
        </button>
        <button
          class="btn"
          onclick={() => share(card)}
          aria-label="Copy card link"
          title="Copy card link"
        >
          <Link2 size={18} />
        </button>
      </div>
      <h3>Market prices</h3>
      {#each shops as [name, price, url]}
        <a class="shop flex items-center justify-between" href={url} target="_blank" rel="noreferrer">
          {name}
          <span class="flex items-center gap-2 font-bold">{price} <ArrowUpRight size={16} /></span>
        </a>
      {/each}
      <p class="text-xs text-slate-600 mt-2">
        Per-copy estimates via Scryfall · {date}. Check the finish and condition on the retailer’s site.
      </p>
      <h3>{card.type}</h3>
      <p class="whitespace-pre-line text-sm leading-relaxed">{card.text}</p>
      <div class="mt-4 text-sm text-slate-600">Art by {card.artist}</div>
      <a
        class="mt-3 inline-flex items-center gap-1 text-sm font-bold hover:underline"
        href={'https://scryfall.com/card/' + card.set + '/' + enc(card.number)}
        target="_blank"
        rel="noreferrer"
      >
        View on Scryfall <ArrowUpRight size={16} />
      </a>
    </div>
  </div>
</dialog>

<style>
  dialog {
    margin: auto;
    width: min(870px, 95vw);
    max-height: 92dvh;
    border-radius: 18px;
    color: var(--ink);
    overscroll-behavior: contain;
  }
  dialog::backdrop {
    background: #070e20bd;
    backdrop-filter: blur(5px);
  }
  .details {
    display: grid;
    grid-template-columns: 45% 55%;
    background: var(--paper);
  }
  .close {
    position: absolute;
    right: 10px;
    top: 10px;
    background: var(--paper);
    z-index: 1;
    border-radius: 50%;
  }
  .info {
    padding: 36px 34px;
  }
  .visual {
    padding: 32px 22px;
    background: #e4e5ea;
    display: flex;
    align-items: center;
    gap: 14px;
    flex-direction: column;
  }
  h2 {
    font: 600 32px/1.06 var(--serif);
    margin: 10px 0;
  }
  h3 {
    font-size: 16px;
    font-weight: 750;
    margin: 21px 0 7px;
  }
  .shop {
    border-top: 1px solid #d8d9dc;
    padding: 10px 0;
    font-size: 14px;
  }
  .shop:hover {
    color: #755128;
  }
  .tags span {
    font-size: 12px;
    font-weight: 650;
    background: #eae8e2;
    padding: 4px 9px;
    border-radius: 5px;
  }
  @media (max-width: 700px) {
    .details {
      display: block;
    }
    .visual {
      padding: 18px max(15%, (100% - 300px)/2);
    }
    .info {
      padding: 22px;
    }
    h2 {
      font-size: 26px;
    }
  }
</style>
