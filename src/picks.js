import { finishes } from './catalog.js'

export function restore(cards, stored) {
  const previous = Array.isArray(stored)
    ? Object.fromEntries(stored.map((id) => ['Levi-' + id, 1]))
    : stored
  const result = {}
  for (const card of cards) {
    const n = previous?.[card.id]
    if (Number.isInteger(n) && n > 0) result[card.id] = Math.min(n, card.count)
  }
  return result
}

export function byOwner(cards, owners) {
  return owners.length ? cards.filter((c) => owners.includes(c.owner)) : cards
}

export function exportText(rows, picks, owner = '') {
  const groups = new Map()
  for (const c of rows) {
    if ((owner && owner !== c.owner) || !picks[c.id]) continue
    if (!groups.has(c.owner)) groups.set(c.owner, [])
    const details = [finishes[c.finish], c.condition, c.language, ...(c.alter ? ['Altered'] : [])]
    groups
      .get(c.owner)
      .push(
        picks[c.id] +
          'x ' +
          c.name +
          ' (' +
          c.set.toUpperCase() +
          ') #' +
          c.number +
          ' · ' +
          details.join(' · '),
      )
  }
  return [...groups].map(([name, lines]) => name + '\n' + lines.join('\n')).join('\n\n')
}
