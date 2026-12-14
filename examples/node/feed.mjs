// The live alarm feed in Node 18+. Needs an API or Business key: https://novicheck.com/api
// Run: NOVICHECK_KEY=... node feed.mjs
const KEY = process.env.NOVICHECK_KEY;
let since = -1; // -1: start from now, no backlog

for (;;) {
  const r = await fetch(`https://novicheck.com/api/v1/feed?since=${since}`, {
    headers: { "X-API-Key": KEY },
  });
  const page = await r.json();
  for (const ev of page.events) {
    console.log(ev.type, ev.symbol, ev.token, ev.alarms.map((a) => a.label));
  }
  since = page.next;
  await new Promise((ok) => setTimeout(ok, 2000));
}
