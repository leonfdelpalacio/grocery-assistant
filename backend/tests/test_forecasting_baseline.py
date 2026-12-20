from datetime import date

import pytest

from grocery_assistant.forecasting.baseline import RestockEstimate, estimate_restock


def d(day: int, month: int = 12) -> date:
    return date(2026, month, day)


@pytest.mark.parametrize("dates", [[], [d(1)], [d(1), d(1)]])
def test_returns_none_without_enough_history(dates):
    assert estimate_restock(dates) is None


def test_regular_interval():
    assert estimate_restock([d(1), d(8), d(15)]) == RestockEstimate(
        interval_days=7, last_purchase=d(15), next_purchase=d(22)
    )


def test_input_order_does_not_matter():
    assert estimate_restock([d(15), d(1), d(8)]) == estimate_restock([d(1), d(8), d(15)])


def test_same_day_purchases_count_once():
    assert estimate_restock([d(1), d(1), d(8)]).interval_days == 7


def test_median_ignores_outlier_gap():
    estimate = estimate_restock([d(1, 11), d(8, 11), d(15, 11), d(15, 12)])
    assert estimate.interval_days == 7
    assert estimate.next_purchase == d(22)


def test_even_number_of_gaps_rounds_next_purchase():
    estimate = estimate_restock([d(1), d(6), d(12)])
    assert estimate.interval_days == 5.5
    assert estimate.next_purchase == d(18)
