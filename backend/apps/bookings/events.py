"""Tiny in-process event bus for booking events (Observer pattern)."""
from __future__ import annotations

from collections import defaultdict
from enum import Enum
from typing import Callable, Dict, List


class BookingEvent(str, Enum):
    CREATED = "booking.created"
    CONFIRMED = "booking.confirmed"
    CANCELLED = "booking.cancelled"


_subs: Dict[str, List[Callable]] = defaultdict(list)


def subscribe(event: str | Enum) -> Callable:
    key = event.value if isinstance(event, Enum) else event

    def deco(fn: Callable) -> Callable:
        _subs[key].append(fn)
        return fn

    return deco


def publish(event: str | Enum, **payload) -> None:
    key = event.value if isinstance(event, Enum) else event
    for sub in _subs.get(key, []):
        try:
            sub(**payload)
        except Exception as exc:  # noqa: BLE001
            import logging
            logging.getLogger(__name__).warning("observer %s failed: %s", sub, exc)
