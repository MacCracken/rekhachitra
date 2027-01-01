# 1. A drawing and no program

2026-12-31. Accepted.

## Context

Nothing in AGNOS reads SVG. Three programs need it: crab and the desktop for icons, voyager for web pages. The first two read files that
came with the system, and the third what any stranger sends. SVG is a large language: besides shapes it has scripts, animation, references
to other files, and the declarations of XML, with which a file of a few hundred bytes can ask for gigabytes of text.

## Decision

- **A library of its own, and not a part of voyager.** An icon and a web page need the same reader, and a second one would read some files
  differently.
- **It draws what stands still.** No scripts and no events. Animation is passed over: the picture is the one before it begins.
- **It asks for nothing outside the bytes it was given.** No address is fetched and no file opened, for a picture, a font, a style sheet or
  a `<use>` of another file. It names what was asked for, and the program decides.
- **Nothing that a DOCTYPE declares is read.** The five entities of XML and those by number count. Any other is an error.
- **Every depth, count and size has a limit**, and what passes one is refused with a reason. What a file has is counted before memory is
  asked for it. A draw is counted while it goes on, its work and its memory, and ends with an error when it has had what it may.
- **sadish draws.** This library turns a file into paths, colours and the order they come in, and has no second way to fill a shape.

## Consequences

- One set of checks against a strict browser for all three programs.
- ⚠ Some files that are seen whole in a browser are not here: those that count on a script, on a picture from elsewhere, or on entities of
  their own, which some drawing programs wrote long ago.
- A program that may show pictures from elsewhere, as voyager does, fetches them itself by its own rules.

## Alternatives considered

- **Icons as Cyrius code**, made from SVG files by a script, as the mouse pointers are. It needs no reader and is the least work for a few
  drawings of one size. For a set that several programs share, at every size, each change would mean a new release of each of them, and
  voyager would still need the reader.
- **Icons as PNG files** in several sizes. chitra reads them today. They do not take the colour of a theme, and blur between their sizes.
