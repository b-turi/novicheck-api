# novicheck-mcp

The [NoviCheck](https://novicheck.com/api) MCP server for clients that start a local command. Six read-only tools:
a Pump.fun or Flap token's alarms (`check_token`), labels for Solana wallets (`check_wallets`, up to 100 a call with an API key, 10 without one), a wallet's
record (`wallet_record`), a label's proof on Solana (`label_proof`), tokens by real volume (`trending`) and the alarm
feed (`alarm_feed`).

In Claude Desktop, add it to `claude_desktop_config.json` (Settings, Developer, Edit Config) and restart the app:

```json
{
  "mcpServers": {
    "novicheck": { "command": "npx", "args": ["-y", "novicheck-mcp"], "env": { "NOVICHECK_KEY": "" } }
  }
}
```

No key needed to start. `NOVICHECK_KEY` makes the alarm feed live and raises the limits; a free 3-day key is on
[novicheck.com/api](https://novicheck.com/api). Clients that speak Streamable HTTP can use `https://novicheck.com/mcp` directly.
Listed in the official MCP Registry as `com.novicheck/radar`. For Python there is `pip install novicheck`, a client with a
rug filter ([on PyPI](https://pypi.org/project/novicheck/)).

Information from the blockchain, not investment advice. MIT licensed.
