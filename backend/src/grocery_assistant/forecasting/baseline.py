from collections.abc import Iterable
from dataclasses import dataclass
from datetime import date, timedelta
from itertools import pairwise
from statistics import median


@dataclass(frozen=True)
class RestockEstimate:
    interval_days: float
    last_purchase: date
    next_purchase: date


def estimate_restock(purchase_dates: Iterable[date]) -> RestockEstimate | None:
    dates = sorted(set(purchase_dates))
    if len(dates) < 2:
        return None

    interval = median((later - earlier).days for earlier, later in pairwise(dates))
    return RestockEstimate(
        interval_days=interval,
        last_purchase=dates[-1],
        next_purchase=dates[-1] + timedelta(days=round(interval)),
    )
