# Keep each token's alarm ids, so a trading bot can skip launches with the alarms you choose.
# Needs an API or Business key: https://novicheck.com/api
import os, time, requests

KEY = os.environ["NOVICHECK_KEY"]
# the alarm ids you skip: your own choice
SKIP = {"group", "selfprice", "bundle", "devbuy"}
alarms = {}  # token -> the alarm ids seen so far
since = -1

def flagged(token):
    """True when the token has one of your SKIP alarms."""
    return bool(alarms.get(token, set()) & SKIP)

while True:
    page = requests.get(
        "https://novicheck.com/api/v1/feed",
        params={"since": since},
        headers={"X-API-Key": KEY}, timeout=10).json()
    for ev in page["events"]:
        alarms[ev["token"]] = set(ev["all_alarms"])
    since = page["next"]
    # ...your bot calls flagged(token) before it acts
    time.sleep(2)
