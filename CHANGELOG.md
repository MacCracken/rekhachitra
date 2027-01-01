# Changelog

All notable changes to rekhachitra. The format is [Keep a Changelog](https://keepachangelog.com/), the versions are
[SemVer](https://semver.org/).

## [Unreleased]

## [0.1.2] - 2027-01-01

Two icons come and one goes. The library draws as 0.1.1 does.

### Added
- `programs/demiurge` in the set of icons: Saturn's black cube, with three faces to be seen
- `programs/pygmalion`: the statue, without arms, a sash over its shoulder. The set has 37

### Removed
- `programs/salai` from the set: salai is the GUI of demiurge, so the two are one program with one icon

## [0.1.1] - 2027-01-01

### Added
- `dist/rekhachitra-icons.cyr`: the 36 icons of AGNOS as text, for a program that wants them compiled in. `agnos_icon("files/folder")` is the SVG of
  one, and `agnos_icon_name(i)` their names. It needs nothing of the library but `streq` of the standard one, and the library needs nothing of it

## [0.1.0] - 2027-01-01

The first release: it draws icons, and other drawings that are made of shapes, colours, strokes and groups.

### Added
- `rkc_is_svg`: whether bytes are an SVG, by their first element
- `rkc_read` and `rkc_free`: a file becomes a document, from an allocator of the program's. What is not well-formed is refused with a name and
  the line; every size has a limit
- `rkc_draw`, `rkc_draw_premul` and `rkc_coverage`: a document at any size onto a surface of sadish's, opaque or not, or as coverage alone, with the
  ink of the program for `currentColor`
- `rkc_patience`: how long one draw of a document may take. Without it that goes by the size of the picture and of the file. A draw has a limit on
  its memory as well
- Shapes, paths with every command, transforms, fills, strokes with ends, joins and dashes, opacity of shapes and groups, `viewBox` and
  `preserveAspectRatio`, as attributes and in `style`
- `shape-rendering` without smooth edges, `pathLength`, `font-size` for lengths in em, percentages in strokes and in files without a size, the
  colours of the system, and a `background` of one colour behind the picture
- `rkc_width`, `rkc_height` and `rkc_said`: the size a file gives itself, as a browser takes it
- `rkc_passed_count`, `rkc_passed_name` and `rkc_passed_times`: what was passed over and would change the picture
- `programs/rkc.cyr`, a tool that draws a file into a picture, and `scripts/against-chromium.py`, which compares it with Chromium and librsvg
