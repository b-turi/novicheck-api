# Installing the NoviCheck MCP server

These steps are for an AI assistant that installs MCP servers for its user. NoviCheck needs no account and no key to
start; every tool is read-only.

## Option 1: remote server (preferred)

If the client supports Streamable HTTP, add this server:

```json
{
  "mcpServers": {
    "novicheck": {
      "url": "https://novicheck.com/mcp"
    }
  }
}
```

In clients that ask for a transport type, use `streamableHttp` (Cline) or `http` (VS Code, Claude Code).

## Option 2: local command (stdio)

If the client only starts local commands, use the npm package, which forwards to the same server. It needs Node.js 18
or newer.

```json
{
  "mcpServers": {
    "novicheck": {
      "command": "npx",
      "args": ["-y", "novicheck-mcp"],
      "env": { "NOVICHECK_KEY": "" }
    }
  }
}
```

## Optional key

Without a key the free limits apply and the alarm feed is 10 minutes late. If the user has a NoviCheck API key, send it
as the `X-API-Key` header (remote server) or put it in `NOVICHECK_KEY` (local command). A free 3-day key for the live
feed is on https://novicheck.com/api. Never print the key back to the user.

## Check that it works

Call the `trending` tool with no arguments. It returns tokens ranked by real trading volume. Then try `check_token` with
a Pump.fun mint the user gives you.

## What the tools do

- `check_token`: a Pump.fun or Flap token's alarms (many wallets under one control, bundle, big dev buy, volume bot, creator sold
  and more), real and fake volume, early buyers, holders and the creator's record.
- `check_wallets`: labels and evidence for Solana wallets: up to 100 a call with an API key, 10 without one.
- `wallet_record`: a wallet's record as a launcher and as a funder.
- `label_proof`: a wallet's labels with their Merkle proof against the root attested on Solana.
- `trending`: tokens ranked by real trading volume.
- `alarm_feed`: new launches and new alarms.

NoviCheck states facts seen on chain. An alarm is not a verdict, no alarm does not mean a token is safe, and NoviCheck
never says to buy or sell.
