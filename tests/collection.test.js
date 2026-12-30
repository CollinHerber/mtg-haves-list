import { readFileSync } from 'node:fs'
import { test } from 'node:test'
import assert from 'node:assert/strict'
import { indexCard, select, defaults } from '../src/catalog.js'

const inventory = readFileSync('collection.jsonl', 'utf8')
  .trim()
  .split('\n')
  .map((line) => JSON.parse(line))
const data = JSON.parse(readFileSync('public/cards.json', 'utf8'))

test('published cards correspond to the public inventory', () => {
  const ids = new Set()
  assert.equal(inventory.length, data.cards.length)
  assert.match(data.date, /^\d{4}-\d{2}-\d{2}$/)
  for (const [i, row] of inventory.entries()) {
    assert.deepEqual(Object.keys(row).sort(), [
      'alter',
      'condition',
      'count',
      'finish',
      'language',
      'name',
      'number',
      'set',
    ])
    const card = data.cards[i]
    for (const key in row) assert.equal(card[key], row[key])
    assert.ok(row.count > 0)
    assert.match(card.images[0], /^front\//)
    ids.add(indexCard(card).id)
  }
  assert.equal(ids.size, inventory.length)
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
