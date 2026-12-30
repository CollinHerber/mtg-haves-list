export const colors = {
  W: 'White',
  U: 'Blue',
  B: 'Black',
  R: 'Red',
  G: 'Green',
  C: 'Colorless',
  M: 'Multicolor',
}
export const finishes = { nonfoil: 'Nonfoil', foil: 'Foil', etched: 'Etched foil' }
export const sorts = {
  high: 'Price: High to low',
  low: 'Price: Low to high',
  az: 'Name: A to Z',
  za: 'Name: Z to A',
  qty: 'Most copies',
  set: 'Set & number',
  mv: 'Mana value',
}
export const types = [
  'Artifact',
  'Battle',
  'Creature',
  'Enchantment',
  'Instant',
  'Land',
  'Planeswalker',
  'Sorcery',
  'Kindred',
  'Plane',
  'Scheme',
]
export const defaults = {
  q: '',
  color: '',
  set: '',
  type: '',
  rarity: '',
  finish: '',
  min: '',
  max: '',
  sort: 'high',
}
export const count = (n) => n.toLocaleString('en-US')
export const money = (n, currency = 'USD') =>
  n == null ? '—' : Number(n).toLocaleString('en-US', { style: 'currency', currency })
export const imageUrl = (path, size = 'grid') => 'https://cards.scryfall.io/' + size + '/' + path

const normalize = (s) =>
  s
    .toLowerCase()
    .normalize('NFD')
    .replace(/\p{M}|['’]/gu, '')
    .replaceAll('æ', 'ae')
const collator = new Intl.Collator('en', { numeric: true, sensitivity: 'base' })
const byName = (a, b) => collator.compare(a.name, b.name)
const bySet = (a, b) => collator.compare(a.edition, b.edition) || collator.compare(a.number, b.number)
const byPrice = (direction) => (a, b) => (a.usd == null) - (b.usd == null) || direction * (a.usd - b.usd)
const compare = {
  high: byPrice(-1),
  low: byPrice(1),
  az: byName,
  za: (a, b) => byName(b, a),
  qty: (a, b) => b.count - a.count,
  set: bySet,
  mv: (a, b) => a.mv - b.mv,
}

export function indexCard(c) {
  const id = [c.owner, c.set, c.number, c.finish, c.language, c.condition, +c.alter].join('-')
  const search = normalize(
    [c.name, c.type, c.edition, c.set, '#' + c.number, c.text, c.artist].join(' '),
  )
  return { ...c, id, search }
}

export function select(cards, filters) {
  const { q, color, set, type, rarity, finish, min, max, sort } = filters
  const terms = normalize(q).trim().split(/\s+/)
  const order = compare[sort] || byName
  return cards
    .filter(
      (c) =>
        (!set || c.set === set) &&
        (!rarity || c.rarity === rarity) &&
        (!type || c.type.split(' // ').some((face) => face.split(' — ')[0].split(' ').includes(type))) &&
        (!finish || c.finish === finish) &&
        (!color ||
          [...color].some((k) =>
            k === 'C' ? !c.colors : k === 'M' ? c.colors.length > 1 : c.colors.includes(k),
          )) &&
        (min === '' || (c.usd != null && +c.usd >= +min)) &&
        (max === '' || (c.usd != null && +c.usd <= +max)) &&
        terms.every((t) => c.search.includes(t)),
    )
    .sort((a, b) => order(a, b) || byName(a, b) || bySet(a, b))
}
