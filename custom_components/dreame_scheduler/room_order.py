"""The robot's own room cleaning order (issue #8). Pure, no HA imports.

Rooms were listed and sent to the robot by room number, which isn't the order
set in the Dreame app (an X50 user's app order was Office, Master Bedroom,
Галерея, Hallway, Kitchen, Living Room). dreame_vacuum exposes that order two
ways: a per-room "Order" select ("1".."n", or "not_set"), and the vacuum's
`cleaning_sequence` attribute (room ids in order, only with a custom order).
The selects are used first since they're what the app shows; the attribute
fills in; anything without an order keeps room-number order after them.
"""

from __future__ import annotations


def _int(value) -> int | None:
    try:
        n = int(str(value).strip())
    except (TypeError, ValueError):
        return None
    return n if n > 0 else None


def ordered(segments, sequence=None, select_orders: dict | None = None) -> list[str]:
    """``segments`` (room ids) in the robot's cleaning order.

    ``sequence`` is the vacuum's cleaning_sequence attribute (ids in order);
    ``select_orders`` maps room id -> that room's Order select value."""
    segs = [str(s) for s in (segments or [])]
    by_select = {str(k): n for k, v in (select_orders or {}).items() if (n := _int(v)) is not None}
    seq = [str(s) for s in (sequence or []) if _int(s) is not None]
    by_seq = {s: i + 1 for i, s in enumerate(seq)}

    def key(s: str):
        if s in by_select:
            return (0, by_select[s], _int(s) or 0)
        if s in by_seq:
            return (1, by_seq[s], _int(s) or 0)
        return (2, _int(s) or 0, 0)

    return sorted(dict.fromkeys(segs), key=key)
