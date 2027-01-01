# Using rekhachitra

Every call, what it takes and what it promises. The comment over each one in `src/` is what counts where this page is different.

## Before reading

`rkc_is_svg(src, len)` is 1 when the first element of these bytes is `<svg>`, and reads no further. It is how a program with several readers
chooses one. ⚠ A `.svgz` is an SVG packed with gzip: unpack it first.

## Reading

```
rkc_read(a, src, len, err_out)
```

A document, or 0. `a` is the [Allocator](https://github.com/MacCracken/cyrius) of the standard library that everything comes from and goes back
to, `fl_allocator()` for most programs, or 0 for the global heap. That one has no free, so what a document gives back is kept for the next
one there, and the heap does not grow by reading and freeing either way. ⚠ It does not shrink either: after one very large file up to a few hundred MB
stay with the process. A program that opens files of strangers takes `fl_allocator()`.

⚠ **An arena is not for a program that draws in a loop.** Each draw takes its memory from the same allocator, 70 KB for an icon, and gives it
back, and an arena takes nothing back. It is for a document that is read, drawn a few times, and gone with the next reset.

`src` is UTF-8 and need not end in a 0. It may go away after the call.

`err_out` is 16 bytes of yours, or 0. When the answer is 0, `rkc_err_code(err_out)` is one of `RKC_ERR_*`, `rkc_err_line(err_out)` the line in the
file, from 1 on, and `rkc_err_name(code)` says it in words. A file that is refused has given everything back.

What is not well-formed XML is refused as a whole, as in a browser. A fault in the data of a path, in `points` or in a list of transforms is
not: what stands before it is drawn, by SVG 2. A colour or a number that cannot be read leaves the property as it was.

`rkc_free(doc)` gives back everything a document has. 0 is passed over. ⚠ Once for each document: a second call for the same one is as wrong as
any use of memory that was given back, and with 0 for the allocator it ends the program.

## Its own size

`rkc_width(doc)` and `rkc_height(doc)` are whole CSS pixels, as a browser takes them for an `<img>` that says nothing itself: from `width` and
`height`; from the shape of `viewBox` for what they leave open; 300 x 150 when nothing says anything. `rkc_said(doc)` tells these apart:
`RKC_SAID_WIDTH`, `RKC_SAID_HEIGHT` and `RKC_SAID_VIEWBOX`, added up. For an icon none of this matters: draw it at the size you want.

A file without a `viewBox` that says no width or no height and has shapes in percent is a different picture at every size. Its bytes stay with
the document, and it is read again in each draw.

## Drawing

```
rkc_draw(doc, surface, x, y, w, h, ink)
```

Into the `w` x `h` pixels at `(x, y)` of an `SdSurface`, over what is there. What is outside of the surface is left out. `preserveAspectRatio` counts
in this box, so a round icon stays round in one that is not square.

`ink` is a colour of sadish's (`sd_rgb`, `sd_rgba`). It is what `currentColor` means in the file where the file does not say so itself. ⚠ A shape that
says nothing about its fill is black, by SVG, and not in the ink. To put one colour on a whole picture, whatever is in it, take `rkc_coverage`.

`rkc_draw` is for an opaque surface: every pixel that it touches becomes opaque. `rkc_draw_premul` is for one with an alpha of its own, with colours
multiplied by it, as sadish's `premul.cyr` and the compositor have them. A window that can be seen through needs the second one.

```
rkc_coverage(doc, to, stride, w, h)
```

The alpha of the picture alone, a byte a pixel, into the `w` x `h` bytes at `to`, whose rows begin `stride` bytes apart. What was there is overwritten.

All three answer `RKC_OK`, or `RKC_ERR_SIZE` above 16,000 pixels, `RKC_ERR_ARGS`, `RKC_ERR_MEMORY` or `RKC_ERR_WORK`. ⚠ After the last two a part of
the picture is there.

`RKC_ERR_MEMORY` says that the allocator had nothing left, or that the draw had as much as one may have: 128 MB, and 16 bytes more for each pixel
that is on the surface.

```
rkc_patience(doc, ms)
```

`RKC_ERR_WORK` is for a file that would take far longer than anyone waits. How long that is, when nobody has said: a fifth of a second, three
seconds more for each million pixels on the surface and eight for each million points in the file, and never more than ten. These are seconds of
a desktop processor, and about right: the work is counted and not measured, so that a file ends at the same place every time and everywhere.
Numbers are in [benchmarks](../benchmarks.md).

`rkc_patience` sets another number for one document, in milliseconds, and 0 goes back to this one. A file manager that shows a folder of
strangers' files, and has to answer the mouse in between, takes 20 or so for each: an icon needs a tenth of one. ⚠ A program that draws the same
picture in every frame keeps its pixels. That costs nothing at all.

## What was passed over

`rkc_passed_count(doc)`, `rkc_passed_name(doc, i)` and `rkc_passed_times(doc, i)`: by name, each once, what the file asks for, would change the
picture, and is not here: elements (`text`, `image`, `use`), properties (`mix-blend-mode`), functions in values (`var()`). A gradient, a pattern,
a `clipPath`, a `mask`, a `marker` or a `filter` is named when something that is drawn refers to it, and not for lying in `<defs>`. Units that
are not read are named as well (`vw`), and a `\` in `style`, for what it hides is not read. 0 means that there was none of these.

A shape whose fill is a gradient is drawn in the colour that stands after it (`url(#a) red`), or not filled.

## ⚠ One thread

sadish keeps what it fills with in globals, and so do the lists of blocks here. Several documents may be in use at once, and one may be drawn
while another is read, but all of it from one thread, or behind one lock.

sadish takes memory once for the life of the process, 0.7 MB and more for very large shapes, from the global heap. Its allocation hook
(`sd_alloc_set`) is set during a draw and put back after it.
