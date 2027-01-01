#!/usr/bin/env python3
"""against-chromium.py — does rekhachitra draw what Chromium draws? Both draw the same files, and every pixel is compared. librsvg
draws them too, for where the two others do not agree.

  cyrius build programs/rkc.cyr build/rkc
  python3 scripts/against-chromium.py FILE.svg FOLDER ...      # folders with all below them
  python3 scripts/against-chromium.py --sample 400 FOLDER ...  # a part of them, always the same one
  python3 scripts/against-chromium.py --cases                  # the short ones of scripts/cases.py, one property each

Needs `chromium`, `rsvg-convert`, `magick` and python-numpy. Other options: --sizes 16,24,44,256 (the longer side, in pixels),
--list N (how many of the worst are named), --sheet N (a sheet of that many good ones, evenly chosen, at the sizes of --sheet-sizes,
instead of the worst), --each (a line for every file).

Each file is drawn on white and on black, and the larger difference counts, so that white on white is seen and a wrong alpha is too.
With --area, up to 64 px, all three are also compared with what each pixel should have: Chromium's picture at eight times the size, made smaller. At the
edge of a circle Chromium itself is off by up to 80 levels, so a mean of 1 or 2 against it says nothing at 16 px. (ADR 003)
Per file and size it says: the mean difference over all pixels in levels of 255, the largest one, and how many pixels of a hundred are
off by more than 32 levels (an eighth). Files that need what is not here yet are counted apart, by what they need.

Pictures go to build/against/: worst.png has, from left to right, ours, Chromium's, librsvg's, and where the first two differ.
Exit 0 = every file that needs nothing is near enough, 1 = some are not, 2 = a program is missing, or there are no files.
"""
import argparse, collections, hashlib, html, os, re, shutil, struct, subprocess, sys, zlib
from concurrent.futures import ThreadPoolExecutor
import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
OUT = os.path.join(ROOT, "build/against")
RKC = os.path.join(ROOT, "build/rkc")
CHROME = shutil.which("chromium") or shutil.which("google-chrome-stable") or shutil.which("google-chrome")
NEAR = (6.0, 2.0)          # a file is near enough with a mean below the first and fewer pixels of a hundred off than the second

def limited(): import resource; resource.setrlimit(resource.RLIMIT_AS, (8 << 30, 8 << 30))

def rkc(*args):
    r = subprocess.run(["nice", RKC, *map(str, args)], capture_output=True, text=True, timeout=60, preexec_fn=limited)
    return r.returncode, r.stdout

def ppm(path):
    d = open(path, "rb").read(); os.unlink(path)
    p = d.split(b"\n", 3); w, h = map(int, p[1].split())
    return np.frombuffer(p[3], np.uint8).reshape(h, w, 3)

def write_png(path, a):
    h, w = a.shape[:2]
    c = lambda t, b: struct.pack(">I", len(b)) + t + b + struct.pack(">I", zlib.crc32(t + b))
    rows = b"".join(b"\0" + a[y].tobytes() for y in range(h))
    open(path, "wb").write(b"\x89PNG\r\n\x1a\n" + c(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)) + c(b"IDAT", zlib.compress(rows, 6)) + c(b"IEND", b""))

def raw(files, sizes):
    """The pixels of many PNGs at once"""
    if not files: return []
    d = subprocess.run(["magick", *files, "-alpha", "off", "-depth", "8", "rgb:-"], capture_output=True).stdout
    out, at = [], 0
    for w, h in sizes:
        out.append(np.frombuffer(d, np.uint8, w * h * 3, at).reshape(h, w, 3)); at += w * h * 3
    return out

def chromium(files, sizes, ground):
    """One page with all of them, in rows"""
    side = max(max(s) for s in sizes); cols = max(1, min(4000 // side, 12)); per = min(cols * cols, 144); out = []
    for start in range(0, len(files), per):
        part = list(zip(files, sizes))[start:start + per]; rows = (len(part) + cols - 1) // cols
        page = f"<!doctype html><style>body{{margin:0;background:{ground}}}img{{position:absolute}}</style>"
        for i, (f, (w, h)) in enumerate(part):
            page += f'<img style="left:{i % cols * side}px;top:{i // cols * side}px;width:{w}px;height:{h}px" onerror="this.remove()" src="{html.escape(os.path.basename(f))}">'
        open(f"{OUT}/page.html", "w").write(page)
        shot = f"{OUT}/shot.png"
        for again in range(3):                                     # now and then it hangs, and not the next time
            try:
                subprocess.run(["nice", CHROME, "--headless", "--disable-gpu", "--no-first-run", "--hide-scrollbars", "--force-device-scale-factor=1",
                    f"--user-data-dir={OUT}/profile{again}", f"--window-size={cols * side},{rows * side}", f"--screenshot={shot}", f"file://{OUT}/page.html"],
                    capture_output=True, timeout=60)
                break
            except subprocess.TimeoutExpired: print("Chromium hangs, once more", file=sys.stderr)
        else: raise SystemExit("Chromium gives no picture")
        a = raw([shot], [(cols * side, rows * side)])[0]; os.unlink(shot)
        for i, (f, (w, h)) in enumerate(part):
            y, x = i // cols * side, i % cols * side; out.append(a[y:y + h, x:x + w].copy())
    return out

def rsvg(files, sizes, ground):
    def one(i):
        o = f"{OUT}/r{i}.png"; w, h = sizes[i]
        subprocess.run(["nice", "rsvg-convert", "-w", str(w), "-h", str(h), "-b", ground, "-o", o, files[i]], capture_output=True)
        return o if os.path.exists(o) else None
    with ThreadPoolExecutor(4) as pool: names = list(pool.map(one, range(len(files))))
    have = [i for i, n in enumerate(names) if n]; out = [None] * len(files)
    for k in range(0, len(have), 200):
        for i, a in zip(have[k:k + 200], raw([names[i] for i in have[k:k + 200]], [sizes[i] for i in have[k:k + 200]])): out[i] = a
    for i in have: os.unlink(names[i])
    return out

def ours(files, sizes, ground):
    def one(i):
        o = f"{OUT}/o{i}.ppm"; code, said = rkc(files[i], *sizes[i], o, ground[1:])
        return ppm(o) if code == 0 else None
    with ThreadPoolExecutor(4) as pool: return list(pool.map(one, range(len(files))))

def differ(a, b):
    d = np.abs(a.astype(int) - b.astype(int)).max(axis=2)
    return d

def numbers(d): return float(d.mean()), int(d.max()), float((d > 32).mean() * 100)

def blow(a, side):
    k = max(1, side // max(a.shape[:2])); a = a.repeat(k, 0).repeat(k, 1)
    out = np.full((side, side, 3), 200, np.uint8); out[:min(side, a.shape[0]), :min(side, a.shape[1])] = a[:side, :side]
    return out

def main():
    p = argparse.ArgumentParser(); p.add_argument("files", nargs="*"); p.add_argument("--sample", type=int); p.add_argument("--cases", action="store_true")
    p.add_argument("--sizes", default="16,24,44,256"); p.add_argument("--list", type=int, default=15); p.add_argument("--each", action="store_true"); p.add_argument("--area", action="store_true")
    p.add_argument("--sheet", type=int); p.add_argument("--sheet-sizes", default="24,44"); p.add_argument("--grep", default="")
    p.add_argument("--rkc")                                         # another build of the tool, to measure a change
    o = p.parse_args()
    if not (CHROME and shutil.which("rsvg-convert") and shutil.which("magick")): print("a program is missing"); return 2
    global RKC
    if o.rkc: RKC = os.path.abspath(o.rkc)
    shutil.rmtree(OUT, ignore_errors=True); os.makedirs(OUT)
    sizes = [int(s) for s in o.sizes.split(",")]
    names, copies, seen, known = [], [], set(), {}
    if o.cases:
        sys.path.insert(0, os.path.join(ROOT, "scripts")); import cases
        known = cases.KNOWN
        items = [(n, s.encode() if isinstance(s, str) else s) for n, s in cases.CASES if o.grep in n]
    else:
        paths = []
        for f in o.files:
            if os.path.isdir(f): paths += [os.path.join(d, n) for d, _, ns in os.walk(f) for n in ns if n.endswith(".svg")]
            else: paths.append(f)
        items = []
        for f in sorted(paths):
            try: d = open(f, "rb").read()
            except OSError: continue
            h = hashlib.sha1(d).hexdigest()
            if h not in seen and o.grep in f: seen.add(h); items.append((f, d, h))
        if o.sample and len(items) > o.sample: items = sorted(sorted(items, key=lambda i: i[2])[:o.sample])
        items = [(f, d) for f, d, h in items]
    if not items: print("no files"); return 2
    for i, (n, d) in enumerate(items):
        c = f"{OUT}/{i}.svg"; open(c, "wb").write(d); names.append(n); copies.append(c)
    with ThreadPoolExecutor(4) as pool: said = list(pool.map(rkc, copies))
    needs, ratio, refused = [], [], collections.Counter()
    for code, text in said:
        needs.append([l.split()[1] for l in text.splitlines() if l.startswith("passed ")])
        m = re.search(r"^size (\d+) (\d+)", text, re.M)
        ratio.append((max(1, int(m[1])), max(1, int(m[2]))) if m else (1, 1))
        if code != 0: refused[text.strip()] += 1
    print(f"{len(names)} files, {sum(refused.values())} refused, {sum(1 for (c, _), n in zip(said, needs) if c == 0 and n)} that need what is not here")
    for (c, t), n in zip(said, names):
        if c != 0 and not o.cases: print(f"  refused: {n}: {t.strip()}")
    for k, v in collections.Counter(x for n in needs for x in n).most_common(): print(f"  need {k}: {v} files")
    worst, bad, pictures, table = [], set(), {}, {}
    for size in sizes:
        box = [(size, max(1, round(size * h / w))) if w >= h else (max(1, round(size * w / h)), size) for w, h in ratio]
        per = {}
        for ground in ("#ffffff", "#000000"):
            a, b, r = ours(copies, box, ground), chromium(copies, box, ground), rsvg(copies, box, ground)
            for i in range(len(names)):
                mine = a[i] if a[i] is not None else np.full((box[i][1], box[i][0], 3), 255 if ground == "#ffffff" else 0, np.uint8)
                d = differ(mine, b[i]); dr = differ(r[i], b[i]) if r[i] is not None else None
                if i not in per or d.mean() > per[i][0].mean(): per[i] = (d, dr, mine, b[i], r[i])
        good = [i for i in range(len(names)) if (o.cases or said[i][0] == 0) and not needs[i] and names[i] not in known]
        rows = {i: (numbers(per[i][0]), numbers(per[i][1]) if per[i][1] is not None else None) for i in range(len(names))}
        table[size] = rows
        for i in good:
            pictures[i, size] = per[i]
            if rows[i][0][0] >= NEAR[0] or rows[i][0][2] >= NEAR[1]: bad.add(i)
            worst.append((rows[i][0][2], rows[i][0][0], i, size))
        for label, group in (("need nothing", good), ("need something", [i for i in range(len(names)) if needs[i]])):
            if not group: continue
            m = np.array([rows[i][0] for i in group]); rr = np.array([rows[i][1] for i in group if rows[i][1]])
            print(f"{size:4} px, {len(group):4} that {label}: mean {m[:,0].mean():.2f} (median {np.median(m[:,0]):.2f}, 95th {np.percentile(m[:,0], 95):.2f}), "
                  f"over an eighth {m[:,2].mean():.2f} % of pixels (95th {np.percentile(m[:,2], 95):.2f} %), files near enough {((m[:,0] < NEAR[0]) & (m[:,2] < NEAR[1])).mean() * 100:.1f} %"
                  f" | librsvg: mean {rr[:,0].mean():.2f}, over an eighth {rr[:,2].mean():.2f} %")
        if o.area and size <= 64:
            large = chromium([copies[i] for i in good], [(box[i][0] * 8, box[i][1] * 8) for i in good], "#ffffff")
            true = [a.reshape(a.shape[0] // 8, 8, a.shape[1] // 8, 8, 3).astype(float).mean(axis=(1, 3)) for a in large]
            files, sides = [copies[i] for i in good], [box[i] for i in good]
            for who, draw in (("ours", ours), ("Chromium", chromium), ("librsvg", rsvg)):
                m = np.array([numbers(np.abs(a.astype(float) - t).max(axis=2)) for a, t in zip(draw(files, sides, "#ffffff"), true) if a is not None])
                print(f"{size:4} px, against the true areas: {who}: mean {m[:,0].mean():.2f}, largest {m[:,1].mean():.0f} on average, over an eighth {m[:,2].mean():.2f} %")
    if o.each:
        for i, n in enumerate(names): print(n, *(f"{s}:{table[s][i][0][0]:.2f}/{table[s][i][0][1]}/{table[s][i][0][2]:.1f}%" for s in sizes), *needs[i])
    worst.sort(reverse=True)
    seen, shown = set(), []
    for off, mean, i, size in worst:
        if i in seen: continue
        seen.add(i); shown.append((i, size))
        if len(shown) <= o.list:
            r = table[size][i][1]
            print(f"  {size:3} px: mean {mean:6.2f}, largest {table[size][i][0][1]:3}, {off:5.2f} % over an eighth | librsvg {r[0] if r else -1:6.2f} {r[2] if r else -1:5.2f} % | {names[i]}")
    for n in sorted(set(known) & set(names)): print(f"  on purpose: {n}: {known[n]}")
    if o.sheet:
        ss = [int(s) for s in o.sheet_sizes.split(",")]; pick = sorted(seen); pick = [pick[k * len(pick) // o.sheet] for k in range(min(o.sheet, len(pick)))]
        gap = lambda a, left, right: np.pad(a, ((6, 6), (left, right), (0, 0)), constant_values=200)       # ours, and Chromium's beside it
        cells = [np.hstack([np.hstack([gap(blow(pictures[i, s][2], 264), 6, 0), gap(blow(pictures[i, s][3], 264), 6, 24)]) for s in ss]) for i in pick]
        while len(cells) % 2: cells.append(np.full_like(cells[0], 255))
        sheet = np.vstack([np.hstack(cells[k:k + 2]) for k in range(0, len(cells), 2)])
        write_png(f"{OUT}/sheet.png", sheet); open(f"{OUT}/sheet.txt", "w").write("\n".join(names[i] for i in pick) + "\n")
    if shown:
        rows = []
        for i, size in shown[:12]:
            d, dr, mine, c, r = pictures[i, size]
            rows.append(np.hstack([blow(x, 264) for x in (mine, c, r if r is not None else c * 0, np.repeat(d.astype(np.uint8)[:, :, None], 3, 2))]))
        write_png(f"{OUT}/worst.png", np.vstack(rows))
    for c in copies: os.unlink(c)
    for k in range(3): shutil.rmtree(f"{OUT}/profile{k}", ignore_errors=True)
    print(f"{len(bad)} files that need nothing are not near enough (mean under {NEAR[0]}, pixels over an eighth under {NEAR[1]} %)")
    return 1 if bad else 0

if __name__ == "__main__": sys.exit(main())
