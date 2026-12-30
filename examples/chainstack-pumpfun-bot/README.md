# NoviCheck pre-buy check for the Chainstack pump.fun bot

A check for the `filters.checks` hook of [chainstacklabs/pumpfun-bonkfun-bot](https://github.com/chainstacklabs/pumpfun-bonkfun-bot). Just before the bot buys, it asks NoviCheck about the coin and skips it when the coin has an alarm on your list.

The bot's own `top_holders` counts wallets. This one also catches many wallets under one control (they signed transactions together), wallets that bought in the block the coin was created, and more.

## Set it up

1. Save [novicheck_check.py](novicheck_check.py) next to the bot's `bots/` folder.
2. Add it to your bot's YAML:

```yaml
filters:
  checks:
    - module: novicheck_check:NoviCheck
      budget: 6
      # skip: ["group", "bundle", "holders"]   # your own list, instead of the default one
      # required: true                         # skip the coin when NoviCheck can't answer (default: buy anyway)
```

The bot needs no new dependency. The check sends the coin's address and your NoviCheck key, nothing about your wallet.

## Keys

| | Cards a day | How |
|---|---|---|
| Free key | 100 | `/freekey` to [@novicheckRadarBot](https://t.me/novicheckRadarBot?start=freekey) on Telegram |
| Paid key | no daily limit | [novicheck.com/api](https://novicheck.com/api) |

From 1 January 2027, 00:00 UTC, every call needs a key. Put it in the `NOVICHECK_API_KEY` environment variable. Without one the check is undecided, and the bot buys unless you set `required: true`.

## What to expect

- **Not for block-0 sniping.** The first card of a coin seconds old takes about 2 to 5 seconds. Use it with `entry: migration`, or with `extreme_fast_mode: false` and `wait_after_creation`.
- **Pump.fun coins only.** For any other launchpad the check is undecided, and the bot buys unless you set `required: true`.
- **What the default list skips:** on NoviCheck's Hot list on 17 December 2026, 5 of 14 graduated coins and 11 of 16 coins still on the curve. A small sample, not a promise about results.
- The default list leaves out `volume`, `creator` and `early`, which many launches have. Add them if you want a stricter filter. Every alarm: [novicheck.com/api#alarms](https://novicheck.com/api#alarms).

Tested with the bot at commit `f09189f`. An alarm is a fact seen on chain. No alarm does not mean a coin is safe, and nothing here is advice to buy or sell.
