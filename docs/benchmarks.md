# What it costs

`cyrius bench tests/rekhachitra.bcyr`, or the program that the gates build, `build/bench`. Measured on 2027-01-01 on an AMD Ryzen 7 5800H, on a
machine that others used as well, which is why the least of many runs counts (2,000 for an icon, 3 to 5 for the map), and the best of three such
rounds. Linux, x86_64, cyrius 6.7.24. ⚠ Nothing has been measured on AGNOS or on aarch64 hardware.

| | read | 16 px | 24 px | 44 px | 256 px | 1,000 px |
|---|---|---|---|---|---|---|
| a clock of three strokes, 256 bytes | 8 us | 78 us | 98 us | 175 us | 1.1 ms | |
| a folder, one outline with 10 curves, 593 bytes | 20 us | 17 us | 21 us | 40 us | 0.58 ms | |
| a map of 9,000 areas with an edge each, 2.5 MB | 101 ms | | | | 0.88 s | 1.1 s |

- **An icon is read in 10 to 20 us and drawn at 24 pixels in 20 to 100.** A program that shows the same icon many times keeps its pixels anyway.
- Strokes cost more than fills: a stroke becomes pieces, and those that may lie over each other are filled twice
  ([ADR 003](adr/003-strokes-and-edges.md)).
- A tenth to a half of the reading is the question whether an outline crosses itself. It is asked once, and the fill that it saves takes three to
  five times as long as the other: an icon whose outline does cross itself takes 0.2 to 0.5 ms at 24 pixels.
- librsvg takes half as long for the map at 1,000 pixels: 0.59 s from the file to a PNG, and `rkc` 1.2 s to a PPM.

## Memory

A document has 16 bytes for each point of its outlines, one for each command, 112 for each shape, and what its different looks and transforms
take. The clock takes 2.0 KB, the folder 2.2 KB and the map 8.4 MB. While it is read an icon takes 130 KB and the map 18 MB. A draw takes blocks
of 64 KB from the document's allocator, one for an icon, and gives them back. sadish takes 0.7 MB once for the life of the process, and keeps the
largest shape's lines.

## The limit for one draw

Work is counted in steps of about 10 ns. What a pixel, a line in a row and a piece of a stroke are worth stands where they are spent, in
`src/draw.cyr`, `src/flatten.cyr` and `src/stroke.cyr`, and how many there are in `src/limits.cyr`. Forty files that were made to be slow, or
that only are large, were drawn with both the clock and the count: a second that was counted took between 0.5 and 2.2 seconds, and less where the
count is for a part that was refused before it began. These are some of them, with the patience that a draw has when nobody says another. Where
there are two times, the second one is from when the machine was busy.

| | size | pixels | answer | after |
|---|---|---|---|---|
| a pattern of 250,000 dashes, 80,000 parts that begin behind them | 1.0 MB | 24 | drawn | 0.04 to 0.09 s |
| 400,000 round corners of a stroke that is 2,000 wide | 1.0 MB | 24 | `RKC_ERR_WORK` | 2 to 4 s |
| four paths of 998,000 corners above the picture | 10 MB | 24 | `RKC_ERR_WORK` | 5 to 11 s |
| 254 inner `<svg>` around 400,000 shapes | 8 MB | 24 | drawn | 0.9 to 2 s |
| 355 squares as large as the picture | 11 KB | 1,000 | `RKC_ERR_WORK` | 2 to 4 s |
| 15 see-through groups in each other | 1 KB | 3,840 | `RKC_ERR_MEMORY` | 0.8 to 1.8 s, 400 MB with the surface |
| 50 circles in each other | 3 KB | 3,840 | drawn | 0.1 to 0.3 s |
| 40 frames in each other | 3 KB | 3,840 | drawn | 0.6 to 1.3 s |
| a map of 55,000 areas with an edge each | 12 MB | 1,000 | drawn | 2.1 to 4.4 s |

Reading has no such count. It is linear: the slowest of eight files of 6 to 16 MB that were made for it took 0.7 to 1.5 seconds.
