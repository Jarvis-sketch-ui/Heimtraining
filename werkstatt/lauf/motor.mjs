// Holt den Lauf-Motor (LM) und das Strecken-Format (RTE) direkt aus index.html, damit es nur eine Fassung gibt.
import fs from 'fs'; import path from 'path'; import { fileURLToPath } from 'url';
export const HIER = path.dirname(fileURLToPath(import.meta.url)); const s = fs.readFileSync(path.join(HIER, '../../index.html'), 'utf8');
const a = s.indexOf('/* ---------- Lauf-Motor'), b = s.indexOf('const RTK = ', a); if (a < 0 || b < 0) throw new Error('Lauf-Motor in index.html nicht gefunden');
export const { LM, RTE } = new Function(s.slice(a, b) + ';return { LM, RTE };')();
