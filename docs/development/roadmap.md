# Roadmap

| Version | What can be done with it | For |
|---|---|---|
| **0.1.0** | an icon file is drawn, at any size and in one colour or its own | crab, aethersafha |
| **0.2.0** | logos and drawings from web pages look right | voyager 0.3.0 |
| **0.3.0** | text, style sheets and effects in them do as well | voyager |
| **1.0.0** | what was promised stays | all of them |

## 0.1.0 — icons

- [x] Whether bytes are an SVG (`rkc_is_svg`).
- [ ] A reader for the XML that an SVG is written in, by the rules of [ADR 001](../adr/001-a-drawing-and-no-program.md).
- [ ] `<svg>` with `viewBox`, `width`, `height` and `preserveAspectRatio`; `<g>`; `<path>` with every command, arcs as well; `<rect>` with
      round corners, `<circle>`, `<ellipse>`, `<line>`, `<polyline>`, `<polygon>`.
- [ ] `transform`. Fill and stroke with their rules, widths, ends, joins and dashes, and `opacity`, as attributes and in `style`.
- [ ] Colours: by name, `#rgb`, `#rrggbb`, `rgb()`, `none`, and `currentColor`, which the program gives: that is how an icon takes the ink of
      the theme.
- [ ] Draws into a surface of sadish, and as coverage alone, for a program that puts the colour on itself.
- [ ] A file is read once and drawn at many sizes. Memory is asked for when it is read, and freed in one call.
- [ ] What it does not know is passed over and can be asked for by name, so that voyager's `--needs` can list it.

To be decided first:
- **In which numbers it counts.** sadish has 16.16. A drawing may have coordinates in the tens of thousands under a scale of a tenth, as those
  made by potrace have. Likely `f64` until the last step, and 16.16 for the size that is drawn.
- **Where arcs become curves.** Here, or as a new verb of sadish, whose roadmap has the same question open and wants it settled before its 1.0.

Done when a set of icons and a few hundred files from elsewhere agree with what Chromium draws, at 16, 24, 44 and 256 pixels, and a fuzzer has
found nothing in a night. In the tests the bytes end where a page of memory ends, so that a read past them stops the test.

## 0.2.0 — logos

- [ ] Gradients, linear and radial, with their units, transforms and spreads; one that takes its stops from another.
- [ ] `<defs>`, `<use>` and `<symbol>` within the file. ⚠ With a limit on what one may stand for when it is unfolded.
- [ ] `<clipPath>`, and patterns.
- [ ] Inside a web page: an `<svg>` that voyager has read already as a part of it. Its tree comes in from there and not from bytes.

## 0.3.0 — the rest of a page's pictures

- [ ] `<text>` through rekha.
- [ ] `<style>` with selectors, `<mask>`, and the filters that are in use. Which those are, voyager's survey is to count.

## 1.0.0

- [ ] It has run on hardware, in crab and on the desktop.
- [ ] An audit of everything that reads what a stranger sent.

## Not planned

- Scripts, events and animation.
- Writing SVG. selah writes what it needs.
