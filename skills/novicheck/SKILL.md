---
name: novicheck
description: Check a Pump.fun (Solana) or Flap (BNB Chain) token, or Solana wallets, for on-chain rug signals with NoviCheck. Use when the user asks whether a memecoin is a rug or bundled, whether many of a token's wallets are under one control, who is behind its buys, whether a wallet is a sniper, bundler, volume bot or serial launcher, or wants tokens ranked by real (not bot) volume. Read-only; needs an API key, a free one takes 10 seconds on Telegram.
---

# NoviCheck: on-chain rug signals for Pump.fun and Flap

NoviCheck reads every Pump.fun (Solana) and Flap (BNB Chain) launch straight from the chain. It reports facts, never advice: an alarm means a fact was seen on chain; **no alarm does not mean a token is safe**.

## When to use

- "Is this Pump.fun / Flap token a rug?", "Are many of its wallets under one control?", "Was it bundled?", "Did the dev sell?", "How much of its volume is real?"
- "Is this wallet a sniper / bundler / volume bot / serial launcher?" (Solana wallets, up to 100 at a time)
- "What is trending on Pump.fun by real volume?"

## How to call it

Prefer the MCP server if the client has it: `https://novicheck.com/mcp` (Streamable HTTP, the key in the `X-API-Key` header). Tools, all read-only: `check_token`, `check_wallets`, `wallet_record`, `label_proof`, `trending`, `alarm_feed`. To add it in Claude Code: `claude mcp add --transport http novicheck https://novicheck.com/mcp --header "X-API-Key: $NOVICHECK_KEY"`.

The key: from 1 January 2027, 00:00 UTC, every call needs one. If the user has none, a free key takes 10 seconds: they send `/freekey` to https://t.me/novicheckRadarBot on Telegram. Never print the key.

Otherwise use the REST API (base `https://novicheck.com/api/v1`, JSON):

| Need | Call |
|---|---|
| One token's card: alarms (`flags`), real and fake volume, early buyers, holders, creator record | `GET /token/{address}` (Pump.fun mint, or a Flap `0x…` address) |
| Labels for Solana wallets, with evidence (up to 100 a call) | `GET /check?wallets=addr1,addr2,…` |
| A wallet's record as launcher and funder | `GET /wallet/{address}` |
| Tokens ranked by real volume | `GET /trending?venue=pump&window=5m&limit=30` (`venue=flap` for BNB Chain) |
| Recent launches and alarms (10 minutes late) | `GET /feed/demo` |

Example:

```bash
curl -s -H "X-API-Key: $NOVICHECK_KEY" "https://novicheck.com/api/v1/token/<mint>" | jq '{name, mcap_usd, flags, real_volume, fake_volume}'
```

With a free key: 100 token cards a day, up to 1 a second, and 500 wallet checks a day. On a `429`, wait the `Retry-After` seconds. A paid key raises the limits and makes the alarm feed live: https://novicheck.com/api.

## Reading the answer

Token alarm ids (`flags[].id`; each has a `level` and a plain-English `label`, quote the label):

- danger: `group` (wallets under one control bought a big share), `bundle` (3+ wallets bought in the creation block), `volume` (a known volume bot, Pump.fun's Mayhem agent or a looping wallet trades it), `selfprice` (pool filled in the launch second), `devbuy` (creator bought half the supply or more), `funderbuy` / `fundersold` (the wallet that funded the launch wallet bought 1%+ / sold 10%+ of it), `holders`, `split`, `moved`
- warning: `creator` (the creator sold), `early` (half or more of the first-30-second buys sold), `top10`, `serial`, `copycat`, `reused`, `funder`, `tax` (Flap buy or sell tax of 5% or more)

Wallet label ids: `launch_block_buyer`, `one_control`, `volume_bot`, `serial_launcher`, `launch_service`, `launcher_funder`, `busy_funder`. Each label carries its evidence; `label_proof` (or `GET /proof/{address}`) returns a Merkle proof against a root attested on Solana.

## Rules

- State what the data shows, with numbers from the answer. Do not tell the user to buy or sell.
- Say "no alarm was seen" rather than "safe".
- Link the token's public card so the user can check: `https://novicheck.com/t/<address>`.
- If you show the data to others, credit it: "data: NoviCheck (novicheck.com)".
- Method for every alarm and label: https://novicheck.com/methodology
