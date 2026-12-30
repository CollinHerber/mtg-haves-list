import { readFileSync } from 'node:fs'
import { test } from 'node:test'
import assert from 'node:assert/strict'
import { indexCard, select, defaults } from '../src/catalog.js'

const data = JSON.parse(readFileSync('public/cards.json', 'utf8'))

test('published entries have unique, owner-specific IDs and positive trade counts', () => {
  const ids = new Set()
  for (const card of data.cards) {
    assert.ok(data.owners.includes(card.owner))
    assert.ok(card.count > 0)
    assert.ok(card.images[0].startsWith('front/'))
    ids.add(indexCard(card).id)
  }
  assert.equal(ids.size, data.cards.length)
})

const sample = [
  { name: 'Urza’s Tower', type: 'Land', colors: '', usd: '12.00', finish: 'foil' },
  { name: 'Æther', type: 'Creature — Elf', colors: 'GU', usd: '2.00', finish: 'etched' },
  { name: 'No price', type: 'Instant', colors: 'U', usd: null, finish: 'nonfoil' },
].map((c) => indexCard({ set: 'xyz', edition: 'Test Set', text: 'Add mana', number: '5a', ...c }))
const names = (filter) => select(sample, { ...defaults, ...filter }).map((c) => c.name)

test('search handles punctuation, ligatures, rules text and collector numbers', () => {
  assert.deepEqual(names({ q: "urza's #5a mana" }), ['Urza’s Tower'])
  assert.deepEqual(names({ q: 'aether XYZ' }), ['Æther'])
})

test('color, type, finish and price filters combine', () => {
  assert.deepEqual(names({ color: 'C', type: 'Land' }), ['Urza’s Tower'])
  assert.deepEqual(names({ color: 'M', finish: 'etched' }), ['Æther'])
  assert.deepEqual(names({ color: 'UR', max: '2' }), ['Æther'])
  assert.deepEqual(names({ min: '0', max: '1' }), [])
})

test('prices sort numerically and unavailable stays last in both directions', () => {
  assert.deepEqual(names({ sort: 'low' }), ['Æther', 'Urza’s Tower', 'No price'])
  assert.deepEqual(names({ sort: 'high' }), ['Urza’s Tower', 'Æther', 'No price'])
})
