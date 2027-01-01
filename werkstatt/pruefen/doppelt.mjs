// Sucht Knopf-Aktionen (Object.assign(A, {…}) und const A = {…}), die es zweimal gibt: Die spätere überschreibt die frühere still.
import fs from 'node:fs'; import { createRequire } from 'node:module'; const acorn = createRequire(import.meta.url)('acorn');
const h = fs.readFileSync(new URL('../../index.html', import.meta.url), 'utf8'); let schlecht = 0; const wo = new Map();
for (const m of h.matchAll(/<script>([\s\S]*?)<\/script>/g)) {
  const ab = h.slice(0, m.index).split('\n').length - 1, t = acorn.parse(m[1], { ecmaVersion: 2024, locations: true }), nimm = o => { for (const p of o.properties || []) { if (!p.key) continue; const k = p.key.name || p.key.value, z = p.loc.start.line + ab; if (wo.has(k)) { schlecht++; console.log(`FEHLER Aktion „${k}“ doppelt: Zeile ${wo.get(k)} und ${z}`); } wo.set(k, z); } };
  (function geh(n) { if (!n || typeof n !== 'object') return; if (Array.isArray(n)) return n.forEach(geh); if (n.type === 'VariableDeclarator' && n.id.name === 'A' && n.init && n.init.type === 'ObjectExpression') nimm(n.init); if (n.type === 'CallExpression' && n.callee.property && n.callee.property.name === 'assign' && n.arguments[0] && n.arguments[0].name === 'A') n.arguments.slice(1).forEach(nimm); for (const k in n) if (k !== 'loc') geh(n[k]); })(t);
}
console.log(`${wo.size} Aktionen, ${schlecht} doppelt`); process.exit(schlecht ? 1 : 0);
