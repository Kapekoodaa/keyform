"""Motion and sound use the same local shot clock, in seconds."""


def ease(p):
    u = max(0, min(1, p))
    return u**3 * (10 + u * (6 * u - 15))


def text_window(shot, line):
    return 0.075 * line + 0.32 * shot["delay"], 0.58


def bar_window(row):
    return 0.08 * row, 0.65


def progress(t, window):
    start, length = window
    return ease((t - start) / length)


def boundary(kind, u, width, height, y):
    """Horizontal join position in pixels at image row y, given eased progress u."""
    if kind == "push":
        return width * (1 - u)
    if kind == "sweep":
        return (width + 0.25 * height) * u - 0.25 * y
    raise ValueError(f"No horizontal boundary for {kind}")
