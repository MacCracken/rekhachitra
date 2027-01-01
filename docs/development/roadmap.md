# Roadmap

| Version | What can be done with it | For |
|---|---|---|
| **0.1.0** | an icon file is drawn, at any size and in one colour or its own | crab, aethersafha |
| **0.2.0** | logos and drawings from web pages look right | voyager 0.3.0 |
| **0.3.0** | text, style sheets and effects in them do as well | voyager |
| **1.0.0** | what was promised stays | all of them |

## 0.1.0 — icons

Done: what it can is in the [README](../../README.md), how it was decided in ADR [002](../adr/002-numbers-and-arcs.md) and
[003](../adr/003-strokes-and-edges.md), and how near it is to Chromium in the README and ADR 003.

What is left before it can be called done:
- [x] The fuzzer for a night, and not for minutes: six hours on 2027-01-01 (seed 20270101), stopped by the clock, with no fault, and with the same
  memory all the time. By its speed some 12 million documents; it counts them only when it ends by itself.
- [ ] One run of `scripts/gates.sh` where nothing else is running, and the times in [benchmarks](../benchmarks.md) from such a machine.
- [x] An icon on a screen of AGNOS: crab 0.15.0 and aethersafha 0.22.0 draw theirs there, in QEMU (1.59.2, 2027-01-01).

Passed over on purpose, for it is rare: `transform-origin`, the three-dimensional transforms, `calc()` and `var()`, units of the window, a `\` in
`style`, `all`, `border` and `padding` of the outermost `<svg>`, a `background` with a picture, and an inner `<svg>` that is turned by less than
a quarter and cuts off. Each of them is named, so that one can see when they are not rare any more.

## 0.2.0 — logos

- [ ] Gradients, linear and radial, with their units, transforms and spreads; one that takes its stops from another. Of 219 files that
      needed something, 45 needed this.
- [ ] `<defs>`, `<use>` and `<symbol>` within the file. ⚠ With a limit on what one may stand for when it is unfolded.
- [ ] `<clipPath>`, and patterns.
- [ ] Maps and charts faster. Each shape has a canvas of its own, and filling and laying it on are a pass each.
- [ ] Inside a web page: an `<svg>` that voyager has read already as a part of it. Its tree comes in from there and not from bytes.

## 0.3.0 — the rest of a page's pictures

- [ ] `<text>` through rekha.
- [ ] `<style>` with selectors, `<mask>`, and the filters that are in use. Which those are, voyager's survey is to count. ⚠ Of the same 219 files
      44 had a `<style>`, and without it they are often black where they should be empty. It may be worth more than `<clipPath>` and patterns.

## 1.0.0

- [ ] It has run on hardware, in crab and on the desktop.
- [ ] An audit of everything that reads what a stranger sent.

## Not planned

- Scripts, events and animation.
- Writing SVG. selah writes what it needs.
