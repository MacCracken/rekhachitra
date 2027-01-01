"""cases.py — short files with one property each, for scripts/against-chromium.py --cases. What a browser makes of each is the answer
that counts, and the numbers in tests/*.tcyr were read from the same pictures.

KNOWN names the ones where rekhachitra does something else on purpose, and why.
"""
N = 'xmlns="http://www.w3.org/2000/svg"'

def svg(inner, view="0 0 40 40", more=""): return f'<svg {N} viewBox="{view}" {more}>{inner}</svg>'
def path(d, more=""): return svg(f'<path d="{d}" {more}/>')
def line(d, more="", width=6): return svg(f'<path d="{d}" fill="none" stroke="#235" stroke-width="{width}" {more}/>')

FULL = '<rect width="40" height="40"/>'
CASES = []
def add(name, s): CASES.append((name, s))

# ---- XML: what is not well-formed is not drawn at all ----
for name, s in {
    "xml: no namespace at all": '<svg viewBox="0 0 40 40">' + FULL + '</svg>',
    "xml: undeclared prefix of an element": svg(FULL + "<x:y/>"),
    "xml: undeclared prefix of an attribute": svg('<rect width="40" height="40" x:y="1"/>'),
    "xml: xlink without its declaration": svg('<rect width="40" height="40" xlink:href="#a"/>'),
    "xml: an attribute twice": svg('<rect width="40" width="40" height="40"/>'),
    "xml: -- in a comment": svg("<!-- a -- b -->" + FULL),
    "xml: a comment ends in --->": svg("<!-- a --->" + FULL),
    "xml: unknown entity": svg(FULL + "&nbsp;"),
    "xml: & alone": svg(FULL + "a & b"),
    "xml: < in an attribute": svg('<rect width="40" height="40" id="a<b"/>'),
    "xml: cut off": svg(FULL)[:-6],
    "xml: tags crossed": svg("<g>" + FULL)[:-6] + "</svg></g>",
    "xml: text after the end": svg(FULL) + "x",
    "xml: a second root": svg(FULL) + "<svg/>",
    "xml: comment and instruction after the end": svg(FULL) + "<!-- a --> <?b?>\n",
    "xml: a control character": svg(FULL + "\x01"),
    "xml: a byte that is no UTF-8": svg(FULL + "@").encode().replace(b"@", b"\xff"),
    "xml: a cut character in an attribute": svg('<rect width="40" height="40" id="@"/>').encode().replace(b"@", b"\xc3"),
    "xml: a blank before the declaration": ' <?xml version="1.0"?>' + svg(FULL),
    "xml: ISO-8859-1 without need": '<?xml version="1.0" encoding="iso-8859-1"?>' + svg(FULL),
    "xml: value without quotes": svg('<rect width=40 height="40"/>'),
    "xml: no blank between attributes": svg('<rect width="40"height="40"/>'),
    "xml: attribute without a value": svg('<rect width="40" height="40" a/>'),
    "xml: an entity of its own": '<!DOCTYPE svg [<!ENTITY a "40">]>' + svg('<rect width="&a;" height="40"/>'),
    "xml: ]]> in text": svg(FULL + "]]>"),
    "xml: a name that begins with a digit": svg(FULL + "<1a/>"),
    "xml: numbered characters": svg('<rect width="&#52;0" height="&#x34;0"/>'),
    "xml: character 0": svg(FULL + "&#0;"),
    "xml: a surrogate": svg(FULL + "&#xD800;"),
    "xml: blanks in end tags": svg('<rect width="40" height="40"></rect >')[:-6] + "</svg >",
    "xml: a blank after <": svg('< rect width="40" height="40"/>'),
    "xml: a declaration inside": svg('<?xml version="1.0"?>' + FULL),
    "xml: a DOCTYPE inside": svg("<!DOCTYPE svg>" + FULL),
    "xml: a DOCTYPE": '<?xml version="1.0"?>\n<!DOCTYPE svg PUBLIC "-//W3C//DTD SVG 1.1//EN" "http://www.w3.org/Graphics/SVG/1.1/DTD/svg11.dtd">\n' + svg(FULL),
    "xml: two colons": svg(FULL + '<a:b:c xmlns:a="x"/>'),
    "xml: a prefix for SVG": f'<s:svg xmlns:s="http://www.w3.org/2000/svg" viewBox="0 0 40 40"><s:rect width="40" height="40"/></s:svg>',
    "xml: an element out of that prefix": f'<s:svg xmlns:s="http://www.w3.org/2000/svg" viewBox="0 0 40 40">{FULL}</s:svg>',
    "xml: another namespace inside": svg(f'<g xmlns="http://x">{FULL}</g>'),
    "xml: and back again": svg(f'<g xmlns="http://x"><rect {N} width="40" height="40"/></g>'),
    "xml: no namespace inside": svg('<rect xmlns="" width="40" height="40"/>'),
    "xml: entities in a value": svg('<rect width="40" height="40" id="&quot;&gt;&apos;&amp;&lt;"/>'),
    "xml: CDATA": svg("<![CDATA[<a>&b;]]>" + FULL),
    "xml: an instruction without a name": svg("<??>" + FULL),
    "xml: a comment without an end": svg(FULL + "<!-- "),
    "xml: line ends in a viewBox": f'<svg {N} viewBox="0\n0\t40 40">{FULL}</svg>',
    "xml: U+FFFE": svg(FULL + "\ufffe"),
    "xml: xml:space": svg(FULL, more='xml:space="preserve"'),
    "xml: an instruction called XML": svg("<?XML a?>" + FULL),
    "xml: a declaration without a version": '<?xml encoding="UTF-8"?>' + svg(FULL),
    "xml: a byte order mark": "\ufeff" + svg(FULL),
    "xml: a byte order mark and a declaration": '\ufeff<?xml version="1.0" encoding="UTF-8" standalone="no"?>' + svg(FULL),
}.items(): add(name, s)

# ---- path data ----
for name, d in {
    "comma before a letter": "M5,5,L35,5,35,35,5,35", "two commas": "M5 5,,35 5 35 35 5 35", "a comma first": "M,5 5 35 5 35 35 5 35", "a comma last": "M5 5H35V35H5,",
    "a point without digits": "M5. 5.H35.V35.H5.", "numbers after z": "M5 5H35V35H5z 1 1", "exponents": "M5 5H.35e2V350e-1H5", "an e alone": "M5 5H35V35H5L1e 20", "something else at the end": "M5 5H35V35H5L0 20 x",
    "the last command cut off": "M5 5H35V35H5L-9", "no M": "H35V35H5z", "m first": "m5 5h30v30h-30z", "more pairs after M": "M5 5 35 5 35 35 5 35", "more pairs after m": "m5 5 30 0 0 30-30 0",
    "l after z": "M5 5h30v15zl0 30 30 0 0-10z", "signs": "M+5+5H+35V+35H5", "no blanks": "M5-5 35 5 35 35L5 35", "two signs": "M5 5H35V35H5L--10 10",
    "numbers one after the other": "M10.5.5 30.5 10.5.5 30.5z", "H and V again": "M5 5H20 35V20 35H5", "h and v again": "m5 5h15 15v15 15h-30",
    "C": "M5 35C5 5 35 5 35 35", "c": "m5 35c0-30 30-30 30 0z", "C twice": "M5 20C5 5 15 5 20 20 25 35 35 35 35 20", "S after C": "M5 20C5 5 15 5 20 20S35 35 35 20", "S after L": "M5 20L20 20S35 35 35 5", "s after s": "M2 20c0-20 10-20 12 0s10 20 12 0s10-20 12 0",
    "S first": "M5 35S35 5 35 35", "Q": "M5 35Q20 0 35 35", "q": "m5 35q15-35 30 0", "T after Q": "M2 20Q11 0 20 20T38 20", "T after T": "M2 20Q8 0 14 20T26 20T38 20", "T after L": "M5 5L20 20T35 5V35", "T after C": "M5 5C5 20 10 20 20 20T35 35V5", "S after Q": "M5 20Q10 0 20 20S35 35 35 20", "t": "m2 20q9-20 18 0t18 0v10",
    "A": "M5 20A15 15 0 0 1 35 20", "A large": "M10 30A15 15 0 1 1 30 30", "A the other way": "M10 30A15 15 0 1 0 30 30", "A small other way": "M10 30A15 15 0 0 0 30 30", "A small": "M10 30A15 15 0 0 1 30 30", "A radii too small": "M5 20A2 1 0 0 1 35 20", "A radius 0": "M5 20A0 15 0 0 1 35 20V35", "A negative radii": "M5 20A-15-15 0 0 1 35 20",
    "A turned": "M10 10A20 8 45 0 1 30 30", "A turned large": "M10 20A16 8 -30 1 1 20 30", "A to where it is": "M5 20A15 15 0 0 1 5 20L35 20V35", "a flags without blanks": "M5 20a15 15 0 0130 0", "a flags and a point": "M5.5 20a15 15 0 01.5.5L30 30", "A flag 2": "M5 5H35V35A5 5 0 2 1 5 35", "A nearly all around": "M20 5A15 15 0 1 1 19.99 5", "A again": "M5 20A5 5 0 0 1 15 20 5 5 0 0 1 25 20 5 5 0 0 1 35 20",
    "capital and small": "M5 5l10 0L35 5l0 10V35H5", "a ring": "M5 5H35V35H5zM12 12V28H28V12z", "a ring the same way": "M5 5H35V35H5zM12 12H28V28H12z", "a star": "M20 2L31 36 2 15H38L9 36z", "open parts": "M5 5H35V15M5 20H35V35", "nothing": "", "a point": "M5 5", "a point and z": "M5 5z",
}.items():
    add("path: " + name, path(d))
add("path: a star, evenodd", path("M20 2L31 36 2 15H38L9 36z", 'fill-rule="evenodd"'))
add("path: a ring the same way, evenodd", path("M5 5H35V35H5zM12 12H28V28H12z", 'fill-rule="evenodd"'))
add("path: lines far outside", path("M-1e6 20L20-1e6 1e6 20 20 1e6z M15 15v10h10v-10z"))
add("path: curves far outside", path("M-9000 20C-9000-9000 9000-9000 9000 20L20 30z"))
add("path: a circle far larger", svg('<circle cx="20" cy="50020" r="50000"/>'))

# ---- shapes ----
for name, s in {
    "rect": '<rect x="5" y="8" width="30" height="20"/>', "rect rx": '<rect x="5" y="8" width="30" height="20" rx="8"/>', "rect ry": '<rect x="5" y="8" width="30" height="20" ry="8"/>', "rect rx ry": '<rect x="5" y="8" width="30" height="20" rx="12" ry="5"/>',
    "rect rx negative": '<rect width="40" height="40" rx="-20" ry="10"/>', "rect rx 0": '<rect width="40" height="40" rx="0" ry="10"/>', "rect rx auto": '<rect width="40" height="40" rx="auto" ry="10"/>', "rect rx too large": '<rect width="40" height="40" rx="90" ry="10"/>', "rect rx in percent": '<rect width="40" height="40" rx="25%"/>',
    "rect width negative": '<rect width="-40" height="40"/>', "rect without a width": '<rect height="40"/>', "rect width unreadable": '<rect width="40x" height="40"/>', "rect blank before the unit": '<rect width="40 px" height="40"/>', "rect blanks around": '<rect width=" 40 " height="40"/>',
    "rect in percent": '<rect x="25%" y="10%" width="50%" height="30%"/>', "rect units": '<rect x="1mm" y="1pt" width=".3in" height="1.5pc"/><rect y="30" x="2pc" width="1em" height="4px"/>', "rect ex": '<rect x="1ex" width="2ex" height="1em"/>', "rect cm and Q": '<rect width="1cm" height="20Q"/>', "rect rem": '<rect width="2rem" height="1E1"/>',
    "rect size in style": '<rect style="width:30px;height:20px;x:5px;y:5px"/>', "rect size in style without units": '<rect style="width:30;height:20"/>', "rect style before attribute": '<rect width="5" style="width:30px" height="20"/>', "rect transform in style": '<rect width="10" height="10" style="transform:scale(3)"/>',
    "circle": '<circle cx="20" cy="18" r="13.3"/>', "circle without a radius": '<circle cx="20" cy="18"/>', "circle radius negative": '<circle cx="20" cy="18" r="-5"/>', "circle radius in percent": '<circle cx="50%" cy="50%" r="30%"/>',
    "ellipse": '<ellipse cx="20" cy="18" rx="15" ry="7"/>', "ellipse rx alone": '<ellipse cx="20" cy="20" rx="15"/>', "ellipse ry alone": '<ellipse cx="20" cy="20" ry="15"/>', "ellipse ry negative": '<ellipse cx="20" cy="20" rx="15" ry="-5"/>', "ellipse ry 0": '<ellipse cx="20" cy="20" rx="15" ry="0"/>',
    "line": '<line x1="5" y1="5" x2="35" y2="25" stroke="#000" stroke-width="5"/>', "line without numbers": '<line stroke="#000" stroke-width="5" x2="30" y2="50%"/>', "line without a stroke": '<line x1="5" y1="5" x2="35" y2="25"/>',
    "polyline": '<polyline points="5,5 35,5 20,35"/>', "polyline stroke": '<polyline points="5,5 35,5 20,35" fill="none" stroke="#000" stroke-width="4"/>', "polygon stroke": '<polygon points="5,5 35,5 20,35" fill="none" stroke="#000" stroke-width="4"/>', "polygon without blanks": '<polygon points="5-5 35.5.5 20 35"/>', "polygon a number too many": '<polygon points="5,5 35,5 35,35 5,35 9"/>', "polygon fault": '<polygon points="5,5 35,5 35,35 5,35 x 9 9"/>', "polygon empty": '<polygon points=""/>',
}.items(): add("shape: " + name, svg(s))

# ---- colours ----
for i, c in enumerate(["red", "RED", "#f80", "#f808", "#ff8800", "#FF880080", "#ff88", "#ff880", "rgb(255,128,0)", "rgb( 100% , 50% , 0% )", "rgb(255 128 0)", "rgb(255 128 0 / .5)", "rgba(255,128,0,.5)", "rgba(255,128,0,50%)", "rgb(300,-5,12.5)", "RGB(1,200,3)", "rgb(1,2)",
        "hsl(30,100%,50%)", "hsl(390deg 100% 50%)", "hsl(-90,50%,25%)", "hsla(200,80%,40%,.3)", "hsl(.5turn 60% 70%)", "hsl(0,0%,50%)", "none", "NONE", "transparent", "currentColor", "currentcolor", "blorb", "", "#12345", "#ggg", "lightgoldenrodyellow", "rebeccapurple", "darkslategrey", "red;", "red !important", " red ", "url(#x)", "url(#x) red", "url(#x) none", "url('#x') blue", "url( #x )red", "#fff icc-color(a, 1)"]):
    add(f"colour: fill {c!r}", svg(f'<rect width="40" height="40" fill="{c}"/>'))
for name, s in {
    "color and currentColor": '<g color="red"><rect width="40" height="40" fill="currentColor"/></g>', "currentColor of the child": '<g color="red" fill="currentColor"><rect width="40" height="40" color="blue"/></g>', "color: currentColor": '<g color="red"><rect width="40" height="40" color="currentColor" fill="currentColor"/></g>',
    "style before attribute": '<rect width="40" height="40" style="fill:red" fill="blue"/>', "style in capitals": '<rect width="40" height="40" style="FILL:Red"/>', "style with comments": '<rect width="40" height="40" style="/* a */fill:/*b*/red/*c*/"/>', "style without ;": '<rect width="40" height="40" style="fill:red stroke:none"/>', "style: a later one that is none": '<rect width="40" height="40" style="fill:red;fill:blorb"/>', "style !important": '<rect width="40" height="40" style="fill:red ! important;fill:blue"/>', "style with odd signs": '<rect width="40" height="40" style=";;fill:red;;color;:x;stroke:url(a;b) blue;opacity:.5"/>',
    "inherit": '<g fill="red"><rect width="40" height="40" fill="inherit"/></g>', "inherit what is not inherited": '<g opacity=".5"><rect width="40" height="40" opacity="inherit"/></g>', "initial": '<g fill="red"><rect width="40" height="40" fill="initial"/></g>', "unset": '<g fill="red"><rect width="40" height="40" fill="unset"/></g>', "unreadable leaves the parent's": '<g fill="red"><rect width="40" height="40" fill="blorb"/></g>',
    "fill-opacity": '<rect width="40" height="40" fill-opacity=".3"/>', "fill-opacity percent": '<rect width="40" height="40" fill-opacity="30%"/>', "fill-opacity beyond": '<rect width="40" height="40" fill-opacity="3"/>', "both opacities": '<rect width="40" height="40" fill-opacity=".5" opacity=".5"/>', "alpha and opacity": '<rect width="40" height="40" fill="#f008" fill-opacity=".5"/>',
}.items(): add("look: " + name, svg(s))

# ---- groups ----
two = '<circle cx="15" cy="20" r="12" fill="#c33"/><circle cx="25" cy="20" r="12" fill="#36c"/>'
for name, s in {
    "opacity of a group": f'<g opacity=".5">{two}</g>', "opacity of fill and stroke": '<circle cx="20" cy="20" r="12" fill="#c33" stroke="#36c" stroke-width="8" opacity=".5"/>', "opacity in opacity": f'<g opacity=".7"><g opacity=".7">{two}</g><rect width="20" height="20"/></g>', "opacity of one": '<g opacity=".7"><g opacity=".5"><rect width="30" height="30"/></g></g>',
    "opacity 0": f'<g opacity="0">{two}</g><rect width="10" height="10"/>', "opacity of an empty group": '<g opacity=".5"><g/></g><rect width="10" height="10"/>', "opacity over another": f'<rect width="40" height="20" fill="#3c3"/><g opacity=".5">{two}</g>', "opacity half outside": f'<g opacity=".5" transform="translate(-20 15)">{two}</g>',
    "display none": f'<g display="none">{two}</g><rect width="10" height="10"/>', "display none, child block": f'<g display="none"><rect display="block" width="10" height="10"/></g>', "visibility hidden": f'<g visibility="hidden"><rect width="40" height="10"/><rect y="20" width="40" height="10" visibility="visible"/></g>', "visibility collapse": '<rect width="40" height="10" visibility="collapse"/>',
    "switch": '<switch><rect width="40" height="40" requiredExtensions="http://x"/><rect width="20" height="40" fill="red"/><rect width="40" height="40"/></switch>', "switch by language": '<switch><rect width="40" height="40" systemLanguage="de"/><rect width="20" height="40" systemLanguage="fr, en-GB"/><rect width="40" height="40"/></switch>', "language alone": '<rect width="40" height="40" systemLanguage="de"/>', "language empty": '<rect width="40" height="40" systemLanguage=""/>',
    "a": f'<a>{two}</a>', "an unknown element": f'<foo>{FULL}</foo>', "a shape in a shape": f'<rect>{FULL}</rect>', "defs": f'<defs>{FULL}</defs>', "symbol": f'<symbol>{FULL}</symbol>', "clipPath by itself": f'<clipPath>{FULL}</clipPath>', "title": f'<title>{FULL}</title>',
    "an attribute of another namespace": f'<rect xmlns:q="x" width="40" height="40" q:fill="red"/>', "paint-order": '<circle cx="20" cy="20" r="12" fill="#c33" stroke="#36c" stroke-width="8" paint-order="stroke"/>', "paint-order markers": '<circle cx="20" cy="20" r="12" fill="#c33" stroke="#36c" stroke-width="8" paint-order="markers stroke"/>', "crispEdges": '<path d="M5.3 5.3h20.4v20.4h-20.4z" shape-rendering="crispEdges"/>',
}.items(): add("group: " + name, svg(s))

# ---- transforms ----
box = '<rect x="4" y="4" width="12" height="8"'
for t in ["translate(10)", "translate(10,5)", "translate(10 5)", "scale(2)", "scale(2,1)", "scale(-1,1) translate(-30)", "rotate(30)", "rotate(30,20,20)", "rotate(90 20 20)", "rotate(-1e2 20 20)", "skewX(30)", "skewY(20)", "matrix(1 .5 -.5 1 15 5)", "matrix(1,.5,-.5,1,15,5)",
          "translate(10)scale(2)", "scale(2)translate(10)", "translate(10),scale(2)", " translate ( 10 , 5 ) ", "translate(20 20) rotate(45) scale(1.5) translate(-10 -8)", "scale(0)", "translate(9) foo(1)", "translate(9) scale(1,2,3)", "translate(9) rotate()", "translate(9", "Translate(9)", "", "none", "rotate(30 20)"]:
    add(f"transform: {t!r}", svg(f'{box} transform="{t}"/>'))
for t in ["translate(10px,5px)", "translate(10px)", "translate(9)", "rotate(30deg)", "rotate(.1turn)", "rotate(30)", "scale(2) foo(1)", "none", "rotate(.5rad) scale(1.5)", "translateX(10px) translateY(1mm)", "scaleX(2)scaleY(.5)"]:
    add(f"transform in style: {t!r}", svg(f'{box} style="transform:{t}"/>'))
add("transform: of nested groups", svg(f'<g transform="translate(20 20)"><g transform="rotate(45)"><g transform="scale(1.5 .5)">{box} stroke="red" stroke-width="2"/></g></g></g>'))

# ---- strokes ----
for cap in ("butt", "round", "square"):
    add(f"stroke: ends {cap}", line("M10 10L30 25", f'stroke-linecap="{cap}"', 8))
    add(f"stroke: ends {cap} of no length", line("M10 10h0M30 10zM20 30", f'stroke-linecap="{cap}"', 8))
    add(f"stroke: ends {cap} of a curve", line("M8 30C8 5 32 5 32 30", f'stroke-linecap="{cap}"', 8))
    add(f"stroke: dashes with {cap}", line("M5 10H35M5 20L35 35", f'stroke-linecap="{cap}" stroke-dasharray="6 5"', 4))
for join in ("miter", "round", "bevel", "blorb"):
    add(f"stroke: joins {join}", line("M6 32L14 8L22 32L34 20", f'stroke-linejoin="{join}"', 5))
    add(f"stroke: joins {join}, closed", line("M8 8H30L12 30z", f'stroke-linejoin="{join}"', 5))
    add(f"stroke: joins {join}, back again", line("M8 20H30H15", f'stroke-linejoin="{join}"', 8))
for lim in ("1", "1.4", "1.42", "2", "4", "10", "0.5", "-1"): add(f"stroke: miter limit {lim}", line("M8 32V12H28L10 20", f'stroke-miterlimit="{lim}"', 5))
for name, s in {
    "a curve with a cusp": line("M10 32C50 5 -10 5 30 32", "", 4), "a tight curve": line("M10 30C10 10 30 10 30 30", "", 18), "a curve thicker than it is round": line("M15 20A5 5 0 0 1 25 20", "", 16), "a tight bow": line("M12 20C12 10 28 10 28 20", "", 30), "corners over a line": line("M10 10H30V30M40 0L20 20", "", 6), "corners to the other side over a line": line("M30 30V10H10M40 0L20 20", "", 6), "a curve that turns back": line("M10 10C30 10 30 10 10 14", "", 6), "a loop": line("M5 30C45 0 -5 0 35 30", "", 3), "a curve with its handles at the ends": line("M5 20C5 20 35 20 35 20", "", 6), "a flat quad": line("M5 20Q35 20 15 20", "", 6),
    "a closed curve": line("M20 8C35 8 35 32 20 32S5 8 20 8z", "", 4), "a curve and a line": line("M8 30Q8 10 20 10L32 30", "", 6), "a circle": svg('<circle cx="20" cy="20" r="13" fill="none" stroke="#235" stroke-width="5"/>'), "a circle thicker than it is": svg('<circle cx="20" cy="20" r="5" fill="none" stroke="#235" stroke-width="16"/>'), "a round rect": svg('<rect x="6" y="9" width="28" height="22" rx="7" fill="none" stroke="#235" stroke-width="4"/>'),
    "a hair": line("M5 5L35 30M5 20.5H35", "", .6), "a width of 0": line("M5 5L35 30", "", 0), "a negative width": line("M5 5L35 30", "", -3), "a width in percent": line("M5 5L35 30", "", "10%"), "a width of 1": line("M5 5L35 30M10.5 20V35M20 30.5H35", "", 1),
    "stretched": svg('<path d="M4 10L10 4L16 10" transform="scale(2 .8)" fill="none" stroke="#235" stroke-width="4"/>'), "stretched circle": svg('<circle r="6" transform="translate(20 20) scale(2.4 .8)" fill="none" stroke="#235" stroke-width="5"/>'), "slanted": svg('<path d="M5 5H15V15" transform="skewX(40)" fill="none" stroke="#235" stroke-width="5" stroke-linecap="square"/>'), "turned over": svg('<path d="M10 30L20 10L30 30" transform="translate(40) scale(-1 1)" fill="none" stroke="#235" stroke-width="5"/>'), "stretched round ends": svg('<path d="M3 20H8" transform="scale(4 1)" fill="none" stroke="#235" stroke-width="4" stroke-linecap="round"/>'),
    "non-scaling": svg('<path d="M1 1L3 3.5" transform="scale(10)" fill="none" stroke="#235" stroke-width="3" vector-effect="non-scaling-stroke"/>'), "crossing itself, see-through": line("M5 5L35 35M35 5L5 35L20 5", 'stroke-opacity=".5"', 6), "many parts": line("M5 5H35M5 12H35M5 19H35M5 26H35M5 33H35", "", 3), "far outside": line("M-1e5 15L1e5 25", "", 6),
}.items(): add("stroke: " + name, s)
for name, more in {"6": '"6"', "6,3": '"6,3"', "6 3 1": '"6 3 1"', "offset 4": '"6 3" stroke-dashoffset="4"', "offset -4": '"6 3" stroke-dashoffset="-4"', "offset 1000": '"6 3" stroke-dashoffset="1000"', "0 6": '"0 6" stroke-linecap="round"', "0 6 square": '"0 6" stroke-linecap="square"', "0": '"0"', "0 0": '"0 0"', "-1 2": '"-1 2"', "none": '"none"', "in percent": '"10% 5%"', "px": '"6px, 3px"', "6 0": '"6 0"', "unreadable": '"6 x"', "longer than the line": '"500 10"'}.items():
    add("dash: " + name, line("M5 10H35V30H8", "stroke-dasharray=" + more, 4))
add("dash: closed, joined at its beginning", line("M8 8H32V32H8z", 'stroke-dasharray="10 5" stroke-dashoffset="5"', 6)); add("dash: closed, the last one ends there", line("M10 10H30V30H10z", 'stroke-dasharray="10 5" stroke-dashoffset="5"', 6)); add("dash: a circle", svg('<circle cx="20" cy="20" r="14" fill="none" stroke="#235" stroke-width="5" stroke-dasharray="7 4"/>')); add("dash: a rect", svg('<rect x="6" y="6" width="28" height="28" rx="6" fill="none" stroke="#235" stroke-width="4" stroke-dasharray="7 4"/>'))
add("dash: a curve", line("M5 30C5 0 35 0 35 30", 'stroke-dasharray="5 3"', 5)); add("dash: an ellipse that is stretched", svg('<circle r="7" transform="translate(20 20) scale(2.3 1)" fill="none" stroke="#235" stroke-width="3" stroke-dasharray="4 2"/>')); add("dash: a line far longer than the picture", line("M-1e5 20H1e5", 'stroke-dasharray="7 4"', 6)); add("dash: two parts", line("M5 10H35M5 20H35", 'stroke-dasharray="7 4"', 4))

# ---- the size, viewBox and preserveAspectRatio ----
pic = '<rect width="40" height="20" fill="#c33"/><circle cx="20" cy="10" r="8" fill="#36c"/>'
for par in ["", *(f"x{x}Y{y}" + s for x in ("Min", "Mid", "Max") for y in ("Min", "Mid", "Max") for s in ("", " slice")), "none", "xMidYMid meet", "foo", "defer xMidYMid", "none foo", "none slice", " xMinYMin  slice ", "xminYMin", "xMinYMin slice x"]:
    for view in ("0 0 40 20", "10 -5 20 40"): add(f"size: {view}, {par!r}", f'<svg {N} viewBox="{view}"' + (f' preserveAspectRatio="{par}"' if par else "") + f'>{pic}</svg>')
for more in ['viewBox="0 0 40 20" width="100" height="100"', 'viewBox="0 0 40"', 'viewBox="0 0 40 20 a" width="20" height="20"', 'viewBox="0 0 40 20," width="20" height="20"', 'viewBox="0px 0 40 20" width="20" height="20"', 'viewBox="0 0 -40 20" width="20" height="20"', 'viewBox="0 0 0 20"', 'viewBox=" 0 , 0 , 40 , 20 "', 'width="40" height="20"', 'width="40"', 'height="20"', 'width="100%" height="20"', 'width="10mm" height="1in"', "", 'width="0" height="0" viewBox="0 0 40 20"', 'width="40" height="20" preserveAspectRatio="xMinYMin meet"', 'display="none" viewBox="0 0 40 20"', 'opacity=".5" viewBox="0 0 40 20"', 'fill="red" viewBox="0 0 40 20"', 'viewBox="0 0 40 20" x="5" y="5"']:
    add(f"size: {more}", f"<svg {N} {more}>{pic}<path d='M0 15h9v5H0z'/></svg>")
for t in ["scale(.5)", "rotate(90)", "translate(5)", "scale(-1 1)", "scale(2)", "rotate(45)"]: add(f"size: transform {t} of the outermost", svg(pic + '<path d="M0 30h9v5H0z"/>', more=f'transform="{t}"'))
for name, s in {
    "inner svg": f'<svg x="5" y="5" width="20" height="30" viewBox="0 0 40 20">{pic}</svg>', "inner svg slice": f'<svg x="5" y="5" width="20" height="30" viewBox="0 0 40 20" preserveAspectRatio="xMinYMid slice">{pic}</svg>', "inner svg cuts off": '<svg x="5.5" y="5.5" width="20" height="20"><circle cx="15" cy="15" r="14"/></svg>', "inner svg overflow visible": '<svg x="5" y="5" width="20" height="20" overflow="visible"><circle cx="15" cy="15" r="14"/></svg>', "inner svg cuts a stroke": '<svg x="5.5" y="5.5" width="20" height="20"><circle cx="15" cy="15" r="10" stroke="#c33" stroke-width="9"/></svg>',
    "inner svg without a size": '<svg x="10"><rect width="100%" height="50%"/></svg>', "inner svg in percent": '<svg width="50%" height="50%"><rect width="50%" height="100%"/></svg>', "inner svg width 0": f'<svg width="0">{pic}</svg>', "inner svg in inner svg": '<svg width="30" height="30" viewBox="0 0 10 10"><svg x="2" y="2" width="6" height="20"><circle r="7"/></svg></svg>', "inner svg scaled": '<g transform="translate(5 5) scale(.5)"><svg width="40" height="40"><circle cx="30" cy="20" r="25"/></svg></g>',
}.items(): add("size: " + name, svg(s))

# ---- what two reviews of 0.1.0 found ----
four = ["#c33", "#3c3", "#36c", "#fc3"]
crisp = 'shape-rendering="crispEdges"'
thin = '<path d="M2 3.1H20M2 5.4H20M2 7.7H20M3.2 12V22M5.5 12V22M7.9 12V22"/>'
for name, s in {
    "cells of 2.5 pixels": svg("".join(f'<rect x="{x}" y="{y}" width="1" height="1" fill="{four[(x * 3 + y * 5 + x * y) % 4]}"/>' for x in range(16) for y in range(16)), "0 0 16 16", crisp),
    "rows of strokes": svg("".join(f'<path d="M0 {y}.5h16" stroke="{four[y % 4]}"/>' for y in range(16)), "0 0 16 16", crisp), "a grid": svg(f'<g {crisp} fill="none" stroke="#000"><rect x="4" y="4" width="16" height="16"/><path d="M4 9H20M9 4V20"/></g>', "0 0 40 40"),
    "a bar thinner than a pixel": svg(f'<rect x="2" y="11.3" width="20" height=".4" {crisp}/>'), "lines thinner than a pixel": svg(f'<g {crisp} stroke="#000" fill="none" stroke-width=".3">{thin}</g>'), "one of them stretched": svg(f'<path d="M1 2H9" transform="scale(4 2)" {crisp} stroke="#000" stroke-width=".2"/>'),
    "a circle": svg(f'<circle cx="20" cy="20" r="12" {crisp} stroke="red" stroke-width="4" fill="#36c"/>'), "optimizeSpeed": svg('<path d="M5.3 5.3h20.4v20.4h-20.4z" shape-rendering="optimizeSpeed"/>'), "dashes": svg(f'<path d="M3 10.5H37" stroke="#000" stroke-dasharray="3 2" {crisp}/>'),
}.items(): add("crisp: " + name, s)
wide = '<path d="M4 20H36"/><circle cx="20" cy="20" r="12"/>'
for name, s in {
    "width of the outermost": svg(wide, more='fill="none" stroke="#235" stroke-width="10%"'), "width of the outermost in style": svg(wide, more='style="fill:none;stroke:#235;stroke-width:10%"'), "width through an inner svg": svg('<g stroke="#000" stroke-width="10%"><svg viewBox="0 0 10 10" width="40" height="40"><path d="M1 5H9"/></svg></g>'),
    "dashes of the outermost": svg('<path d="M4 20H36"/>', more='stroke="#235" stroke-width="6" stroke-dasharray="20% 10%"'), "offset of the outermost": svg('<path d="M4 20H36"/>', more='stroke="#235" stroke-width="6" stroke-dasharray="8 4" stroke-dashoffset="10%"'),
    "shapes without any size": f'<svg {N} width="100%" height="100%"><rect width="100%" height="100%" fill="#c33"/><circle cx="50%" cy="50%" r="20%" fill="#36c"/></svg>', "shapes with a width alone": f'<svg {N} width="40"><rect width="50%" height="100%" fill="#c33"/><path d="M0 9H40" stroke="#000" stroke-width="10%"/></svg>', "inner svg without any size": f'<svg {N}><svg><rect width="50%" height="50%"/></svg></svg>',
    "a width inherited without any size": f'<svg {N} stroke="#235" stroke-width="10%"><path d="M4 20H36"/></svg>', "moved in style": svg('<rect width="6" height="6" style="transform:translate(50%, 25%)"/>'),
}.items(): add("percent: " + name, s)
white = '<path d="M10 20H30" stroke="#fff" stroke-width="6"/>'
for name, s in {
    "background": svg(white, more='style="background:#235"'), "background-color": svg(white, more='style="background-color:rgb(34,51,85)"'), "the later one": svg(white, more='style="background:#235;background-color:#c33"'), "one that cannot be read": svg(white, more='style="background:#235;background:blorb"'), "and a word": svg(white, more='style="background:#235 no-repeat"'),
    "none": svg('<path d="M10 20H30" stroke="#235" stroke-width="6"/>', more='style="background:#235;background:none"'), "seen through": svg(white, more='style="background:rgba(200,0,0,.5)"'), "with opacity": svg(white, more='style="background:#235;opacity:.5"'), "and a transform": svg(white, more='style="background:#235" transform="rotate(30)"'), "a word too many": svg(white, more='style="background:#235 blorb"'), "two colours": svg(white, more='style="background:#235 #c33"'), "without an area": f'<svg {N} viewBox="0 0 0 9" style="background:#235">{white}</svg>', "as an attribute": svg('<path d="M10 20H30" stroke="#235" stroke-width="6"/>', more='background="#235"'), "of a group": svg('<g style="background:#235"><path d="M10 20H30" stroke="#c33" stroke-width="6"/></g>'),
    "beside the picture": f'<svg {N} viewBox="0 0 40 20" style="background:#fc3"><rect width="40" height="20" fill="#36c"/></svg>', "currentColor": svg(white, more='color="#c33" style="background:currentColor"'),
}.items(): add("background: " + name, s)
for name, more in {"a line": 'pathLength="1" stroke-dasharray=".5 1"', "and an offset": 'pathLength="10" stroke-dasharray="2 1" stroke-dashoffset="1"', "0": 'pathLength="0" stroke-dasharray="2 1"', "less than nothing": 'pathLength="-5" stroke-dasharray="6 3"', "no number": 'pathLength="5px" stroke-dasharray="6 3"'}.items(): add("pathLength: " + name, line("M4 20H36", more))
for name, s in {"a circle": '<circle cx="20" cy="20" r="14" fill="none" stroke="#235" stroke-width="6" pathLength="100" stroke-dasharray="25 75"/>', "a curve": '<path d="M5 35C5 0 35 0 35 35" fill="none" stroke="#235" stroke-width="5" pathLength="4" stroke-dasharray="1"/>', "a polygon": '<polygon points="5 5 35 5 35 35 5 35" fill="none" stroke="#235" stroke-width="5" pathLength="8" stroke-dasharray="1"/>', "a stretched one": '<path d="M1 10H11V2" transform="scale(3 2)" fill="none" stroke="#235" stroke-width="2" pathLength="2" stroke-dasharray=".5"/>'}.items(): add("pathLength: " + name, svg(s))
em = '<rect x="1em" y="1em" width="3em" height="3em" stroke="#c33" stroke-width=".5em"/>'
for name, s in {
    "an attribute": svg(f'<g font-size="5">{em}</g>'), "style": svg(f'<g style="font-size:5px">{em}</g>'), "in percent of the parent's": svg(f'<g font-size="10"><g font-size="50%">{em}</g></g>'), "in em of the parent's": svg(f'<g font-size="10"><g font-size=".5em">{em}</g></g>'), "rem": svg('<g font-size="3"><rect width="2rem" height="2em"/></g>', more='font-size="10"'), "a word": svg('<g font-size="xx-small"><rect width="2em" height="2em"/></g>'), "smaller": svg('<g font-size="12"><g font-size="smaller"><rect width="2em" height="2em"/></g></g>'),
    "font": svg(f'<g style="font:italic 700 5px/2 serif">{em}</g>'), "on the element itself, after the lengths": svg('<rect width="3em" height="3em" font-size="9"/>'), "the one that is !important": svg('<rect style="width:3em;font-size:9px!important;font-size:4px" height="3em"/>'), "one that cannot be read": svg(f'<g font-size="5"><g font-size="-3">{em}</g></g>'), "a dash in em": svg('<path d="M4 20H36" stroke="#235" stroke-width="6" font-size="4" stroke-dasharray="1em .5em"/>'),
}.items(): add("font-size: " + name, s)
doubled = "M5 7.25H35V7.75H5zM5 7.25H35V7.75H5z"
for name, s in {
    "one bar twice, evenodd": path(doubled + "M5 20H35V30H5z", 'fill-rule="evenodd"'), "one bar twice": path(doubled), "two bars in one row": path("M5 7.2H35V7.6H5zM5 7.4H35V7.8H5z"), "a small star": svg('<path fill-rule="evenodd" d="M8 1L12 15 1 6H15L4 15z"/>', "0 0 40 40"), "a small star, nonzero": svg('<path d="M8 1L12 15 1 6H15L4 15z"/>', "0 0 40 40"),
    "a thin ring the same way around, evenodd": path("M5 5H35V35H5zM5.4 5.4H34.6V34.6H5.4z", 'fill-rule="evenodd"'), "two halves of a pixel": path("M5 5h10.5v10h-10.5z M15.5 5v10h10v-10z"), "a stroke that is closed": line("M5 4L35 30z", "", 3), "a stroke twice": line("M5 4L35 30M5 4L35 30", "", 1),
}.items(): add("over itself: " + name, s)
for t in ["skew(30deg)", "skew(30deg, 10deg)", "matrix(1 0 0 1 10 5)", "matrix(1, 0, 0, 1, 10, 5)", "translate(10px 5px)", "scale(200%)", "scale(2, 50%)", "scale(2),translate(3px)", "scale(2 , 3)", "scale(2,)", "rotate(0)", "rotate(30px)", "SCALE(2) TranslateX(3PX)", "skewX(30deg) skewY(10deg)", "scale()", "translate(5px,5px,5px)"]: add(f"transform in style: {t!r}", svg(f'{box} style="transform:{t}"/>'))
for name, s in {"TRANSFORM": f'{box} style="TRANSFORM:SCALE(.5)"/>', "a bad one leaves the attribute": f'{box} transform="scale(2)" style="transform:translate(10 10)"/>', "none does not": f'{box} transform="scale(2)" style="transform:none"/>', "a bad width leaves the attribute": '<rect width="6" height="6" style="width:blorb;height:30px"/>', "auto does not": '<rect width="6" height="6" style="width:auto"/>'}.items(): add("transform in style: " + name, svg(s))
for c in ["rgb(255 none 0)", "rgb(255, none, 0)", "rgb(none 128 0)", "rgb(none, 128, 0)", "rgb(255 0 0 / none)", "hsl(none 50% 50%)", "rgb(255, 128 0)", "rgb(255 128, 0)", "rgb(100%, 128, 0%)", "rgb(100% 128 0%)", "rgb(255 128 0 .5)", "rgb(255, 128, 0 / .5)", "hsl(120, 50, 50)", "hsl(120 50 50)", "hsl(120, 50%, 50)", "hsl(10%, 50%, 50%)", "windowtext", "WindowText", "ButtonFace", "Highlight", "LinkText", "GrayText", "mark"]: add(f"colour: fill {c!r}, in red", svg(f'<g fill="red"><rect width="40" height="40" fill="{c}"/></g>'))
red = '<rect width="20" height="20" fill="red"/>'
for name, s in {"a title": f'<title>a</title>{red}', "a title in German": f'<title systemLanguage="de">a</title>{red}', "an unknown element": f'<foo/>{red}', "one of another namespace": f'<foo xmlns="http://x"/>{red}', "defs in German": f'<defs systemLanguage="de"/>{red}', "a symbol in German": f'<symbol systemLanguage="de"/>{red}', "defs": f'<defs/>{red}', "a gradient": f'<linearGradient/>{red}', "a pattern in German": f'<pattern systemLanguage="de"/>{red}', "a style": f'<style/>{red}', "an animation": f'<set/>{red}'}.items(): add("switch: first " + name, svg(f"<switch>{s}</switch>"))
cut = '<svg x="5" y="5" width="15" height="10"><rect x="5" y="5" width="30" height="30" fill="#c33"/></svg>'
for name, s in {"a quarter": svg(f'<g transform="rotate(90 20 20)">{cut}</g>'), "three quarters, mirrored": svg(f'<g transform="rotate(270 20 20) scale(-1 1) translate(-40)">{cut}</g>'), "by the outermost": svg(cut, more='transform="rotate(90)"'), "three in each other": svg('<svg width="30" height="30"><svg x="5" y="5" width="60" height="60"><svg x="-9" y="9" width="90" height="9"><rect x="-9" y="-9" width="99" height="99"/></svg></svg></svg>')}.items(): add("size: inner svg turned by " + name if "other" not in name else "size: inner svg, " + name, s)
for name, more in {"round, in a gap": 'stroke-linecap="round" stroke-dasharray="5 5" stroke-dashoffset="5"', "round, in a dash": 'stroke-linecap="round" stroke-dasharray="5 5" stroke-dashoffset="2"', "square, in a gap": 'stroke-linecap="square" stroke-dasharray="5 5" stroke-dashoffset="-2"'}.items(): add("dash: of no length, " + name, line("M10 10h0", more, 8))

KNOWN = {
    "xml: no namespace at all": "a browser does not take it for SVG in an <img>; the decision is to draw it",
    "xml: an entity of its own": "what a DOCTYPE declares is never read (ADR 001)",
    "transform: 'translate(9) foo(1)'": "SVG 2 draws up to the fault, Chromium drops the whole list",
    "shape: rect rx auto": "`auto` is the other radius by SVG 2, for librsvg as well. Chromium takes it for 0 in an attribute",
    "pathLength: no number": "what cannot be read says nothing; Chromium takes it for 0",
    "shape: rect ex": "an ex is half an em here; Chromium asks its font",
    "stroke: a circle thicker than it is": "the stroke goes over the middle, by the definition in SVG 2. Chromium and librsvg leave a hole there, where the inner edge has turned inside out",
    "stroke: far outside": "Chromium counts in f32 and is half a pixel off, librsvg agrees with us",
    "shape: polygon fault": "SVG 2 draws up to the fault, Chromium drops the whole list",
}
for t in ("a rect", "a circle", "an ellipse that is stretched"): KNOWN["dash: " + t] = "at small sizes Chromium measures a curve by rough chords and its dashes drift by half a pixel; drawn at 400 px they are ours"
for t in ("translate(9) scale(1,2,3)", "translate(9) rotate()"): KNOWN[f"transform: {t!r}"] = KNOWN["transform: 'translate(9) foo(1)'"]
