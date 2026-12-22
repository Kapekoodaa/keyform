"""Build two sample plates for Focus. No external pictures or credentials."""

import skia as s
from math import sin, cos, pi


def build(chosen):
    sf = s.Surface(1920, 1080)
    c = sf.getCanvas()

    def p(k):
        return s.Paint(Color=0xFF000000 + k, AntiAlias=True)

    def rect(x, y, w, h, r, k):
        c.drawRoundRect(s.Rect.MakeXYWH(x, y, w, h), r, r, p(k))

    def tx(label, x, y, z, k):
        c.drawString(label, x, y, s.Font(font, z), p(k))

    ink = 0x202129
    white = 0xF5F2EB
    font = s.Typeface.MakeFromFile("610.ttf")
    c.clear(0xFF131418)
    rect(0, 0, 1920, 96, 0, ink)
    tx("Phase", 52, 62, 47, white)
    tx("Poster", 390, 62, 34, white)
    tx("Export", 1720, 62, 33, white)
    rect(0, 96, 280, 984, 0, 0x19191E)
    tx("Layers", 48, 197, 36, white)
    for j, key in enumerate(["Title", "Orbit", "Background"]):
        tx(key, 48, 289 + 72 * j, 32, 0xADADB8)
    base, hot, cold = [(0xF6E7BF, 0xE54522, 0x401916), (0x161B47, 0x9CFFEF, 0x483AEB)][
        chosen
    ]
    rect(392, 156, 872, 770, 0, base)
    c.save()
    c.clipRect(s.Rect.MakeXYWH(392, 156, 872, 770))
    c.translate(821, 470)
    c.scale(0.83, 0.83)
    for j in range(84):
        t = j / 84
        c.save()
        c.rotate(t * 360)
        c.translate(194 + 45 * sin(6 * pi * t), 0)
        c.rotate(120 * t + 48 * sin(6 * pi * t))
        c.drawOval(s.Rect.MakeXYWH(-59, -173, 118, 346), p(hot))
        c.drawOval(s.Rect.MakeXYWH(-53, -167, 106, 334), p(cold))
        c.restore()
    c.restore()
    tx("Equinox", 451, 892, 115, white if chosen else ink)
    rect(1372, 96, 548, 984, 0, 0x19191E)
    tx("Palette", 1478, 248, 53, white)
    for i, (name, col) in enumerate(
        zip(["Solar", "Lunar", "Moss"], [0xF5AE57, 0x9CFFEF, 0x73BC6A])
    ):
        y = 301 + 106 * i
        rect(1480, y, 298, 76, 19, white if chosen == i else 0x303138)
        c.drawCircle(1524, y + 38, 18, p(col))
        tx(name, 1568, y + 50, 35, ink if chosen == i else white)
    sf.makeImageSnapshot().save(["demo-before.png", "demo-after.png"][chosen], s.kPNG)


if __name__ == "__main__":
    build(0)
    build(1)
