"""Translate sampled screen-space paths and labelled events into editable cues."""

import numpy as np

# Moving surface, contact, arrival and preferred contact material.
PALETTES = {
    "minimal": ("whoosh", "tap", "select", "felt"),
    "product": ("slide", "dock", "confirm", "felt"),
    "brutalist": ("whip", "stamp", "impact", "metal"),
    "cinematic": ("whoosh", "impact", "bloom", "wood"),
    "playful": ("stretch", "rubber", "confirm", "rubber"),
    "editorial": ("fabric", "shutter", "paper", "wood"),
    "glass": ("dissolve", "glass", "signature", "soft_glass"),
    "retro": ("scan", "key", "stream", "plastic"),
}


def number(v, lo, hi, label):
    if type(v) not in (int, float) or not lo <= v <= hi:
        raise ValueError(f"{label} must be a number in [{lo}, {hi}]")
    return v


def check_keys(obj, allowed, label):
    if not isinstance(obj, dict):
        raise ValueError(f"Expected {label} object")
    extra = set(obj) - set(allowed)
    if extra:
        raise ValueError(f"Unknown {label} option: {sorted(extra)}")


def rows(points, bounds, label, *, allow_depth=False):
    if not isinstance(points, list) or len(points) < 2:
        raise ValueError(f"{label} needs at least two points")
    if allow_depth and isinstance(points[0], list) and len(points[0]) == len(bounds) + 1:
        bounds = [*bounds, (0, 1)]
    last = -1
    for point in points:
        if not isinstance(point, list) or len(point) != len(bounds):
            raise ValueError(f"Invalid {label} point")
        for value, (lo, hi) in zip(point, bounds):
            number(value, lo, hi, label)
        if point[0] <= last:
            raise ValueError(f"{label} times must increase")
        last = point[0]
    return np.asarray(points, dtype=float).T


def track_cues(track, seconds, palette, materials):
    """Use normalized positions, actual sample intervals and explicit collision labels."""
    check_keys(track, ("id", "points", "events", "size", "distance", "material", "move"), "track")
    ident = track.get("id")
    if not isinstance(ident, str) or not ident.strip():
        raise ValueError("Give each track an id")
    t, x, y, *depth = rows(
        track.get("points"), [(0, seconds), (-10, 10), (-10, 10)], "track", allow_depth=True
    )
    if depth and "distance" in track:
        raise ValueError("Choose track distance or per-point depth")
    size = number(track.get("size", 0.45), 0, 1, "size")
    distance = number(track.get("distance", 0), 0, 1, "distance")
    move, contact, arrival, default_material = PALETTES[palette]
    material = track.get("material", default_material)
    if material not in materials:
        raise ValueError("Unknown track material")
    # Use one-sided edge velocities and central magnitudes. Reversals retain their speed.
    travel_xy = np.hypot(np.diff(x), np.diff(y))
    travel_xyz = np.hypot(travel_xy, np.diff(depth[0])) if depth else travel_xy
    velocity = travel_xyz / np.diff(t)
    speed = np.interp(t, (t[1:] + t[:-1]) / 2, velocity)
    acceleration = np.maximum(0, np.gradient(speed, t))
    pan = np.clip((x - 0.5) * 1.44, -0.82, 0.82)
    cues = []
    movement = track.get("move", True)
    if type(movement) is not bool:
        raise ValueError("Track move must be boolean")
    if movement:
        # Split where a hold breaks the gesture. Ignore tiny camera or layout jitter.
        active = velocity > 0.075
        changes = np.diff(np.r_[False, active, False].astype(int))
        for i, j in zip(np.flatnonzero(changes == 1), np.flatnonzero(changes == -1)):
            span = float(t[j] - t[i])
            travel = np.dot(velocity[i:j], np.diff(t[i : j + 1]))
            if span < 0.05 or travel < 0.05:
                continue
            top = float(max(speed[i : j + 1]))
            points = [
                [
                    float(t[k] - t[i]),
                    float(pan[k]),
                    float(speed[k] / top),
                    float(min(1, acceleration[k] / 18)),
                ]
                for k in range(i, j + 1)
            ]
            if depth:
                for row, z in zip(points, depth[0][i : j + 1]):
                    row.append(float(z))
            cues.append(
                dict(
                    id=f"{ident}/move-{i}",
                    at=float(t[i]),
                    duration=span,
                    effect=move,
                    path=points,
                    weight=size,
                    **({} if depth else {"distance": distance}),
                    intensity=min(0.88, 0.21 + 0.31 * top),
                    stem="movement",
                )
            )
    events = track.get("events", [])
    if not isinstance(events, list):
        raise ValueError("Track events must be a list")
    for j, event in enumerate(events):
        check_keys(event, ("kind", "at", "intensity"), "event")
        at = number(event.get("at"), float(t[0]), float(t[-1]), "event time")
        kind = event.get("kind")
        if kind not in ("collision", "rebound", "reveal", "dissolve"):
            raise ValueError("Choose collision, rebound, reveal or dissolve")
        speed_in = float(velocity[max(0, np.searchsorted(t, at) - 1)])
        force = min(0.94, 0.48 + 0.2 * speed_in)
        options = {}
        if kind == "dissolve":
            effect = "dissolve"
        elif kind == "reveal":
            effect = arrival
        else:
            effect = "impact" if "material" in track else contact
            if effect == "impact":
                options["material"] = material
            if kind == "rebound":
                force *= 0.55
                options.update(pitch=2, resonance=0.25)
        event_depth = float(np.interp(at, t, depth[0])) if depth else distance
        cues.append(
            dict(
                id=f"{ident}/{kind}-{j}",
                at=at,
                effect=effect,
                pan=float(np.interp(at, t, pan)),
                weight=size,
                distance=event_depth,
                intensity=event.get("intensity", force),
                **options,
            )
        )
    return cues
