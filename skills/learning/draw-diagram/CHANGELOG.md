# Changelog

## 1.3.0

Answer "how does it work" with a picture. Draw messages only when the user asks
who sends what to whom.

## 1.2.1

Report a sheet, a roof or another free shape that covers a text in a picture.

## 1.2.0

- Put the labels of one row in a picture on one line.
- Start a scene title at `x` instead of centering it there. Before you redraw an
  older picture, move `x` of each `s.title` to the left edge of its scene.
- Count an address such as 203.0.113.7 as one word.
- Name each object when several look the same.

## 1.1.1

Keep the protection of Chrome on for root. On Linux the script now asks you to
run it as a normal user.

## 1.1.0

Add pictures. A Python source draws layers, belts, locks and other objects, so
that a thing looks like what it is. The script checks the number of words, the
contrast, and that nothing covers or crosses a text.

## 1.0.4

Remove the empty band under the boxes of a frame with a long title. The first
run after the update downloads Mermaid again.

## 1.0.3

Report a source without boxes. Before, steps gave a blank picture and success,
and a map stopped with a Python traceback.

## 1.0.2

Draw `#`, `;`, brackets and `&` as written. Before, "Close ticket #158" lost
its number in a message, and a semicolon or a bracket could stop the drawing.

## 1.0.1

Break long arrow labels, messages and participant names into rows. Before, they
widened the picture past the limit, and agents shortened them until a condition
was lost.

## 1.0.0

Draw steps, messages and concept maps from one short text source. The script
checks the source, draws a page or an SVG file and reports SVG files that are
older than their text. Thick arrows show the main road, and tinted areas group
the concepts of a map.
