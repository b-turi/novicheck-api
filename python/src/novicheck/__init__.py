"""NoviCheck: live Pump.fun launch alarms, token cards and labelled Solana wallets, read from the chain.

    from novicheck import Client
    nc = Client()                                   # free: no key
    card = nc.token("PASTE_A_PUMP_FUN_MINT")        # alarms in card["flags"]
    labels = nc.check(["12V72n2AMFag8PiqmuL4V96pLJf6b4i9yWJ95dRhThJj"])

    nc = Client(key="nc_...")                       # or NOVICHECK_KEY; a free 3-day key: https://novicheck.com/api
    for event in nc.feed():                         # every new launch and every new alarm, live
        print(event["type"], event["symbol"], [a["label"] for a in event["alarms"]])

Docs: https://novicheck.com/api. Free use of the data needs the line "data: NoviCheck (novicheck.com)" where you show it.
Information from the blockchain, not investment advice.
"""
import os
import time

import requests

__version__ = "1.0.0"
__all__ = ["Client", "RugFilter", "NoviCheckError", "DEFAULT_SKIP"]

BASE = "https://novicheck.com/api/v1"
DEFAULT_SKIP = frozenset({"bundle", "group", "devbuy", "selfprice", "volume", "creator"})


class NoviCheckError(Exception):
    def __init__(self, status, message):
        super().__init__(f"{status}: {message}")
        self.status = status


class Client:
    def __init__(self, key=None, base=BASE, timeout=15):
        self.key = key or os.environ.get("NOVICHECK_KEY")
        self.base = base.rstrip("/")
        self.timeout = timeout
        self.http = requests.Session()
        self.http.headers["User-Agent"] = f"novicheck-python/{__version__}"
        if self.key:
            self.http.headers["X-API-Key"] = self.key

    def _get(self, path, **params):
        for _ in range(3):
            r = self.http.get(self.base + path, params={k: v for k, v in params.items() if v is not None}, timeout=self.timeout)
            if r.status_code == 429:
                time.sleep(min(float(r.headers.get("Retry-After", 2)), 30))
                continue
            if r.status_code >= 400:
                try:
                    msg = r.json().get("error") or r.json().get("detail") or r.text
                except ValueError:
                    msg = r.text
                raise NoviCheckError(r.status_code, str(msg)[:300])
            return r.json()
        raise NoviCheckError(429, "Busy: try again in a minute")

    def token(self, address):
        """A Pump.fun (Solana) or Flap (BNB Chain) token's card: flags (the alarms), real and fake volume, holders..."""
        return self._get(f"/token/{address}")

    def check(self, wallets):
        """Labels of Solana wallets, each with its evidence: up to 100 a call with a key, 10 without one."""
        if isinstance(wallets, str):
            wallets = [wallets]
        return self._get("/check", wallets=",".join(wallets))

    def wallet(self, address):
        """A wallet's record as a Pump.fun launcher and as a funder (30 days)."""
        return self._get(f"/wallet/{address}")

    def proof(self, address):
        """A wallet's labels with their Merkle proof against the root attested on Solana."""
        return self._get(f"/proof/{address}")

    def trending(self, venue="pump", window="5m", limit=30):
        """Tokens ranked by real volume (the creator, creation-block buyers and volume bots left out)."""
        return self._get("/trending", venue=venue, window=window, limit=limit)

    def list(self, label=None):
        """The NoviCheck list: every labelled wallet with its evidence."""
        return self._get("/list", label=label)

    def receipt(self, token, post):
        """What a token's wallets did before and after an X post about it."""
        return self._get("/receipt", token=token, post=post)

    def feed_demo(self):
        """The feed's shape, 10 minutes late, free."""
        return self._get("/feed/demo")

    def feed(self, since=-1, every=2.0):
        """Yields every new launch and every new alarm, live (needs a key). since=-1 starts from now."""
        if not self.key:
            raise NoviCheckError(401, "The live feed needs a key: a free 3-day key is on https://novicheck.com/api")
        while True:
            try:
                page = self._get("/feed", since=since)
            except requests.RequestException:
                time.sleep(5)
                continue
            yield from page["events"]
            since = page["next"]
            time.sleep(every)


class RugFilter:
    """Which launches a trading bot should leave alone: alarms on your skip list. It never says buy."""

    def __init__(self, client=None, skip=DEFAULT_SKIP):
        self.client = client or Client()
        self.skip = set(skip)
        self._last = 0.0

    def should_skip(self, mint):
        """(True, [labels]) when the token has an alarm on your skip list, else (False, [])."""
        if not self.client.key:
            wait = 1.05 - (time.time() - self._last)
            if wait > 0:
                time.sleep(wait)
            self._last = time.time()
        hit = [f for f in self.client.token(mint).get("flags") or [] if f["id"] in self.skip]
        return bool(hit), [f["label"] for f in hit]
