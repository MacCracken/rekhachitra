# rekhachitra

रेखाचित्र, *a line drawing*: the SVG reader of AGNOS. It reads a picture that is made of lines and shapes instead of pixels, and draws it
at any size, in its own colours or in one of the theme.

⚠ **Just begun.** So far it can say whether something is an SVG (`rkc_is_svg`). What comes, and in which order, is in the
[roadmap](docs/development/roadmap.md).

## Who it is for

- [crab](https://github.com/MacCracken/crab), the file manager: folders, files, and the crab itself
- [aethersafha](https://github.com/MacCracken/aethersafha), the desktop: an icon for each program
- [voyager](https://github.com/MacCracken/voyager), the browser: SVG in pages, which many sites use for their signs and logos

Its name joins those of its two siblings: [rekha](https://github.com/MacCracken/rekha) reads fonts, and
[chitra](https://github.com/MacCracken/chitra) pictures made of pixels (PNG, JPEG, BMP, GIF). The drawing is
[sadish](https://github.com/MacCracken/sadish)'s.

## What it never does

It runs no script, fetches nothing, opens no file, and expands nothing that a file declares. An SVG from a stranger is a drawing and no
program ([ADR 001](docs/adr/001-a-drawing-and-no-program.md)).

## Working on it

Needs [cyrius](https://github.com/MacCracken/cyrius) 6.7.24.

```sh
cyrius deps
bash scripts/gates.sh
```

GPL-3.0-only.
