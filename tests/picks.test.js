import test from 'node:test'
import assert from 'node:assert/strict'
import { byOwner, restore, exportText } from '../src/picks.js'
import { indexCard } from '../src/catalog.js'

const cards = ['Levi', 'Tyler', 'Collin', 'Katie'].map((owner) =>
  indexCard({
    owner,
    name: 'Sol Ring',
    set: 'mps',
    number: '24',
    finish: 'foil',
    count: 3,
    language: 'English',
    condition: 'Near Mint',
    alter: false,
  }),
)
test('same card can be requested from two different friends', () => {
  const [a, b] = cards
  const picks = restore(cards, { [a.id]: 2, [b.id]: 8, removed: 3 })
  assert.deepEqual(picks, { [a.id]: 2, [b.id]: 3 })
  assert.deepEqual(byOwner(cards, ['Levi', 'Tyler']), [a, b])
  assert.deepEqual(byOwner(cards, []), cards)
  const one = 'Levi\n2x Sol Ring (MPS) #24 · Foil · Near Mint · English'
  assert.equal(exportText(cards, picks, 'Levi'), one)
  assert.equal(
    exportText(cards, picks),
    one + '\n\nTyler\n3x Sol Ring (MPS) #24 · Foil · Near Mint · English',
  )
})
