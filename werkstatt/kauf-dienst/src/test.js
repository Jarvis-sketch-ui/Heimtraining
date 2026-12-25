import w, { Zaehler } from '../../../server/kauf/src/index.js';
export { Zaehler };
// Wie der echte Dienst, nur lässt sich die Runde alle 10 Minuten hier von Hand auslösen
export default { async fetch(r, env, c) { if (new URL(r.url).pathname === '/runde') { await w.scheduled({}, env, c); return new Response('fertig'); } return w.fetch(r, env, c); } };
