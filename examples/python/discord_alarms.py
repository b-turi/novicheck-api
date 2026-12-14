# Post each new alarm to a Discord channel through a webhook.
# Needs an API or Business key: https://novicheck.com/api
# Run: NOVICHECK_KEY=... DISCORD_WEBHOOK_URL=... python discord_alarms.py
import os, time, requests

KEY = os.environ["NOVICHECK_KEY"]
HOOK = os.environ["DISCORD_WEBHOOK_URL"]
since = -1

while True:
    page = requests.get(
        "https://novicheck.com/api/v1/feed",
        params={"since": since},
        headers={"X-API-Key": KEY}, timeout=10).json()
    for ev in page["events"]:
        name = ev["symbol"] or ev["token"][:6]
        link = "https://novicheck.com/t/" + ev["token"]
        for a in ev["alarms"]:
            text = f"${name}: {a['label']}\n{link}"
            requests.post(HOOK, json={"content": text})
            # Discord takes about 5 posts in 2 seconds
            time.sleep(0.5)
    since = page["next"]
    time.sleep(3)
