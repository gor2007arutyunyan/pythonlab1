import pytest

from store import Store, StoreError


def test_reserve_and_cancel():
    store = Store({"A": 5})
    store.reserve("r1", "A", 5)
    assert store.state() == {"available": {"A": 0}, "active_ids": ["r1"]}
    store.cancel("r1")
    assert store.state() == {"available": {"A": 5}, "active_ids": []}


def test_id_stays_used_after_cancel():
    store = Store({"A": 5})
    store.reserve("r1", "A", 1)
    store.cancel("r1")
    with pytest.raises(StoreError) as error:
        store.reserve("r1", "A", 1)
    assert error.value.code == "duplicate_id"
    import sys
