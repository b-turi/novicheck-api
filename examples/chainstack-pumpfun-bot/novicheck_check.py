"""A NoviCheck pre-buy check for chainstacklabs/pumpfun-bonkfun-bot: skip coins that have alarms you choose.

Save this file next to the bot's `bots/` folder and list it in the bot's YAML:

    filters:
      checks:
        - module: novicheck_check:NoviCheck
          budget: 6

It reads one token card from https://novicheck.com/api/v1/token/{mint}: facts seen on chain, never advice to buy or sell.
Needs a key in the NOVICHECK_API_KEY variable (from 1 January 2027, 00:00 UTC, without exception): a free one gives 100 cards a day,
/freekey to @novicheckRadarBot on Telegram.
MIT licence. Docs: https://novicheck.com/api.md
"""

from __future__ import annotations

import os
from typing import TYPE_CHECKING

import aiohttp
from trading.checks import CheckContext, CheckUnavailable, PreBuyCheck
from utils.logger import get_logger

if TYPE_CHECKING:
    from interfaces.core import TokenInfo

CARD = "https://novicheck.com/api/v1/token/"
KEYS = "https://novicheck.com/api"

#: Who really holds the coin. Left out because they are common: `volume` (bots trade it), `creator` (the creator's
#: wallet sold), `early` (early buyers sold). Every id: https://novicheck.com/api#alarms
DEFAULT_SKIP = (
    "group",  # wallets that signed transactions together bought a big share
    "bundle",  # 3 or more wallets bought in the creation block
    "devbuy",  # the creator bought half the supply or more at launch
    "selfprice",  # its pool was filled in the launch second
    "funderbuy",  # the wallet that paid for the launch wallet bought 1% or more
    "fundersold",  # that wallet is selling
    "holders",  # 3 wallets or fewer hold 80% or more
    "split",  # several big holders with exactly the same amount
    "moved",  # the creator moved 5% or more to other wallets without selling
    "pulled",  # its pool was emptied
)

logger = get_logger(__name__)


class NoviCheck(PreBuyCheck):
    """Skip a coin when its NoviCheck card has an alarm on the skip list.

    It runs just before the buy. The first card of a coin seconds old takes about 2 to 5 seconds, so it suits
    `entry: migration` and buys that wait after creation, not block-0 sniping. A coin NoviCheck does not cover (it reads
    Pump.fun), a busy answer or a used-up daily limit leaves the check undecided, and the bot's `required` setting decides.

    Args:
        skip: Alarm ids that skip a coin; a list replaces DEFAULT_SKIP
        api_key: Better left to the NOVICHECK_API_KEY variable
    """

    name = "novicheck"
    reads_chain = True
    required_by_default = False

    def __init__(self, skip: list[str] | None = None, api_key: str | None = None) -> None:
        if skip is not None and (not isinstance(skip, list) or not skip or not all(isinstance(i, str) for i in skip)):
            raise ValueError(f"skip must be a list of alarm ids, not {skip!r}")
        self.skip = frozenset(skip if skip is not None else DEFAULT_SKIP)
        self.headers = {"User-Agent": "novicheck-chainstack-check/1.0"}
        if key := api_key or os.environ.get("NOVICHECK_API_KEY"):
            self.headers["X-API-Key"] = key
        self._told: set[int] = set()

    async def check(self, coin: TokenInfo, ctx: CheckContext) -> str | None:
        async with (
            aiohttp.ClientSession(headers=self.headers) as session,
            session.get(f"{CARD}{coin.mint}") as answer,
        ):
            if answer.status != 200:
                self._tell(answer.status)
                raise CheckUnavailable
            card = await answer.json()
        hits = [f["label"] for f in card.get("flags") or [] if f["id"] in self.skip]
        return "; ".join(hits) or None

    def _tell(self, status: int) -> None:
        """Say once why cards are missing: the bot logs only that the check could not decide."""
        why = {
            401: f"NOVICHECK_API_KEY needs a key that runs, a free one is enough: {KEYS}",
            429: f"the card limit is reached, or NoviCheck is busy; free and paid keys: {KEYS}",
        }.get(status)
        if why and status not in self._told:
            self._told.add(status)
            logger.warning("NoviCheck: %s", why)
