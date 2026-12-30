<script>
  import { Copy, Minus, Plus, X, Bookmark } from '@lucide/svelte'
  import { finishes } from './catalog'
  import { exportText } from './picks'
  import CardImage from './CardImage.svelte'
  let { cards, saved, change, inspect, copy, browse } = $props()
  let scope = $state('')
  let owners = $derived([...new Set(cards.map((c) => c.owner))])
  let chosen = $derived(owners.includes(scope) ? scope : '')
  let text = $derived(exportText(cards, saved, chosen))
</script>

{#if cards.length}
  <div class="workspace">
    <section>
      {#each owners as owner}
        <h2>{owner}</h2>
        {#each cards.filter((c) => c.owner === owner) as card (card.id)}
          <div class="item">
            <button class="inspect" onclick={() => inspect(card)}>
              <span class="thumb"><CardImage {card} thumb /></span>
              <span>
                <b>{card.name}</b>
                <small>
                  {card.set.toUpperCase()} #{card.number} · {finishes[card.finish]} · {card.count} available
                </small>
              </span>
            </button>
            <div class="step">
              <button
                aria-label={'Decrease ' + card.name + ' from ' + owner}
                disabled={saved[card.id] === 1}
                onclick={() => change(card, saved[card.id] - 1)}
              >
                <Minus size={15} />
              </button>
              <span>{saved[card.id]}</span>
              <button
                aria-label={'Increase ' + card.name + ' from ' + owner}
                disabled={saved[card.id] >= card.count}
                onclick={() => change(card, saved[card.id] + 1)}
              >
                <Plus size={15} />
              </button>
            </div>
            <button
              class="icon"
              aria-label={'Remove ' + card.name + ' from ' + owner}
              onclick={() => change(card, 0)}
            >
              <X size={18} />
            </button>
          </div>
        {/each}
      {/each}
      <button class="btn mt-6" onclick={browse}>Keep browsing</button>
    </section>
    <aside>
      <h2>Export picks</h2>
      <label>
        Cards from
        <select bind:value={scope}>
          <option value="">Everyone</option>
          {#each owners as owner}<option>{owner}</option>{/each}
        </select>
      </label>
      <textarea
        aria-label="Export text"
        readonly
        rows="7"
        value={text}
        onfocus={(e) => e.target.select()}></textarea>
      <button class="btn primary w-full" onclick={() => copy(text, 'Picks copied')}>
        <Copy size={17} /> Copy text
      </button>
    </aside>
  </div>
{:else}
  <div class="empty">
    <Bookmark size={36} />
    <h2>Your shortlist is empty</h2>
    <p>Use the + button on a card to pick it for a trade.</p>
    <button class="btn primary" onclick={browse}>Browse collections</button>
  </div>
{/if}

<style>
  .workspace {
    display: grid;
    grid-template-columns: 1fr minmax(325px, 35%);
    gap: 4vw;
    align-items: start;
    padding: 32px 0;
  }
  h2 {
    font: 600 26px var(--serif);
    margin-bottom: 10px;
  }
  .item + h2 {
    margin-top: 24px;
  }
  .item,
  .inspect,
  .step {
    display: flex;
    align-items: center;
  }
  .item {
    padding: 12px 0;
    border-bottom: 1px solid var(--line);
    gap: 14px;
  }
  .inspect {
    gap: 16px;
    text-align: left;
    margin-right: auto;
    overflow-wrap: anywhere;
  }
  .thumb {
    width: 49px;
    flex: none;
  }
  small {
    display: block;
    color: #515d73;
  }
  .step {
    border-radius: 9px;
    border: 1px solid var(--line);
    background: white;
  }
  .step button,
  .step span {
    width: 34px;
    height: 36px;
    display: grid;
    place-items: center;
    font-size: 14px;
  }
  .step button:hover {
    background: #eee;
  }
  aside {
    padding: 22px;
    border-radius: 14px;
    background: white;
    border: 1px solid var(--line);
    position: sticky;
    top: 20px;
  }
  label {
    font-size: 14px;
    display: flex;
    align-items: center;
    justify-content: space-between;
  }
  textarea,
  select {
    font-size: 14px;
    padding: 8px;
    border: 1px solid var(--line);
    border-radius: 7px;
  }
  textarea {
    width: 100%;
    margin: 14px 0;
    font: 13px/1.6 monospace;
    resize: vertical;
  }
  @media (max-width: 800px) {
    .workspace {
      display: block;
    }
    aside {
      margin-top: 24px;
      position: static;
    }
  }
  @media (max-width: 540px) {
    .item {
      display: grid;
      grid-template-columns: auto 1fr;
      gap: 5px 12px;
    }
    .inspect {
      grid-column: 1/-1;
    }
    .step {
      margin-left: 65px;
    }
  }
</style>
