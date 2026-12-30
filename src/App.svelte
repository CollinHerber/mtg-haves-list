<script>
  import { onMount } from 'svelte'
  import {
    Search,
    Bookmark,
    Share2,
    Library,
    Layers,
    GalleryVerticalEnd,
    Boxes,
    SlidersHorizontal,
    LayoutGrid,
    List,
    X,
    ChevronDown,
    ChevronLeft,
    ChevronRight,
    ArrowUpDown,
    Plus,
    Sparkles,
    Check,
    SearchX,
  } from '@lucide/svelte'
  import { colors, finishes, types, sorts, defaults, count, money, indexCard, select } from './catalog'
  import CardImage from './CardImage.svelte'
  import Detail from './Detail.svelte'

  import Shortlist from './Shortlist.svelte'
  import { byOwner, restore } from './picks.js'

  const storage = 'mtg-haves:shortlist'
  const params = new URLSearchParams(location.search)
  const pageSize = 60
  let cards = $state.raw([])
  let loaded = $state(false),
    error = $state(false),
    date = $state('')
  let saved = $state.raw({})
  let owners = $state.raw([])
  let selected = $state.raw([])
  let scope = $derived(byOwner(cards, selected))
  let ownerTitle = $derived(
    selected.length === 1
      ? selected[0] + '’s Collection'
      : selected.length
        ? 'Selected Collections'
        : 'All Collections',
  )
  let picks = $derived(Object.values(saved).reduce((a, b) => a + b, 0))
  let scopeSets = $derived(new Set(scope.map((c) => c.set)).size)
  let personal = $state(false),
    list = $state(false),
    expanded = $state(false)
  let filters = $state({ ...defaults })
  let page = $state(1),
    active = $state(null),
    message = $state('')
  let search = $state(),
    controls = $state(),
    timer
  let width = $state(window.innerWidth)
  let compact = $derived(width < 640)
  let sets = $derived(
    [...new Map(cards.map((c) => [c.set, c.edition]))].sort((a, b) => a[1].localeCompare(b[1])),
  )
  let rarities = $derived([...new Set(cards.map((c) => c.rarity))].sort())
  let copies = $derived(scope.reduce((sum, c) => sum + c.count, 0))
  let unique = $derived(new Set(scope.map((c) => c.name)).size)
  let shortlist = $derived(cards.filter((c) => saved[c.id]).sort((a, b) => a.name.localeCompare(b.name)))
  let results = $derived(select(scope, filters))
  let pages = $derived(Math.ceil(results.length / pageSize))
  let visible = $derived(results.slice((page - 1) * pageSize, page * pageSize))
  let extras = $derived(
    ['set', 'rarity', 'type', 'finish', 'min', 'max'].filter((k) => filters[k] !== '').length,
  )
  let filtered = $derived(!!(extras || filters.color || filters.q))

  onMount(async () => {
    try {
      const response = await fetch('./cards.json')
      if (!response.ok) throw Error(response.statusText)
      const data = await response.json()
      owners = data.owners
      selected = owners.filter((name) => params.get('owners')?.split(',').includes(name))
      cards = data.cards.map(indexCard)
      try {
        saved = restore(cards, JSON.parse(localStorage.getItem(storage)))
      } catch {
        /* Local storage may be disabled. */
      }
      date = new Date(data.date + 'T12:00:00Z').toLocaleDateString('en-US', {
        month: 'short',
        day: 'numeric',
        year: 'numeric',
        timeZone: 'UTC',
      })
      for (const key of Object.keys(defaults)) {
        if (params.has(key)) filters[key] = params.get(key)
      }
      if (!Object.hasOwn(sorts, filters.sort)) filters.sort = 'high'
      expanded = !!extras
      loaded = true
      if (params.has('card')) {
        active = cards.find((c) => c.id === params.get('card') || c.id === 'Levi-' + params.get('card'))
        if (!active) notify('This printing is no longer listed.')
      }
    } catch (e) {
      error = true
      console.error(e)
    }
  })

  function showToast(el) {
    el.showPopover?.()
  }
  function notify(msg) {
    clearTimeout(timer)
    message = msg
    timer = setTimeout(() => (message = ''), 2600)
  }
  function filterOwner(owner) {
    page = 1
    selected = !owner
      ? []
      : selected.includes(owner)
        ? selected.filter((name) => name !== owner)
        : [...selected, owner]
    if (selected.length === owners.length) selected = []
  }
  function toggle(card) {
    change(card, saved[card.id] ? 0 : 1)
  }
  function change(card, n) {
    const next = { ...saved }
    if (n > 0) next[card.id] = Math.min(n, card.count)
    else delete next[card.id]
    saved = next
    try {
      localStorage.setItem(storage, JSON.stringify(saved))
    } catch {
      notify('Shortlist saved for this visit only.')
    }
  }
  async function copy(value, msg) {
    try {
      await navigator.clipboard.writeText(value)
      notify(msg)
    } catch {
      window.prompt('Copy this text', value)
    }
  }
  function share(card) {
    const url = new URL(location.pathname, location.origin)
    if (!card && selected.length) url.searchParams.set('owners', selected.join(','))
    if (card) url.searchParams.set('card', card.id)
    else
      for (const key in defaults)
        if (defaults[key] !== filters[key]) url.searchParams.set(key, filters[key])
    copy(
      url.href,
      card
        ? 'Card link copied'
        : filtered
          ? 'Filtered collection link copied'
          : 'Collection link copied',
    )
  }
  function reset() {
    filters = { ...defaults, sort: filters.sort }
    page = 1
  }
  function switchTo(value) {
    personal = value
    window.scrollTo(0, 0)
  }
  function jump(next) {
    page = next
    controls.scrollIntoView({ block: 'start' })
  }
  function keydown(e) {
    if (
      !personal &&
      !active &&
      e.key === '/' &&
      !e.ctrlKey &&
      !e.metaKey &&
      !['INPUT', 'SELECT'].includes(e.target.tagName)
    ) {
      e.preventDefault()
      search?.focus()
    }
  }
  function close() {
    active = null
    if (params.has('card')) {
      params.delete('card')
      history.replaceState(null, '', location.pathname + (params.size ? '?' + params : ''))
    }
  }
</script>

<svelte:window bind:innerWidth={width} onkeydown={keydown} />
<header>
  <div class="wrap bar flex items-center">
    <a href="./" class="brand flex items-center gap-2.5"><img src="./mark.svg" alt="" />Manafolio</a>
    <nav class="flex h-full">
      <button class={{ current: !personal }} onclick={() => switchTo(false)}>
        <Library size={18} /> Collections
      </button>
      <button class={{ current: personal }} onclick={() => switchTo(true)}>
        <Bookmark size={17} /> Shortlist
        {#if shortlist.length}<span class="counter">{picks}</span>{/if}
      </button>
    </nav>
    {#if !personal}
      <button
        class="share btn"
        onclick={() => share()}
        aria-label="Share collection"
        title="Copy link with current filters"
      >
        <Share2 size={16} /><span>Share</span>
      </button>
    {/if}
  </div>
</header>
<section class="banner">
  <div class="wrap">
    <h1>{personal ? 'My Shortlist' : ownerTitle}</h1>
    {#if personal}
      <p class="stats">
        {count(picks)}
        {picks === 1 ? 'card' : 'cards'} picked · Stored in this browser
      </p>
    {:else}
      <div class="stats flex items-center">
        <span><Layers /> <b>{loaded ? count(copies) : '—'}</b> cards</span>
        <span><GalleryVerticalEnd /> <b>{loaded ? count(unique) : '—'}</b> unique</span>
        <span><Boxes /> <b>{loaded ? count(scopeSets) : '—'}</b> sets</span>
      </div>
    {/if}
  </div>
</section>

<main class="wrap">
  {#if personal}
    <Shortlist
      cards={shortlist}
      {saved}
      {change}
      inspect={(card) => (active = card)}
      {copy}
      browse={() => switchTo(false)}
    />
  {:else}
    <div class="owners" role="group" aria-label="Filter by owner">
      <button aria-pressed={!selected.length} onclick={() => filterOwner(null)}>All</button>
      {#each owners as owner}
        <button aria-pressed={selected.includes(owner)} onclick={() => filterOwner(owner)}>
          <i class={owner}></i>{owner}
        </button>
      {/each}
    </div>
    <section
      class="controls"
      aria-label="Search and filters"
      bind:this={controls}
      oninput={() => (page = 1)}
    >
      <div class="tools flex items-center">
        <label class="search flex items-center gap-3">
          <Search size={21} />
          <input
            bind:this={search}
            bind:value={filters.q}
            aria-label="Search cards"
            placeholder={compact ? 'Search cards…' : 'Search by card name, rules text, type, or set…'}
          />
          {#if filters.q}
            <button
              class="icon"
              aria-label="Clear search"
              onclick={() => {
                filters.q = ''
                page = 1
                search.focus()
              }}
            >
              <X size={18} />
            </button>
          {:else}<kbd>/</kbd>{/if}
        </label>
        <button
          class={['btn filters', { applied: expanded || extras > 0 }]}
          aria-expanded={expanded}
          onclick={() => (expanded = !expanded)}
        >
          <SlidersHorizontal size={18} /> Filters {#if extras}<span>{extras}</span>{/if}
        </button>
        <div
          class="mana flex items-center"
          role="group"
          aria-label="Filter by color, matching any selected"
        >
          {#each Object.entries(colors) as [k, label]}
            <button
              aria-label={label}
              title={label}
              aria-pressed={filters.color.includes(k)}
              class={'mana-' + k}
              onclick={() => {
                page = 1
                filters.color = filters.color.includes(k)
                  ? filters.color.replace(k, '')
                  : filters.color + k
              }}
            >
              {#if k === 'M'}<span class="rainbow"></span>{:else}<i class={'ms ms-' + k.toLowerCase()}
                ></i>{/if}
            </button>
          {/each}
        </div>
      </div>
      {#if expanded}
        <div class="more grid grid-cols-2 md:grid-cols-4 lg:grid-cols-6 gap-3">
          <label>
            Set<select bind:value={filters.set}>
              <option value="">All sets</option>{#each sets as [key, name]}<option value={key}>
                  {name} ({key.toUpperCase()})
                </option>{/each}
            </select>
          </label>
          <label>
            Type<select bind:value={filters.type}>
              <option value="">All types</option>{#each types as type}<option>{type}</option>{/each}
            </select>
          </label>
          <label>
            Rarity<select bind:value={filters.rarity}>
              <option value="">All rarities</option>{#each rarities as rarity}<option value={rarity}>
                  {rarity[0].toUpperCase() + rarity.slice(1)}
                </option>{/each}
            </select>
          </label>
          <label>
            Finish<select bind:value={filters.finish}>
              <option value="">All finishes</option>{#each Object.entries(finishes) as [k, v]}<option
                  value={k}
                >
                  {v}
                </option>{/each}
            </select>
          </label>
          {#each ['min', 'max'] as key}
            <label>
              {key === 'min' ? 'Min' : 'Max'} price ($)<input
                type="number"
                min="0"
                step="0.01"
                placeholder={key === 'min' ? '0.00' : 'Any'}
                value={filters[key]}
                oninput={(e) => (filters[key] = e.currentTarget.value)}
              />
            </label>
          {/each}
        </div>
      {/if}
    </section>
    <div class="resultbar flex items-center">
      <span aria-live="polite" class="total">
        {loaded ? count(results.length) : '—'}
        {results.length === 1 ? 'result' : 'results'}
      </span>
      {#if filtered}<button class="clear" onclick={reset}>Clear<span> all</span></button>{/if}
      <label class="sort flex items-center gap-2 ml-auto">
        <ArrowUpDown size={16} />{sorts[filters.sort]}<ChevronDown size={16} />
        <select aria-label="Sort by" bind:value={filters.sort} onchange={() => (page = 1)}>
          {#each Object.entries(sorts) as [key, name]}<option value={key}>{name}</option>{/each}
        </select>
      </label>
      <div class="views flex">
        <button aria-label="Grid view" aria-pressed={!list} onclick={() => (list = false)}>
          <LayoutGrid size={17} />
        </button>
        <button aria-label="List view" aria-pressed={list} onclick={() => (list = true)}>
          <List size={19} />
        </button>
      </div>
    </div>

    {#if error}
      <div class="empty">
        <h2>Couldn’t load the collection.</h2>
        <button class="btn" onclick={() => location.reload()}>Try again</button>
      </div>
    {:else if !loaded}
      <div class="gallery" aria-label="Loading collection">
        {#each Array(6) as _}<div class="skeleton animate-pulse"></div>{/each}
      </div>
    {:else if !results.length}
      <div class="empty">
        {#if selected.length && !scope.length}
          <Library size={36} />
          <h2>
            {selected.length === 1
              ? selected[0] + ' hasn’t added a list yet'
              : 'No collections added yet'}
          </h2>
          <button class="btn" onclick={() => filterOwner(null)}>View all collections</button>
        {:else}
          <SearchX size={38} />
          <h2>No cards found</h2>
          <p>Try another search or remove a filter.</p>
          <button class="btn" onclick={reset}>Clear all filters</button>
        {/if}
      </div>
    {:else}
      <div class={list ? 'list' : 'gallery'}>
        {#each visible as card (card.id)}
          <article>
            <button
              class="entry"
              onclick={() => (active = card)}
              aria-label={'View ' +
                card.name +
                ' from ' +
                card.owner +
                ', ' +
                card.set +
                ' ' +
                card.number +
                ', ' +
                finishes[card.finish]}
            >
              <span class="art">
                {#key list}<CardImage {card} thumb={list} />{/key}
              </span>
              <span class="title" title={card.name}>{card.name}</span>
              <span class="meta">
                <i class={'ss ss-' + card.set + ' ' + card.rarity} title={card.rarity}></i>
                <span title={card.edition}>{card.set.toUpperCase()}</span> <span>#{card.number}</span>
                {#if card.finish !== 'nonfoil'}<span class="foil" title={finishes[card.finish]}>
                    <Sparkles size={14} />{card.finish === 'etched' ? 'Etched' : 'Foil'}
                  </span>{/if}
              </span>
              {#if list}<span class="kind">{card.type}</span>{/if}
              <span class="price">{money(card.usd)}</span>
              <span class="qty">{card.count}×</span>
              <span class="source"><i class={card.owner}></i>{card.owner}</span>
            </button>
            <button
              class={['save', { marked: saved[card.id] }]}
              aria-label={(saved[card.id] ? 'Remove ' : 'Pick ') + card.name + ' from ' + card.owner}
              aria-pressed={!!saved[card.id]}
              onclick={() => toggle(card)}
            >
              {#if saved[card.id]}<Check size={17} />{saved[card.id]}{:else}<Plus size={17} /> Pick{/if}
            </button>
          </article>
        {/each}
      </div>
      {#if pages > 1}
        <div class="pagination flex items-center justify-center gap-4 my-10">
          <button
            class="btn"
            disabled={page === 1}
            onclick={() => jump(page - 1)}
            aria-label="Previous page"
          >
            <ChevronLeft size={18} />
          </button>
          <label>
            Page <select aria-label="Page" value={page} onchange={(e) => jump(+e.currentTarget.value)}>
              {#each Array(pages) as _, i}<option value={i + 1}>{i + 1}</option>{/each}
            </select>
            of {pages}
          </label>
          <button
            class="btn"
            disabled={page === pages}
            onclick={() => jump(page + 1)}
            aria-label="Next page"
          >
            <ChevronRight size={18} />
          </button>
        </div>
      {/if}
    {/if}
  {/if}
</main>
<footer class="wrap">
  <p>
    Card data, images and estimated prices from <a href="https://scryfall.com/">Scryfall</a>{date
      ? ' · Updated ' + date
      : ''}. Prices are per copy.
  </p>
  <p>
    Manafolio is unofficial Fan Content permitted under the <a
      href="https://company.wizards.com/en/legal/fancontentpolicy"
    >
      Fan Content Policy
    </a>. Not approved/endorsed by Wizards. Portions of the materials used are property of Wizards of the
    Coast. © Wizards of the Coast LLC.
  </p>
</footer>

{#if active}<Detail card={active} {date} {close} {toggle} {share} saved={!!saved[active.id]} />{/if}
{#if message}<div
    class="toast flex items-center gap-2"
    role="status"
    popover="manual"
    {@attach showToast}
  >
    <Check size={18} />{message}
  </div>{/if}
