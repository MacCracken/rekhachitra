#!/usr/bin/env python3
"""make.py — writes icons.cyr out of the SVG files beside it: a program that wants the icons compiled in takes that.

  python3 icons/make.py            writes it
  python3 icons/make.py --check    only says whether it is of these files; scripts/gates.sh asks
"""
import glob, os, re, sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
WIDTH = 100
HEAD = '''# icons.cyr — the icons of AGNOS, each as the text of its SVG. ⚠ Written by icons/make.py out of the files beside it:
# change those, and run it again. It needs `string` of the standard library, and nothing else.

# The SVG of the icon `name`, as "files/folder" or "programs/crab": a C string, or 0 when there is none.
fn agnos_icon(name): i64 {
'''


def packed(path):
    """The file without what only its reader in an editor needs, in single quotes"""
    text = open(path, encoding="ascii").read()
    ET.fromstring(text)
    assert "'" not in text and "\\" not in text and "<!--" not in text, path
    return re.sub(r">\s+<", "><", text.strip()).replace('"', "'")


def literal(text):
    """`return` and the text in pieces that fit into a line"""
    pieces = [text[i:i + WIDTH] for i in range(0, len(text), WIDTH)]
    return "        return " + "\n            + ".join('"%s"' % p for p in pieces) + ";\n"


names = sorted(os.path.relpath(p, HERE)[:-4] for p in glob.glob(os.path.join(HERE, "*/*.svg")))
out = HEAD
for n in names:
    out += '    if (streq(name, "%s") == 1) {\n%s    }\n' % (n, literal(packed(os.path.join(HERE, n + ".svg"))))
out += '    return 0;\n}\n\n# Their names in order, as a program that shows them all needs them: the i-th, or 0 behind the last.\n'
out += "fn agnos_icon_name(i): i64 {\n" + "".join('    if (i == %d) { return "%s"; }\n' % x for x in enumerate(names)) + "    return 0;\n}\n"
to = os.path.join(HERE, "icons.cyr")
if "--check" in sys.argv:
    if not os.path.exists(to) or open(to, encoding="utf-8").read() != out: sys.exit("icons/icons.cyr is not of these files: python3 icons/make.py")
else:
    open(to, "w", encoding="utf-8").write(out)
    print(len(names), "icons,", len(out), "bytes")
