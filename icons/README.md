# The icons of AGNOS

One set for the whole system, so that a folder looks the same everywhere.

| Folder | What | Drawn |
|---|---|---|
| `files/` | folder, open folder, home, disk, and a file by what it is: text, source, font, picture, sound, video, archive, program, link, or any other | folders solid, the rest in lines |
| `programs/` | one for each program, by the name it is started with, and `quit`, `restart` and `power-off` | solid |

So a folder stands out from the files at a glance, and a program from both. One program is drawn open: demiurge, whose sign is Saturn's black cube.
Solid, it would be a light cube on a dark theme. Its faces have 42, 16 and 0 percent of the ink, and its edges all of it.

## How one is drawn

- On a grid of 24 by 24, for 16, 24 and 44 pixels.
- **In one colour, `currentColor`**, which the program gives: the ink of the theme, and the ink of the accent on a row that is chosen. An icon names
  no colour of its own, the crab neither.
- **Whole pixels at 16.** A level or upright edge of something solid stands at a multiple of 1.5 where it can. A line in `files/` is 1.5 wide, and
  its middle is at 0.75 and a multiple of 1.5. What is round or aslant is free.
- Paths, circles, ellipses, groups and transforms, and nothing else: no style sheet, no gradient, no mask, no text. What rekhachitra 0.1.0 reads is
  enough for all of them.
- It is looked at enlarged at 16 pixels, on a dark and on a light theme, before it is added.

## Where they will be

They are here for now. When there are many of them, they get a repository of their own (the maintainer, 2027-01-01). So this folder stands alone:
nothing in `src/` names a file in it, and a program takes the icons and the library separately.

## A set in colour, perhaps

A second set may come, with colours of its own (the maintainer, 2027-01-01). Two drawings for it exist already, each in the repository of its program:
`share/icons/pygmalion-alive.svg` in pygmalion, the statue as it comes to life, and `share/icons/demiurge.svg` in demiurge, the cube in black. Both are
shapes with one colour each, which rekhachitra reads today.

`icons.cyr` has them all as text, for a program that has them compiled in. `make.py` writes it out of the files: run it after a change here, and then
`cyrius distlib --all`. Released, it is `dist/rekhachitra-icons.cyr`.
