# kind: picture
# title: What should the map show when we know only the office address?
# note: A real parish in Domanowo. The number of pins is illustrative.

# ruff: noqa: F821  (draw-diagram provides the scene `s`)
# pyright: reportUndefinedVariable=false

# Options are columns and what the user cares about are rows. Copy the frame
# below and replace the drawings inside the cells.
COLUMNS = (440, 900)
ROWS = (110, 330)


def row(y, *question):
    for i, line in enumerate(question):
        s.text(0, y - 12 + 24 * i, line, bold=True, align="start")


def result(x, y, good, words):
    mark = s.tick if good else s.cross
    mark(x - 150, y)
    s.text(x, y + 96, words, ink="green" if good else "red", bold=True)


s.title(COLUMNS[0] - 160, -20, "1. No pin")
s.title(COLUMNS[1] - 160, -20, "2. Pin on the office")
row(ROWS[0], "Do you get", "to Mass?")
row(ROWS[1], "What is on", "the map?")
s.line([(0, 236), (1080, 236)], "pale", 2)


# The drawings in the cells.
def pin(x, y, tone):
    s.circle(x, y, 11, tone)
    s.shape([(x - 9, y + 6), (x + 9, y + 6), (x, y + 23)], tone)
    s.circle(x, y, 4, "white")


def small_map(x, y, pins):
    s.rect(x, y, 220, 124, "gray", 0, 10)
    s.line([(x - 108, y + 20), (x - 20, y - 5), (x + 108, y + 30)], "white", 5)
    for dx, dy in pins:
        pin(x + dx, y + dy, "blue")


left, right = COLUMNS
s.house(left, 130, "green", 90, 60, "chapel")
s.person(left + 80, 130, "navy", 64)
result(left, ROWS[0], True, "you look up the address")
s.house(right, 130, "gray", 90, 60, "office")
pin(right, 46, "red")
s.person(right + 80, 130, "navy", 64)
result(right, ROWS[0], False, "you stand at the wrong door")

small_map(left, ROWS[1], [(-50, -20)])
result(left, ROWS[1], False, "almost nothing")
spots = [(-80, -30), (-45, 15), (-10, -35), (30, 10), (60, -35), (85, 15), (-90, 25)]
small_map(right, ROWS[1], spots)
result(right, ROWS[1], True, "every parish")
