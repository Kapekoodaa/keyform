"""One source of truth for a simulated player, independent of renderer."""

from math import floor, isfinite


def playback(t, *, start, duration, offset=0, stop=None):
    """Use timeline seconds. Set stop to freeze the state at a pause."""
    if not all(isfinite(v) for v in (t, start, duration, offset)):
        raise ValueError("Use finite times")
    if duration <= 0 or not 0 <= offset <= duration:
        raise ValueError("Invalid duration or initial position")
    if stop is not None and (not isfinite(stop) or stop < start):
        raise ValueError("Invalid pause")
    position = min(
        duration, offset + max(0, (min(t, stop) if stop is not None else t) - start)
    )
    playing = t >= start and (stop is None or t < stop) and position < duration

    def clock(seconds):
        minutes, seconds = divmod(seconds, 60)
        return f"{minutes:02d}:{seconds:02d}"

    return dict(
        control="pause" if playing else "play",
        fraction=position / duration,
        elapsed=clock(floor(position)),
        remaining=clock(floor(duration) - floor(position)),
    )
