# Pictures

A picture shows a thing by its look: a stack of slabs for layers, a belt for a
queue. The reader sees the answer before reading a word.

## 1. Choose the look

Ask what the reader must *see* to answer the title question:

```text
├── What stands on what, or what does it consist of?  → a stack of blocks or slabs
├── Is there more, less, sooner or later?             → the same object repeated,
│                                                       or lengths drawn to scale
├── What waits, moves or runs out?                    → parcels on a belt, tokens
│                                                       in a bucket, moving dots
├── What goes around and comes back?                  → a closed loop, one color
│                                                       per state
├── Who can open, see or reach it?                    → person, lock, key, house
├── What changed?                                     → two scenes, same scale and
│                                                       place, one difference
└── None: the answer is a chain of conditions         → use steps instead
```

## 2. Plan the scenes

- Draw 1 to 4 scenes, each with a title that says what happens in it: "A code
  change replaces the top", not "Rebuild". Read in order, the titles alone must
  answer the question.
- Give each thing one color and keep it in every scene, so that the reader
  recognizes it without a label. Use red only for failure and loss of heat.
- Draw amounts to scale. A picture that shows 67 reads needs 67 squares.
- Label a thing with its name. Put explanations in the chat, because a picture
  full of sentences reads like text. The script allows 60 words, and a good
  picture needs about 30.
- When objects look the same, name each one, and put what it says in a second
  row. Beside "knows the bank" the reader still asks whose server it is. "Payment
  company" with "ask the bank" under it answers that.
- Leave out decoration. An object that you can remove without changing the
  answer hides the ones that matter.

## 3. Write the source

Save `<name>.py`. The script runs it with the empty scene `s` and with `math`.
`x` goes right and `y` goes down. Place an object by its center. The canvas grows
to fit, up to 1200 px wide. Later objects cover earlier ones, so draw text last.

Layers that stand on each other:

```python
# kind: picture
# title: Why is a container lighter than a virtual machine?
s.bracket(230, 20, 440, "3 virtual machines")
for x in (80, 230, 380):
    s.block(x, 74, 140, 60, "yellow", "app")
    s.block(x, 187, 140, 154, "navy", "whole system", upright=True)
s.block(230, 296, 440, 52, "blue", "hypervisor")
s.block(230, 354, 440, 52, "gray", "computer")

s.bracket(790, 122, 440, "3 containers")
for x in (640, 790, 940):
    s.block(x, 176, 140, 60, "yellow", "app")
s.block(790, 238, 440, 52, "green", "Docker")
s.block(790, 296, 440, 52, "navy", "one shared system")
s.block(790, 354, 440, 52, "gray", "computer")
```

Something that waits and moves:

```python
# kind: picture
# title: What does a queue do when too many orders arrive?
# note: The number of orders is an example.
s.title(2, 0, "Orders wait in line")
for x, y in ((20, 70), (62, 112), (22, 156), (78, 60), (74, 170)):
    s.parcel(x, y, "yellow", 36)
s.arrow([(110, 115), (150, 115)])
s.rect(316, 144, 308, 20, "gray", 2, 10)
for x in (190, 246, 302, 358, 414):
    s.parcel(x, 112, "yellow", 40)
s.line([(170, 182), (460, 182)], "yellow", 3, side=2, tip=True, moving=True)
s.arrow([(482, 112), (522, 112)])
s.server(578, 112, "green", 84, "one at a time")
```

Servers that look the same, each with its name and its answer:

```python
# kind: picture
# title: Who decides about your card payment?
for y, who, answer in ((40, "payment company", "ask the bank"), (160, "your bank", "approved")):
    s.server(42, y, "navy")
    s.text(104, y - 13, who, bold=True, align="start")
    s.text(104, y + 13, answer, ink="quiet", align="start")
```

### Objects

Tones: `navy`, `blue`, `yellow`, `green`, `red`, `gray`. Inks for text and lines:
`ink`, `quiet`, `white`, `pale`, `green`, `red`. `side` picks the shade of a tone:
0 is lit, 1 is the front, 2 is in shade.

| Draws | Call |
| --- | --- |
| Flat layer, its width shows what it carries | `s.block(x, y, w, h, tone, label, upright=False)` |
| Name over a group | `s.bracket(x, y, w, label)` |
| Solid layer, stack one every `h` px from the bottom | `s.slab(x, y, tone, label, w=224, depth=88, h=38)` |
| Cube | `s.cube(x, y, tone, size=48, label="")` |
| Database, disk or tank | `s.cylinder(x, y, tone, w=100, h=90, label="")` |
| Document, `blank=True` under another object | `s.sheet(x, y, tone, w=60, h=76, label="")` |
| Laptop and phone | `s.screen(x, y, tone, w=130, label="")`, `s.phone(x, y, tone, h=96, label="")` |
| Server | `s.server(x, y, tone, w=84, label="")` |
| Person | `s.person(x, y, tone, h=84, label="")` |
| Cloud and house | `s.cloud(x, y, tone, w=150, label="")`, `s.house(x, y, tone, w=150, h=100, label="")` |
| Task, message or package | `s.parcel(x, y, tone, size=44, label="")` |
| Lock and key | `s.lock(x, y, tone, size=48, open_=False, label="")`, `s.key(x, y, tone, size=64, label="")` |
| Good and bad result | `s.tick(x, y, size=24)`, `s.cross(x, y, size=22)` |
| Scene title, `x` is the left edge of the scene | `s.title(x, y, text)` |
| Text, `y` is its middle | `s.text(x, y, text, size=16, ink="ink", bold=False, code=False, align="middle")` |
| Arrow and line through points | `s.arrow(points, ink, width=2.5)`, `s.line(points, ink, width=2.5, tip=False)` |
| Anything else | `s.shape(points, fill)`, `s.rect(x, y, w, h, fill)`, `s.circle(x, y, r, fill)` |

Leave room around these, because they reach past their `w` or `h`: a laptop is
1.24 `w` wide, a house roof is 1.16 `w` wide and adds 0.36 `w` on top, a person is
0.68 `h` wide, a server is 80 px high. A label takes 26 px under its object.
The script moves the labels of one row down to the lowest one, by at most 14 px.

Lines bend softly through their points. Add `square=True` for straight corners,
`dashed=True` for what is gone or only planned, and `moving=True` for what keeps
flowing. Use motion on one flow per scene, because two compete for the eye.

Build a missing object from `shape`, `rect` and `circle` in a small function, for
example a bucket from four points. When an object needs a label to be
recognized, choose another object.
