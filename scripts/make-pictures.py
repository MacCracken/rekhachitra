#!/usr/bin/env python3
"""make-pictures.py — writes tests/pictures.tcyr: the cases of scripts/cases.py with the pixels that Chromium gives them, so that the
suite needs no browser. Run it after a change to the cases; a change to the library never needs it.

  python3 scripts/make-pictures.py

Each case is drawn at 40 x 40. Of a black one the darkness is kept, as the mean of 8 x 8 fields; of one with colours red, green and blue
of 4 x 4 fields. What Chromium does not draw at all, because it is no XML, is a case of its own. Those in cases.KNOWN are left out.
"""
import importlib.util, os, re, shutil, subprocess, sys
import numpy as np
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import cases
spec = importlib.util.spec_from_file_location("against", os.path.join(ROOT, "scripts/against-chromium.py"))
against = importlib.util.module_from_spec(spec); spec.loader.exec_module(against)

def broken(files):
    """Which of them Chromium does not take for a picture"""
    page = "<!doctype html><body><script>onload=()=>{document.body.innerHTML='<pre id=o>'+[...document.images].map(i=>i.naturalWidth?1:0).join('')+'</pre>'}</script>"
    open(f"{against.OUT}/all.html", "w").write(page + "".join(f'<img src="{os.path.basename(f)}">' for f in files))
    dom = subprocess.run(["nice", against.CHROME, "--headless", "--disable-gpu", "--no-first-run", f"--user-data-dir={against.OUT}/profile-b", "--dump-dom", f"file://{against.OUT}/all.html"],
        capture_output=True, text=True, timeout=60).stdout
    return [c == "0" for c in re.search(r'<pre id="o">([01]+)</pre>', dom)[1]]

def quoted(b):
    """Bytes as strings of Cyrius, in lines that are not too long"""
    parts, line = [], ""
    for c in b:
        t = {34: '\\"', 92: "\\\\", 10: "\\n", 9: "\\t", 13: "\\r"}.get(c) or (chr(c) if 32 <= c < 127 else f"\\x{c:02X}")
        if len(line) + len(t) > 100: parts.append(line); line = ""
        line += t
    return [f'"{p}"' for p in parts + [line]]

def call(fn, *args):
    out = f"    {fn}("
    for i, a in enumerate(args):
        end = ", " if i < len(args) - 1 else ");"
        for k, piece in enumerate(a):
            last = k == len(a) - 1
            if len(out.split("\n")[-1]) + len(piece) > 112: out = out.rstrip() + "\n      "
            out += piece + (end if last else " + ")
    return out.rstrip() + "\n"

def main():
    todo = [(n, s.encode() if isinstance(s, str) else s) for n, s in cases.CASES if n not in cases.KNOWN]
    against.OUT = os.path.join(ROOT, "build/pictures-of-cases"); shutil.rmtree(against.OUT, ignore_errors=True); os.makedirs(against.OUT)
    files = []
    for i, (n, d) in enumerate(todo): files.append(f"{against.OUT}/{i}.svg"); open(files[-1], "wb").write(d)
    size = [(40, 40)] * len(files)
    white, black = against.chromium(files, size, "#ffffff"), against.chromium(files, size, "#000000")
    bad = broken(files); assert len(bad) == len(files)
    groups = {}
    for (n, d), w, b, no in zip(todo, white, black, bad):
        # On nothing both grounds are still there.
        if no and n.startswith("xml: "): c = call("t_refused", quoted(n.encode()), quoted(d), [str(len(d))])
        elif (w == 255).all() and (b == 0).all(): c = call("t_empty", quoted(n.encode()), quoted(d))
        elif (b == 0).all():
            v = (255 - w[:, :, 0].astype(float)).reshape(8, 5, 8, 5).mean(axis=(1, 3))
            c = call("t_black", quoted(n.encode()), quoted(d), quoted("".join(f"{int(x + .5):02x}" for x in v.ravel()).encode()))
        else:
            v = w.astype(float).reshape(4, 10, 4, 10, 3).mean(axis=(1, 3))
            c = call("t_colours", quoted(n.encode()), quoted(d), quoted("".join(f"{int(x + .5):02x}" for x in v.ravel()).encode()))
        groups.setdefault(re.sub(r"\W", "_", n.split(":")[0]).lower(), []).append(c)
    shutil.rmtree(against.OUT)
    out = open(os.path.join(ROOT, "tests/pictures.head")).read()
    names = []
    for g, calls in groups.items():
        for k in range(0, len(calls), 40):
            names.append(f"p_{g}_{k // 40}"); out += f"fn {names[-1]}(): i64 {{\n" + "".join(calls[k:k + 40]) + "    return 0;\n}\n\n"
    out += "fn main() {\n    t_begin();\n" + "".join(f"    {n}();\n" for n in names) + "    println(\"the sum of all pixels:\");\n    println_int(p_hash);\n    return t_end();\n}\nvar ec = main();\nsys_exit_group(ec);\n"
    open(os.path.join(ROOT, "tests/pictures.tcyr"), "w").write(out)
    subprocess.run(["cyrius", "fmt", "tests/pictures.tcyr"], cwd=ROOT, check=True)
    print(f"{len(todo)} cases")

main()
