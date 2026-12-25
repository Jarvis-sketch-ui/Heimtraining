import w, { Zaehler } from '../../../server/ki/src/index.js';
export { Zaehler };
let letzte = null;
export default { async fetch(r, env) {
  if (new URL(r.url).pathname === '/letzte') return Response.json(letzte);
  const AI = { async run(m, o) { letzte = { m, o }; const f = o.messages.at(-1).content;
    if (/KONTINGENT/.test(f)) throw new Error('4006: you have used up your daily free allocation of 10,000 neurons');
    if (/AUSFALL/.test(f) || (/ERSATZ/.test(f) && m.includes('gemma'))) throw new Error('InferenceUpstreamError');
    const T = ['Ja, aber ', 'locker. Du hast **7,1 Stunden** geschlafen', ', das ist für dich', ' zu wenig.\n- Zwei Sätze weniger\n- Heute früher ins Bett', ' (Ä ö ü ß)'];
    const e = new TextEncoder(); return new ReadableStream({ async start(c) { let all = ''; for (const t of T) all += 'data: ' + JSON.stringify(m.includes('gemma') ? { choices: [{ delta: { content: t, reasoning_content: null } }] } : { response: t }) + '\n\n'; all += 'data: [DONE]\n\n'; const b = e.encode(all); for (let i = 0; i < b.length; i += 37) { c.enqueue(b.slice(i, i + 37)); await new Promise(z => setTimeout(z, 25)); } c.close(); } }); } };
  return w.fetch(r, { ...env, AI });
} };
