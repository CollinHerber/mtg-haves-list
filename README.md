# Manafolio

[Browse Collin’s collection](https://collinherber.github.io/mtg-haves-list/)

A static Svelte 5 and Tailwind CSS site built with Vite. Search names, rules, artists, sets and collector numbers. Use the mana symbols for any matching color, the diamond for colorless and the star for multicolor. Press / to search. Share copies a link to the current filters. Each card has a direct link and can be saved to a browser-local shortlist.

## Update the inventory

Use Node 24 and Python 3.11+ from the repository root. The Python script uses the standard library.

```powershell
npm ci
python scripts/collection.py --import-csv "C:\path\to\moxfield_haves.csv"
npm test
npm run dev
```

Review the diff to `collection.jsonl`, commit that file and push to main. Keep the CSV outside this repo. The importer reads **Tradelist Count**, omits proxies and zero-trade rows, and combines copies with the same name, edition, collector number, finish, condition, language and alteration status. These fields and counts are public. Purchase prices, tags and modification dates are excluded.

## Build and publish

For an existing inventory, run `python scripts/collection.py` without an import argument, then `npm test` and `npm run build`. Preview with `npm run preview`. Only `dist/` is published. Paths are relative for GitHub Pages project hosting.

The Pages workflow publishes on main pushes, manual runs and a daily schedule at 13:41 UTC. Each build downloads [Scryfall Default Cards](https://scryfall.com/docs/api/bulk-data) and matches edition plus collector number against the inventory. A missing print, finish or mismatched name stops the build to avoid publishing incorrect prices. The previous deployment stays available. Daily builds update metadata and estimates. Changes to quantity require a new Moxfield export.

The browser searches a static snapshot and loads card scans from Scryfall. TCGplayer USD and Cardmarket EUR are per-copy estimates for the selected finish, with a dash for unavailable values. Etched prices use only the etched fields. Card Kingdom links to search. Check actual listings for language, condition, stock, shipping and current prices.

Artwork and game content © Wizards of the Coast. Unofficial fan content. Card data and images via [Scryfall](https://scryfall.com/). Symbols via [Mana](https://mana.andrewgioia.com/) and [Keyrune](https://keyrune.andrewgioia.com/). UI icons by [Lucide](https://lucide.dev/).
