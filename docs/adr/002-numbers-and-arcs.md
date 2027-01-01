# 2. It counts in f64 until the last step, and arcs become curves here

2026-12-31. Accepted.

## Context

sadish draws with whole numbers of 65,536ths of a pixel (16.16), and not beyond 16,383 pixels: what is larger wraps without a word. A
file may hold anything. Those of potrace have coordinates in the tens of thousands under a scale of a tenth, turned upside down. Maps
have millions, and logos have a viewBox of 0.3 units. Each of them may be drawn at 16 pixels or at 4,000, or be seen only in part.

SVG has arcs of ellipses: the command `A`, circles, ellipses, and the corners of rectangles. sadish has lines and curves of the second and
third degree.

## Decision

- **Every number is an f64, from the file to the place on the screen.** A document keeps its points as they stand in the file, and one
  matrix for each shape. To draw, the matrix of the size is put in front of that, each point goes through the product once, and what
  comes out is rounded to 16.16.
- **What lies outside of the canvas is moved to its rim before it is rounded.** A line is cut where it crosses the rim, and each part of it that
  is outside goes to the nearest place on the rim. What is inside stays where it was, and how often an outline goes around a pixel does
  not change, so that fills are right. A curve that lies beyond one side as a whole becomes a line.
- **Curves become lines here, 1/64 of a pixel from the curve at most.** sadish's own are within a quarter of a pixel, which is seen in an
  icon.
- **Arcs become cubic curves here**, when the file is read: one for each eighth of a turn. Such a curve is within 4 millionths of the radius.
- **No processor computes an angle.** Sines and cosines are only needed for `rotate`, `skewX`, `skewY` and turned ellipses. They come from a
  polynomial of our own, from degrees, so that a quarter turn is exact. An arc is cut by halving, with square roots, which every
  processor rounds alike. So x86_64 and aarch64 draw the same pixels, and `scripts/gates.sh` compares them.

## Consequences

- One file is right at every size, and a part of it is the part of the whole.
- sadish needs no verb for arcs. Its roadmap has asked for a decision: for SVG there is no need.
- ⚠ A drawing of 1e9 pixels and more ends there. What is no number, or too large for one, is not drawn.
- A point takes 16 bytes, and a number of the file 2 to 8. A map of 4 MB takes 10 MB once it is read.

## Alternatives considered

- **16.16 from the file on**, scaled by a factor for each document. The factor that holds the largest number has no room for the smallest,
  and each transform in a group would round again.
- **Lines when it is read.** One set of them is too coarse when it is drawn larger and too much work when smaller.
- **An arc as a verb of sadish.** Its flattener would need the same code, and only SVG has it. Fonts do not.
