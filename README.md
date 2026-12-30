# Manafolio

[Browse the trade collections](https://collinherber.github.io/mtg-haves-list/)

Choose one or more friends or use All to search everyone. Share copies the current collection filters. Press / to search by name, text, artist, set or collector number. The mana symbols match any selected color. The diamond means colorless and the star means multicolor.

Use **Pick** to add one copy. Open **Shortlist** to adjust quantities up to the available count. **Copy text** exports all picks grouped by owner, or choose a friend under **Cards from** to copy only their section. The shortlist is stored in the current browser. It doesn't reserve cards or send messages.

## Update a collection by pull request

Each file is a complete replacement for one person's list. The filename sets the owner.

| Friend | File |
| --- | --- |
| Levi | [levi.csv](collections/levi.csv) |
| Collin | [collin.csv](collections/collin.csv) |
| Tyler | [tyler.csv](collections/tyler.csv) |
| Katie | [katie.csv](collections/katie.csv) |

1. Export your Haves from Moxfield. Only **Tradelist Count** is offered. Check that it is positive for the cards you want to share.
2. Create a branch. Replace your file under `collections/` using the same lowercase filename. Keep the CSV column headers, including **Collector Number**. A header with no rows represents an empty collection.
3. Review the file, commit only your CSV, and open a pull request to `main`. The build checks all files against Scryfall, runs tests, and prints each owner's totals. Merging publishes the changes to Pages.

**This repository and PR history are public.** Remove private columns like Purchase Price, Tags and Last Modified before uploading. If you use GitHub's web editor, use the column names in the existing files. Extra Moxfield columns are ignored by the site but visible in the repository.

### Prepare a public CSV locally

Python 3.11+ can strip private fields and combine duplicates before you open a PR. Change the owner and input path as needed. Run from the repository root.

```powershell
python scripts/collection.py --owner Katie --import-csv "C:\path\to\moxfield_haves.csv"
git diff -- collections/katie.csv
```

The importer skips proxies and zero-trade rows. It combines the same printing, finish, condition, language and alteration status within each list. Each output row's Count equals its Tradelist Count. The original export stays outside the repository.

## Development and deployment

Svelte 5, Tailwind CSS, Vite, Node 24 and the Python standard library.

```powershell
npm ci
python scripts/collection.py
python -m unittest discover -s tests
npm test
npm run dev
```

Use `npm run build` and `npm run preview` to check the static release. Only `dist/` is published. The workflow runs on PRs for validation and publishes on main pushes, manual runs on main and a daily schedule at 13:41 UTC. Each build downloads [Scryfall Default Cards](https://scryfall.com/docs/api/bulk-data) and matches set code plus collector number. A missing printing or a name or finish mismatch stops the build. The previous deployment stays available.

TCGplayer USD and Cardmarket EUR are per-copy estimates for the selected finish. Missing prices display a dash. Card Kingdom links to search. Check listings for language, condition, stock, shipping and current prices.

Artwork and game content © Wizards of the Coast. Unofficial fan content. Card data and images via [Scryfall](https://scryfall.com/). Symbols via [Mana](https://mana.andrewgioia.com/) and [Keyrune](https://keyrune.andrewgioia.com/). UI icons by [Lucide](https://lucide.dev/).
