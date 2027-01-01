# rekhachitra

रेखाचित्र, *a line drawing*: the SVG reader of AGNOS. It reads a picture that is made of lines and shapes instead of pixels, and draws it
at any size, in its own colours or in one of the theme.

**0.1.0 draws icons**, and every other drawing that is made of shapes, colours, strokes and groups. Gradients, `<use>`, text and style
sheets are not here yet: it passes them over, draws the rest, and says by name what was missing. What comes when is in the
[roadmap](docs/development/roadmap.md). On AGNOS 1.59.2 in QEMU its suites pass, with the same pixels as on Linux, and crab 0.15.0 and the
desktop, aethersafha 0.22.0, draw their icons with it there. ⚠ It has not run on hardware of AGNOS's.

## Who it is for

- [crab](https://github.com/MacCracken/crab), the file manager: folders, files, and the crab itself
- [aethersafha](https://github.com/MacCracken/aethersafha), the desktop: an icon for each program
- [voyager](https://github.com/MacCracken/voyager), the browser: SVG in pages, which many sites use for their signs and logos

Its name joins those of its two siblings: [rekha](https://github.com/MacCracken/rekha) reads fonts, and
[chitra](https://github.com/MacCracken/chitra) pictures made of pixels (PNG, JPEG, BMP, GIF, ICO). The drawing is
[sadish](https://github.com/MacCracken/sadish)'s.

## Using it

In `cyrius.cyml`, beside sadish:

```toml
[deps.rekhachitra]
git = "https://github.com/MacCracken/rekhachitra.git"
tag = "0.1.2"
modules = ["dist/rekhachitra.cyr"]
```

A file is read once and drawn as often as you like, at any size:

```
var err: i64[2];
var icon = rkc_read(fl_allocator(), bytes, length, &err);
if (icon == 0) {
    println(rkc_err_name(rkc_err_code(&err)));      # and rkc_err_line(&err)
} else {
    # 24 x 24 pixels at (8, 8) of a surface of sadish's. What the file leaves open is drawn in the ink of the theme.
    rkc_draw(icon, surface, 8, 8, 24, 24, sd_rgb(0xE0, 0xE0, 0xE0));
    rkc_free(icon);
}
```

The icons of AGNOS are in [icons/](icons/README.md), and as one source file in `dist/rekhachitra-icons.cyr`: add it to `modules`, and
`agnos_icon("files/folder")` is the SVG of a folder.

`rkc_draw_premul` is for a surface that can be seen through, and `rkc_coverage` gives the shape alone, a byte a pixel. All calls, and what each
promises, are in [the guide](docs/guides/usage.md).

## What it can

- `<svg>` with `viewBox`, `width`, `height` and `preserveAspectRatio`, also inside another one; `<g>`, `<a>`, `<switch>`
- `<path>` with every command, arcs as well; `<rect>` with round corners, `<circle>`, `<ellipse>`, `<line>`, `<polyline>`, `<polygon>`
- `transform`; fills with both rules; strokes with their ends, joins, miter limit and dashes, also under a transform that stretches them;
  `opacity`, also of a group whose parts lie over each other; `display` and `visibility`
- All of it as attributes and in `style="…"`. Lengths in px, pt, pc, in, cm, mm, Q, em, ex, rem and percent, where `font-size` is read for the em; an
  ex is half of one. Those of the window, as `vw`, and the rarer ones, as `ch`, are named and not read
- Every way to write a colour that CSS Color 3 has, with the names of the system's own, as `windowtext`, which are Chromium's
- `pathLength`, `shape-rendering="crispEdges"`, and on the outermost `<svg>` a `background` of one colour, as a web page would have it

**It draws what Chromium draws.** 438 icons, logos and drawings from a desktop, a few programs and their documentation were drawn by both at 16, 24,
44 and 256 pixels. Of a hundred pixels 0.33, 0.34, 0.15 and 0.06 were off by more than an eighth. With librsvg it was 1.07, 0.82, 0.68 and 0.18. Another
219 need something that is not here yet, text and style sheets most of all. `scripts/against-chromium.py` does the same with your files.

**What is missing has a name.** `rkc_passed_count` is 0 when nothing is, and else `rkc_passed_name` says what: `text`, `linearGradient`, `vw`,
`var()`. ⚠ It knows what Chromium drew when this was written. What a file says that this library has never heard of is not named, but for
functions.

## What it never does

It runs no script, fetches nothing, opens no file, and expands nothing that a file declares. An SVG from a stranger is a drawing and no
program ([ADR 001](docs/adr/001-a-drawing-and-no-program.md)). Every depth, count and size has a limit, which is in `src/limits.cyr`. A file that
passes one is refused, with the name of the limit and, but for its bytes, the line.

A draw has limits of its own, for its work and for its memory, which grow with the picture: for an icon about a fifth of a second, and never more
than about ten seconds. A program that cannot wait as long says so with `rkc_patience`. ⚠ A draw that ends at one of them has an error for an
answer, and no line.

## Working on it

Needs [cyrius](https://github.com/MacCracken/cyrius) 6.7.24.

```sh
cyrius deps
bash scripts/gates.sh                                       # every check that needs no browser, about three minutes
cyrius build programs/rkc.cyr build/rkc
build/rkc icon.svg                                          # its size, and what was passed over
build/rkc icon.svg 256 256 out.ppm                          # a picture of it
python3 scripts/against-chromium.py --cases                 # 594 short files against Chromium and librsvg
python3 scripts/against-chromium.py --sample 300 /usr/share/icons
cyrius bench tests/rekhachitra.bcyr                         # what an icon costs: docs/benchmarks.md
```

GPL-3.0-only.
