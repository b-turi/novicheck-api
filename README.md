# NoviCheck API and MCP server

[![NoviCheck MCP server](https://glama.ai/mcp/servers/b-turi/novicheck-api/badges/score.svg)](https://glama.ai/mcp/servers/b-turi/novicheck-api) [![NoviCheck MCP connector](https://glama.ai/mcp/connectors/com.novicheck/radar/badges/score.svg)](https://glama.ai/mcp/connectors/com.novicheck/radar)

Live rug alarms for every new Pump.fun launch, token cards with real and fake volume, and labelled Solana wallets (many wallets under one control, creation-block buyers, volume bots, serial launchers and more), read straight from the chain.

- Website and live radar: https://novicheck.com
- API page, pricing and keys: https://novicheck.com/api
- Full reference: [Markdown](https://novicheck.com/api.md) · [OpenAPI 3.1](https://novicheck.com/openapi.json) · [llms-full.txt](https://novicheck.com/llms-full.txt)
- MCP server (Streamable HTTP): `https://novicheck.com/mcp`, in the official MCP Registry as `com.novicheck/radar`
- Free 3-day key for the live feed, no card, no account: https://novicheck.com/api
- Packages: `pip install novicheck` (Python client and rug filter) · `npx novicheck-mcp` (the MCP server over stdio)

This repository holds the docs, the OpenAPI spec, the MCP registry entry and runnable examples. The service itself runs at novicheck.com.

## What it is for

- A sniper or trading bot skips a new Pump.fun launch when many of its buyers are under one control, when it has a bundle, a volume bot or more, before it buys.
- A copy-trading bot or a wallet tracker checks wallets against the NoviCheck list (up to 100 a call).
- A terminal, a screener or a Telegram/Discord bot shows a token's alarms and how much of its volume is real.
- A trending list ranks tokens by real volume, with the creator, creation-block buyers, volume bots and looping wallets left out.
- An AI agent answers "is this Pump.fun token a rug?" with facts from the chain, through the MCP server.

## Use it from an AI agent (MCP)

From 1 January 2027, 00:00 UTC, every call needs a key. A free one takes 10 seconds: send `/freekey` to [@novicheckRadarBot](https://t.me/novicheckRadarBot?start=freekey) on Telegram. Claude Code:

```sh
claude mcp add --transport http novicheck https://novicheck.com/mcp --header "X-API-Key: $NOVICHECK_KEY"
```

Cursor (`~/.cursor/mcp.json`):

```json
{
  "mcpServers": {
    "novicheck": {
      "url": "https://novicheck.com/mcp",
      "headers": { "X-API-Key": "<your key>" }
    }
  }
}
```

VS Code (`.vscode/mcp.json`):

```json
{
  "servers": {
    "novicheck": {
      "type": "http",
      "url": "https://novicheck.com/mcp",
      "headers": { "X-API-Key": "<your key>" }
    }
  }
}
```

A free key works for every tool; the alarm feed is live with a paid key or the trial.

Clients that only run local (stdio) servers, such as Claude Desktop, use the npm package [`novicheck-mcp`](https://www.npmjs.com/package/novicheck-mcp), which forwards to the same server:

```json
{
  "mcpServers": {
    "novicheck": { "command": "npx", "args": ["-y", "novicheck-mcp"], "env": { "NOVICHECK_KEY": "<your key>" } }
  }
}
```

Six read-only tools:

| Tool | What it returns |
|---|---|
| `check_token` | A Pump.fun or Flap token's alarms (many wallets under one control, bundles, dev sells and more), real and fake volume, early buyers, holders and creator record (the card without its chart series). |
| `check_wallets` | Labels and evidence for Solana wallets: up to 100 a call. |
| `wallet_record` | A wallet's record as a launcher and as a funder. |
| `label_proof` | A wallet's labels with their Merkle proof against the root attested on Solana. |
| `trending` | Tokens ranked by real trading volume (pump or flap, 1 to 60 minutes). |
| `alarm_feed` | New launches and new alarms: live with an API key, 10 minutes late without one. |

### As an agent skill

[skills/novicheck/SKILL.md](skills/novicheck/SKILL.md) teaches an agent when to call NoviCheck and how to read the
answer (alarm ids, wallet labels, "no alarm does not mean safe"). Install it with `npx skills add b-turi/novicheck-api`,
or copy the folder into your agent's skills directory (for Claude Code: `~/.claude/skills/`).

### As a Claude Code plugin

This repository is also a Claude Code plugin marketplace: one install adds the MCP server and the skill.

```bash
claude plugin marketplace add b-turi/novicheck-api
claude plugin install novicheck@novicheck
```

### Try it on Glama

NoviCheck is listed on Glama as an [MCP server](https://glama.ai/mcp/servers/b-turi/novicheck-api) and as a
[connector](https://glama.ai/mcp/connectors/com.novicheck/radar). There you can browse the six tools and their quality
score, and test the server online in the [MCP Inspector](https://glama.ai/mcp/inspector) before you add it to a client.
AI assistants that install servers for you (Cline and others) can follow [llms-install.md](llms-install.md).

## Use it from Python

The [`novicheck`](https://pypi.org/project/novicheck/) package wraps the API and has the rug filter built in:

```sh
pip install novicheck
```

```python
from novicheck import Client, RugFilter

skip, why = RugFilter(Client()).should_skip("<mint>")
```

## Use it over HTTP

Base URL `https://novicheck.com/api/v1`. Send your key as the `X-API-Key` header. From 1 January 2027, 00:00 UTC, every call needs a key. A free one takes 10 seconds: send `/freekey` to [@novicheckRadarBot](https://t.me/novicheckRadarBot?start=freekey) on Telegram.

| Endpoint | What it returns | Key |
|---|---|---|
| `GET /api/v1/feed` | The live alarm feed: every new Pump.fun launch with its alarms, then every new alarm | API or Business |
| `GET /api/v1/feed/demo` | The feed's shape, 10 minutes late | any, the free one too |
| `GET /api/v1/token/{address}` | A token's card: alarms, real and fake volume, early buyers, holders, the creator's record | any, the free one too |
| `GET /api/v1/check` | Labels of Solana wallets, each with its evidence: up to 100 a call | any, the free one too |
| `GET /api/v1/list` | The NoviCheck list: every labelled wallet with its evidence | any, the free one too |
| `GET /api/v1/wallet/{address}` | A wallet's record as a Pump.fun launcher and as a funder | any, the free one too |
| `GET /api/v1/proof/{address}` | A wallet's labels with their Merkle proof against the root attested on Solana | any, the free one too |
| `GET /api/v1/trending` | Tokens ranked by real trading volume (wash trading left out) | any, the free one too |
| `GET /api/v1/receipt` | An X post's receipt: what a token's wallets did before and after the post | any, the free one too |

Try it now:

```sh
curl -s -H "X-API-Key: $NOVICHECK_KEY" "https://novicheck.com/api/v1/check?wallets=12V72n2AMFag8PiqmuL4V96pLJf6b4i9yWJ95dRhThJj"
```

## Examples

| File | What it does | Key |
|---|---|---|
| [examples/python/feed.py](examples/python/feed.py) | Prints every new launch and alarm from the live feed | API or Business |
| [examples/node/feed.mjs](examples/node/feed.mjs) | The same in Node 18+ | API or Business |
| [examples/python/skip_flagged.py](examples/python/skip_flagged.py) | Keeps the alarms per token, so a trading bot can skip flagged launches | API or Business |
| [examples/python/discord_alarms.py](examples/python/discord_alarms.py) | Posts each new alarm to a Discord channel | API or Business |
| [examples/python/check_and_verify.py](examples/python/check_and_verify.py) | Checks wallets and verifies a label against the root attested on Solana | any, the free one too |
| [examples/chainstack-pumpfun-bot](examples/chainstack-pumpfun-bot) | A pre-buy check for [Chainstack's pump.fun bot](https://github.com/chainstacklabs/pumpfun-bonkfun-bot): skips coins with the alarms you choose | any, the free one too |
| [b-turi/pump-fun-rug-filter](https://github.com/b-turi/pump-fun-rug-filter) | A drop-in rug filter for Pump.fun trading bots (Python): skip launches with the alarms you choose | any; paid for live |

## Plans

| Plan | Price | Token cards | Wallet checks | Alarm feed | Use of the data |
|---|---|---|---|---|---|
| Free | $0, with a free key (`/freekey` on Telegram) | up to 1 a second, 100 a day | 500 a day | demo (10 minutes late) | yes, with "data: NoviCheck (novicheck.com)" |
| API | $39 in USDC or 2,500 Telegram Stars, 30 days; or $399 in USDC for a year | up to 2 a second in bursts, ahead of free calls | 100,000 a day | live | in your own bot, app or site |
| Business | $199 in USDC or 10,000 Telegram Stars, 30 days; or $1,999 in USDC for a year | up to 5 a second in bursts, ahead of free calls | 1,000,000 a day | live | yes, and you may pass the data on |

Paid keys come first for token cards; the rates are the most a key may ask for, in bursts. If paid keys start to wait, new keys stop selling (a waiting list) rather than slow down the keys already sold.

Two ways. On https://novicheck.com/api, with no account and no Telegram: pay in USDC on Solana from a wallet such as Phantom; the key shows on the page a minute after, with a private link that renews or replaces it. Or send /api to @novicheckRadarBot in Telegram (https://t.me/novicheckRadarBot?start=api) and pay in Telegram Stars or USDC. Each payment adds 30 days; on the page, USDC also pays a whole year at once (about two months free).

## Terms in short

- Free use needs the line "data: NoviCheck (novicheck.com)" where you show the data. Business may pass the data on.
- Every alarm and label is a fact seen on chain, not a judgement of anyone and never advice to buy or sell. No alarm does not mean safe.
- A wallet listed by mistake: send `/delist <wallet>` with the reason to [@novicheckRadarBot](https://t.me/novicheckRadarBot).

## License

The docs and examples in this repository are MIT licensed. The data the API returns follows the terms above.
