# novicheck

Python client for the [NoviCheck API](https://novicheck.com/api): live alarms for every new Pump.fun launch
(many wallets under one control, bundles at creation, big dev buys, volume bots, the creator selling and more), token cards with
real and fake volume, and labelled Solana wallets with evidence.

```sh
pip install novicheck
```

```python
from novicheck import Client, RugFilter

nc = Client(key="nc_...")                              # or set NOVICHECK_KEY; a free key works
card = nc.token("PASTE_A_PUMP_FUN_MINT")
print([f["label"] for f in card["flags"]])             # the token's alarms
print(nc.check(["12V72n2AMFag8PiqmuL4V96pLJf6b4i9yWJ95dRhThJj"])["results"])

skip, why = RugFilter(nc).should_skip("PASTE_A_PUMP_FUN_MINT")   # for a trading bot: leave it alone?

# with a paid key or the trial:
for ev in nc.feed():                                   # every new launch and new alarm, live
    print(ev["type"], ev["symbol"], [a["label"] for a in ev["alarms"]])
```

From 1 January 2027, 00:00 UTC, every call needs a key. A free one takes 10 seconds: send `/freekey` to [@novicheckRadarBot](https://t.me/novicheckRadarBot?start=freekey) on Telegram.
The free key: 100 token cards and 500 wallet checks a day, the feed 10 minutes late (`feed_demo()`). The live feed needs a paid
key; to try it, a free 3-day key is on [novicheck.com/api](https://novicheck.com/api).

Full reference: [novicheck.com/api.md](https://novicheck.com/api.md). MCP server for AI agents: `https://novicheck.com/mcp`.
Free use of the data needs the line "data: NoviCheck (novicheck.com)" where you show it. Information from the
blockchain, not investment advice. MIT licensed.
