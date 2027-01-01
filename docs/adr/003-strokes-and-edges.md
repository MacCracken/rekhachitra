# 3. A stroke becomes pieces here, and sadish fills them with the engine that is right for the shape

2027-01-01. Accepted.

## Context

[ADR 001](001-a-drawing-and-no-program.md) says that sadish draws and that there is no second way to fill a shape. Two things were open: how an
outline with a width becomes a shape, and which of sadish's two engines fills it.

**Strokes.** sadish has a stroker. Its pen is round on the screen, its lines are within a quarter of a pixel of a curve, and it takes whole numbers
of 16.16. SVG wants a pen that is stretched with the transform, and icons are mostly strokes.

**Engines.** The default cuts each row of pixels into four lines and is exact along them. `SD_AA_AREA` is exact in both directions, but adds up what
is in a pixel without asking whether two parts lie beside or over each other.

Measured on 2027-01-01 with 401 real files without strokes, and with 96 others: 37 real ones with strokes and 59 short ones of
`scripts/cases.py`, all on white. "Mean" is the difference over all pixels, in levels of 255. "Over an eighth" is how many pixels of a hundred are off
by more than 32 levels. The true area is Chromium's own picture at eight times the size, made smaller.

| | against Chromium | | against the true area | | |
|---|---|---|---|---|---|
| **fills, 24 px** | mean | over an eighth | mean | over an eighth | largest, on average |
| Chromium itself | | | 1.35 | 0.31 % | 26 |
| librsvg | 1.46 | 0.44 % | 0.76 | 0.28 % | 11 |
| sadish's default | **1.02** | 0.23 % | 0.64 | 0.07 % | 12 |
| `SD_AA_AREA` | 1.31 | 0.25 % | 0.27 | 0.06 % | 6 |
| area, and the default where the sums differ | 1.32 | 0.24 % | **0.28** | 0.06 % | 6 |
| **strokes, 24 px** | | | | | |
| Chromium itself | | | 1.71 | 0.93 % | 32 |
| librsvg | 2.09 | 1.52 % | 1.30 | 0.91 % | 23 |
| sadish's own stroker, default | 2.49 | 1.84 % | 2.05 | 1.80 % | 39 |
| pieces, sadish's default | **1.37** | 0.72 % | 1.09 | 0.34 % | 20 |
| pieces, `SD_AA_AREA` | 1.53 | 0.82 % | 0.67 | 0.44 % | 26 |
| pieces, the default four times as high | 1.49 | **0.63 %** | **0.53** | **0.22 %** | 11 |

At 16 and 44 pixels the order is the same.

This table is from the first version of this decision, which took the one engine or the other for a whole shape. Two reviews found shapes that it drew
wrongly: a thin bar that is there twice, a star of one line, and a line that is closed with `z` in a large drawing, whose edge was off by half.
What is decided now was measured against that version on all 438 files that need nothing. At 16, 24 and 44 pixels it is 0.52, 0.38 and 0.22 levels away
from the true area, where the first one was 0.54, 0.39 and 0.24.

## Decision

- **The library turns a stroke into pieces**, in f64 and in the units of the file: strips along the line, corners and ends, each a polygon without
  holes. They go through the transform after that, all wound the same way, and sadish fills them together. Dashes are cut on the way.
- **`SD_AA_AREA` fills everything first.** It is exact for an outline that nowhere crosses or touches itself, whose holes go the other way around.
  Whether one is such is found once, when it is read (`src/simple.cyr`): of the 9,602 filled outlines in the 660 files of the README 156 are not.
- **For the others the default fills the same outline again**, on a canvas four times as high, above 65,536 pixels twice and above a million once.
  Where the two are further apart in a pixel than one edge along a row accounts for, the default is right: two parts cancel each other in that pixel, or
  lie over each other. Everywhere else the first one stays, for it is the exact one. That the two sums agree says nothing: a bar that is there
  twice counts twice in both.
- **The pieces of a stroke lie over each other at every corner.** In a drawing of up to 128 x 128 pixels all of them are looked at twice in this way,
  but for single lines and circles. In a larger one those of few lines are, and those that cover a twentieth less than their pieces are large.
- **A stroke is filled in bands of rows, and in each band what is in one place has a canvas of its own.** Of a large frame only the sides are filled.
- **`crispEdges` needs neither.** The outline itself goes along the sides of pixels then, so that it has the same middles of pixels inside. A
  line thinner than a pixel is one pixel wide and paler for that, as in Chromium.

⚠ **By the mean alone sadish's default is nearer to Chromium**, by 0.3 of 255 levels at 24 pixels. It is not taken for that, for three reasons.
What the eye can see, pixels that are off by more than an eighth, is the same or less this way. Chromium is further from the true area than any
of these, so to be near it is in part to share its rounding. And the default moves the edge of a bar that lies along a row by up to an eighth of
a pixel: at 16 pixels three bars of one thickness came out at 0.25, 0.5 and 0.5 of a pixel, where Chromium, librsvg and the way taken here have
0.34 for each. A menu icon is such bars.

## Consequences

- Lines, ends and corners are right under every transform.
- One file costs more than the other: an outline that crosses itself takes three to five times as long.
- ⚠ In a large drawing the edge of a stroke of many lines is a little darker in the pixels where two of its pieces meet.
- ⚠ With tens of thousands of lines through each row the second look would cost more than the drawing. It ends after a quarter of what the
  draw may do, and the rest stays as the first engine made it.
- ⚠ A circle whose stroke is wider than its radius is full in the middle, by the definition in SVG 2. Chromium and librsvg leave a hole.
- sadish's `stroke.cyr` and `dash.cyr` are not used. Everything that is filled still goes through sadish.

## Where it differs from Chromium, and why

Each was looked into, and none is repaired. In the first four librsvg is with us.

- **Strokes of one pixel and less.** Chromium draws them as a hair of one pixel and makes that paler, without the corners that the file asks for. The
  icons of `icons/files` have such lines at 16 pixels: Chromium is up to 115 levels off there, and this library 3.
- **The edges of small circles and curves.** Chromium is off by up to 80 levels there, mostly to the lighter side.
- **Dashes on small curves.** Chromium measures a curve by rough chords, and its dashes drift by half a pixel. At 400 pixels they are where ours are.
- **Places far outside the picture.** Chromium counts in f32, and at 100,000 pixels it is half a pixel off.
- **A circle whose stroke is wider than its radius**: see above. librsvg has the hole as well.
- **A fault in a list of transforms, or in `points`.** What stands before it counts here, by SVG 2. Chromium drops the whole list. So does librsvg.
- **A `pathLength` that is no number.** It says nothing here, by SVG 2. Chromium takes it for 0, and draws one endless dash.
- **`rx="auto"` in an attribute**, which Chromium takes for 0, and an **`ex`**, which it asks the font for. Here it is 8 pixels.

`scripts/cases.py` names the short files that show them, and `scripts/against-chromium.py --cases` leaves them out of its count.

## Alternatives considered

- **sadish's stroker as it is.** See the table. Its flattening could be made finer there, and a pen that is stretched could not be had from outside.
- **One closed outline around a stroke** instead of pieces. Where a curve is tighter than the pen is wide it turns inside out, and holes appear: the
  circle above.
- **A third engine here.** That is what ADR 001 rules out, and it was not needed.
