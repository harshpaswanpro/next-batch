// The same model as src/bake/model.py. tests/test_bake.py checks that both give the same order.
export const RULES = ['booked', 'truck', 'oven', 'plan']
const imul = Math.imul, rng = s => { s = s >>> 0; return () => { s = s + 0x6D2B79F5 >>> 0; let t = imul(s ^ s >>> 15, s | 1); t = (t ^ t + imul(t ^ t >>> 7, t | 61)) >>> 0; return ((t ^ t >>> 14) >>> 0) / 4294967296 } }
export function catalogue(c) { const u = rng(15); return Array.from({ length: c.catalogue }, (_, id) => ({ id, oven: c.oven[Math.floor(u() * c.oven.length)], egg: u() < c.egg, nuts: u() < c.nuts, cocoa: u() < c.cocoa })) }
export function night(c, day) {
  const u = rng(day * 104729 + 5), cat = catalogue(c), seen = new Set(), out = [], [lo, hi] = c.minutes
  while (out.length < c.runs) { const p = Math.floor(u() * cat.length); if (seen.has(p)) continue; seen.add(p); let v = u(), t = 0; while (v >= c.trucks[t][1] && t < c.trucks.length - 1) v -= c.trucks[t++][1]; out.push({ ...cat[p], n: out.length, long: lo + Math.floor(u() * (hi - lo + 1)), truck: t, due: (c.trucks[t][0] - c.start + 24) % 24 * 60 }) }
  return out
}
export function change(c, a, b) { if (!a) return [0, 0, 0]; const d = (b.oven - a.oven) / 10; return [c.base, d > 0 ? d * c.heat : -d * c.cool, a.egg && !b.egg || a.nuts && !b.nuts ? c.wash : a.cocoa && !b.cocoa ? c.wipe : 0] }
const gap = (c, a, b) => { const [t, o, k] = change(c, a, b); return t + Math.max(o, k) }
function improve(c, order) {
  const m = order.length, G = order.map(a => order.map(b => gap(c, a, b))), long = order.map(x => x.long), due = order.map(x => x.due)
  const cost = o => { let t = 0, late = 0, last = -1; for (const x of o) { t += (last < 0 ? 0 : G[last][x]) + long[x]; if (t > due[x]) late += c.late_cost + (t - due[x]); last = x } return t + late }
  let o = order.map((_, i) => i), best = cost(o)
  for (;;) { let move = null; for (let i = 0; i < m; i++) { const rest = o.filter((_, k) => k !== i); for (let j = 0; j < m; j++) { if (j === i) continue; const q = rest.slice(); q.splice(j, 0, o[i]); const v = cost(q); if (v < best - 1e-6) { best = v; move = q } } } if (!move) return [o.map(i => order[i]), best]; o = move }
}
const by = (...f) => (a, b) => { for (const g of f) { const d = g(a) - g(b); if (d) return d } return 0 }, dirt = x => x.egg + 2 * x.nuts, n = x => x.n, due = x => x.due, oven = x => x.oven
export function plan(c, day, rule) {
  const r = night(c, day); if (rule === 'booked') return r; if (rule === 'truck') return r.sort(by(due, n)); if (rule === 'oven') return r.sort(by(oven, n))
  const a = improve(c, [...r].sort(by(due, dirt, oven, n))), b = improve(c, [...r].sort(by(dirt, oven, n))); return a[1] <= b[1] ? a[0] : b[0]
}
export function times(c, order) { let t = 0, last = null; return order.map(x => { const why = change(c, last, x), g = gap(c, last, x), begin = t + g, end = begin + x.long; const s = { n: x.n, gap: g, why, from: t, begin, end, late: end > x.due }; t = end; last = x; return s }) }
export function score(c, rule) { let lost = 0, late = 0, wash = 0, end = 0; for (let d = 1; d <= c.days; d++) { const s = times(c, plan(c, d, rule)); for (const x of s) { lost += x.gap; late += x.late; wash += x.why[2] === c.wash } end += s.at(-1).end } const k = c.days; return { lost_hours: lost / k / 60, on_time: 100 * (1 - late / k / c.runs), washes: wash / k, end_hours: end / k / 60 } }
