# The live alarm feed: every new Pump.fun launch with its alarms, then each new alarm.
# Needs an API or Business key: https://novicheck.com/api
# Run: NOVICHECK_KEY=... python feed.py
import os, time, requests

KEY = os.environ["NOVICHECK_KEY"]
since = -1  # -1: start from now, no backlog

while True:
    r = requests.get("https://novicheck.com/api/v1/feed",
                     params={"since": since},
                     headers={"X-API-Key": KEY}, timeout=10)
    r.raise_for_status()
    page = r.json()
    for ev in page["events"]:
        alarms = [a["label"] for a in ev["alarms"]]
        print(ev["type"], ev["symbol"], ev["token"], alarms)
    since = page["next"]
    time.sleep(2)
