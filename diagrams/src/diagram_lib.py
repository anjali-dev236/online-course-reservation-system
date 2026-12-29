"""
Tiny diagram description library.

A diagram is described ONCE (nodes with coordinates + edges) and exported to:
  * an editable draw.io / diagrams.net file (.drawio, uncompressed mxGraph XML)
  * a standalone SVG image (embedded in the documentation)

so the editable source and the figures in the documents can never drift apart.
"""
import math
from xml.sax.saxutils import escape, quoteattr

FONT = "Segoe UI, Helvetica, Arial, sans-serif"
CHAR_W = 6.6  # approximate width of a 12px character

STYLE = {  # kind: (fill, stroke, font colour)
    "rect": ("#ffffff", "#334155", "#0f172a"),
    "round": ("#eef2ff", "#2547d0", "#0f172a"),
    "frame": ("#f8fafc", "#94a3b8", "#334155"),
    "ellipse": ("#eef2ff", "#2547d0", "#0f172a"),
    "usecase": ("#eef2ff", "#2547d0", "#0f172a"),
    "process": ("#dbe4ff", "#2547d0", "#0f172a"),
    "external": ("#fff4e5", "#b45309", "#0f172a"),
    "store": ("#ecfdf3", "#15803d", "#0f172a"),
    "entity": ("#e0e7ff", "#1e3a8a", "#0f172a"),
    "attr": ("#ffffff", "#475569", "#0f172a"),
    "rel": ("#fff7ed", "#c2410c", "#0f172a"),
    "decision": ("#fff7ed", "#c2410c", "#0f172a"),
    "action": ("#e0f2fe", "#0369a1", "#0f172a"),
    "state": ("#e0f2fe", "#0369a1", "#0f172a"),
    "note": ("#fffbeb", "#b45309", "#334155"),
    "class": ("#ffffff", "#334155", "#0f172a"),
    "table": ("#ffffff", "#1e3a8a", "#0f172a"),
    "cylinder": ("#dcfce7", "#15803d", "#0f172a"),
    "lifeline": ("#e0e7ff", "#2547d0", "#0f172a"),
    "actor": ("#ffffff", "#0f172a", "#0f172a"),
    "start": ("#0f172a", "#0f172a", "#0f172a"),
    "end": ("#0f172a", "#0f172a", "#0f172a"),
    "bar": ("#0f172a", "#0f172a", "#0f172a"),
    "text": ("none", "none", "#0f172a"),
    "dot": ("#2547d0", "#2547d0", "#0f172a"),
    "umlframe": ("none", "#475569", "#0f172a"),
}

DRAWIO_SHAPE = {
    "rect": "rounded=0;whiteSpace=wrap;html=1;",
    "round": "rounded=1;whiteSpace=wrap;html=1;arcSize=12;",
    "frame": "rounded=1;whiteSpace=wrap;html=1;arcSize=4;verticalAlign=top;align=left;spacingLeft=10;fontStyle=1;",
    "ellipse": "ellipse;whiteSpace=wrap;html=1;",
    "usecase": "ellipse;whiteSpace=wrap;html=1;",
    "process": "ellipse;whiteSpace=wrap;html=1;",
    "external": "rounded=0;whiteSpace=wrap;html=1;fontStyle=1;",
    "store": "shape=partialRectangle;whiteSpace=wrap;html=1;right=0;",
    "entity": "rounded=0;whiteSpace=wrap;html=1;fontStyle=1;",
    "attr": "ellipse;whiteSpace=wrap;html=1;",
    "rel": "rhombus;whiteSpace=wrap;html=1;",
    "decision": "rhombus;whiteSpace=wrap;html=1;",
    "action": "rounded=1;whiteSpace=wrap;html=1;arcSize=40;",
    "state": "rounded=1;whiteSpace=wrap;html=1;arcSize=30;",
    "note": "shape=note;whiteSpace=wrap;html=1;size=14;align=left;spacingLeft=8;",
    "class": "rounded=0;whiteSpace=wrap;html=1;align=left;verticalAlign=top;spacingLeft=6;overflow=fill;",
    "table": "rounded=0;whiteSpace=wrap;html=1;align=left;verticalAlign=top;spacingLeft=6;overflow=fill;",
    "cylinder": "shape=cylinder3;whiteSpace=wrap;html=1;boundedLbl=1;size=12;",
    "lifeline": "shape=umlLifeline;perimeter=lifelinePerimeter;whiteSpace=wrap;html=1;container=0;collapsible=0;size=46;",
    "actor": "shape=umlActor;verticalLabelPosition=bottom;verticalAlign=top;html=1;outlineConnect=0;",
    "start": "ellipse;html=1;",
    "end": "ellipse;html=1;shape=endState;",
    "bar": "rounded=0;html=1;",
    "text": "text;html=1;align=center;verticalAlign=middle;",
    "dot": "ellipse;html=1;",
    "umlframe": "shape=umlFrame;whiteSpace=wrap;html=1;width=56;height=24;",
}

EDGE_DRAWIO = {
    "arrow": "endArrow=block;endFill=1;",
    "open": "endArrow=open;endFill=0;",
    "dashed": "dashed=1;endArrow=open;endFill=0;",
    "return": "dashed=1;endArrow=open;endFill=0;",
    "line": "endArrow=none;",
    "dashline": "endArrow=none;dashed=1;",
    "inherit": "endArrow=block;endFill=0;endSize=14;",
    "realize": "endArrow=block;endFill=0;endSize=14;dashed=1;",
    "composition": "startArrow=diamondThin;startFill=1;startSize=16;endArrow=none;",
    "aggregation": "startArrow=diamondThin;startFill=0;startSize=16;endArrow=none;",
    "both": "startArrow=block;startFill=1;endArrow=block;endFill=1;",
}


class Node:
    def __init__(self, nid, kind, x, y, w, h, label="", **opt):
        self.id, self.kind, self.x, self.y, self.w, self.h = nid, kind, x, y, w, h
        self.label, self.opt = label, opt

    @property
    def cx(self):
        return self.x + self.w / 2

    @property
    def cy(self):
        return self.y + self.h / 2

    def clip(self, tx, ty):
        """Point where the segment centre->(tx,ty) leaves this node's outline."""
        cx, cy = self.cx, self.cy
        if self.kind in ("actor",):
            cy = self.y + self.h * 0.45
        dx, dy = tx - cx, ty - cy
        if dx == 0 and dy == 0:
            return cx, cy
        hw, hh = self.w / 2, self.h / 2
        if self.kind in ("ellipse", "usecase", "process", "attr", "start", "end", "dot"):
            t = 1 / math.sqrt((dx / hw) ** 2 + (dy / hh) ** 2)
        elif self.kind in ("rel", "decision"):
            t = 1 / (abs(dx) / hw + abs(dy) / hh)
        elif self.kind == "actor":
            hw, hh = self.w / 2 + 4, self.h / 2 + 4
            t = min(hw / abs(dx) if dx else 1e9, hh / abs(dy) if dy else 1e9)
        else:
            t = min(hw / abs(dx) if dx else 1e9, hh / abs(dy) if dy else 1e9)
        t = min(t, 1)
        return cx + dx * t, cy + dy * t


class Edge:
    def __init__(self, src=None, tgt=None, label="", kind="arrow", points=(), src_pt=None,
                 tgt_pt=None, label_pos=0.5, label_dy=-9, label_dx=0, end_labels=(), color="#334155"):
        self.src, self.tgt, self.label, self.kind = src, tgt, label, kind
        self.points, self.src_pt, self.tgt_pt = list(points), src_pt, tgt_pt
        self.label_pos, self.label_dy, self.label_dx = label_pos, label_dy, label_dx
        self.end_labels = list(end_labels)  # [(pos 0..1, text)]
        self.color = color


class Diagram:
    def __init__(self, name, title, width, height):
        self.name, self.title, self.width, self.height = name, title, width, height
        self.nodes, self.edges = {}, []

    # --------------------------------------------------------------- build --
    def add(self, nid, kind, x, y, w, h, label="", **opt):
        node = Node(nid, kind, x, y, w, h, label, **opt)
        self.nodes[nid] = node
        return node

    def edge(self, src=None, tgt=None, label="", **kw):
        e = Edge(src, tgt, label, **kw)
        self.edges.append(e)
        return e

    def class_box(self, nid, x, y, w, name, attrs=(), methods=(), stereotype=None, **opt):
        lines = (1 if stereotype else 0) + 1
        h = 12 + lines * 18 + 10 + len(attrs) * 17 + (10 + len(methods) * 17 if methods else 6) + 6
        return self.add(nid, "class", x, y, w, h, name, attrs=list(attrs), methods=list(methods),
                        stereotype=stereotype, **opt)

    def table_box(self, nid, x, y, w, name, columns):
        h = 30 + len(columns) * 20 + 6
        return self.add(nid, "table", x, y, w, h, name, columns=list(columns))

    # ---------------------------------------------------------- geometry --
    def _route(self, e):
        s = self.nodes.get(e.src) if e.src else None
        t = self.nodes.get(e.tgt) if e.tgt else None
        pts = list(e.points)
        if pts:
            first_target, last_source = pts[0], pts[-1]
        else:
            first_target = e.tgt_pt or (t.cx, t.cy)
            last_source = e.src_pt or (s.cx, s.cy)
        start = e.src_pt or s.clip(*first_target)
        end = e.tgt_pt or t.clip(*last_source)
        return [start] + pts + [end]

    @staticmethod
    def _point_at(route, frac):
        segs = [math.dist(route[i], route[i + 1]) for i in range(len(route) - 1)]
        total = sum(segs) or 1
        target = total * frac
        for i, length in enumerate(segs):
            if target <= length or i == len(segs) - 1:
                r = target / length if length else 0
                (x1, y1), (x2, y2) = route[i], route[i + 1]
                return x1 + (x2 - x1) * r, y1 + (y2 - y1) * r
            target -= length
        return route[-1]

    # --------------------------------------------------------------- SVG --
    def to_svg(self) -> str:
        out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.width} {self.height}" '
               f'width="{self.width}" height="{self.height}" font-family="{FONT}" font-size="12">',
               "<defs>",
               '<marker id="arrow" viewBox="0 0 10 10" refX="10" refY="5" markerWidth="9" markerHeight="9" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#334155"/></marker>',
               '<marker id="open" viewBox="0 0 10 10" refX="10" refY="5" markerWidth="10" markerHeight="10" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10" fill="none" stroke="#334155" stroke-width="1.4"/></marker>',
               '<marker id="tri" viewBox="0 0 12 12" refX="12" refY="6" markerWidth="14" markerHeight="14" orient="auto-start-reverse"><path d="M0,0 L12,6 L0,12 z" fill="#ffffff" stroke="#334155" stroke-width="1.2"/></marker>',
               '<marker id="dfill" viewBox="0 0 16 10" refX="0" refY="5" markerWidth="18" markerHeight="12" orient="auto"><path d="M0,5 L8,0 L16,5 L8,10 z" fill="#334155"/></marker>',
               '<marker id="dhollow" viewBox="0 0 16 10" refX="0" refY="5" markerWidth="18" markerHeight="12" orient="auto"><path d="M0,5 L8,0 L16,5 L8,10 z" fill="#fff" stroke="#334155"/></marker>',
               "</defs>",
               f'<rect width="{self.width}" height="{self.height}" fill="#ffffff"/>']
        # containers first so they sit behind everything else
        ordered = sorted(self.nodes.values(), key=lambda n: 0 if n.kind in ("frame", "umlframe") else
                         (1 if n.kind == "lifeline" else 2))
        for n in ordered:
            if n.kind in ("frame", "umlframe", "lifeline"):
                out.append(self._svg_node(n))
        for e in self.edges:
            out.append(self._svg_edge(e))
        for n in ordered:
            if n.kind not in ("frame", "umlframe", "lifeline"):
                out.append(self._svg_node(n))
        for e in self.edges:
            out.append(self._svg_edge_labels(e))
        out.append("</svg>")
        return "\n".join(x for x in out if x)

    def _text(self, x, y, text, anchor="middle", color="#0f172a", weight="normal", size=12,
              underline=False, italic=False, halo=False):
        lines = str(text).split("\n")
        lh = size * 1.25
        y0 = y - (len(lines) - 1) * lh / 2
        attrs = f'x="{x:.1f}" text-anchor="{anchor}" fill="{color}" font-weight="{weight}" font-size="{size}"'
        if underline:
            attrs += ' text-decoration="underline"'
        if italic:
            attrs += ' font-style="italic"'
        if halo:
            attrs += ' stroke="#ffffff" stroke-width="4" stroke-linejoin="round" paint-order="stroke"'
        spans = "".join(f'<tspan x="{x:.1f}" y="{y0 + i * lh + size * 0.35:.1f}">{escape(line)}</tspan>'
                        for i, line in enumerate(lines))
        return f"<text {attrs}>{spans}</text>"

    def _svg_node(self, n):
        fill, stroke, fc = STYLE[n.kind]
        fill, stroke = n.opt.get("fill", fill), n.opt.get("stroke", stroke)
        x, y, w, h, k = n.x, n.y, n.w, n.h, n.kind
        bold = "bold" if n.opt.get("bold") else "normal"
        size = n.opt.get("size", 12)
        sw = n.opt.get("sw", 1.4)
        label = self._text(n.cx, n.cy, n.label, color=fc, weight=bold, size=size,
                           underline=n.opt.get("underline", False))
        if k in ("rect", "round", "external", "entity", "action", "state"):
            rx = {"round": 10, "action": 18, "state": 18}.get(k, 0)
            double = k == "entity" and n.opt.get("weak")
            s = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
            if double:
                s += f'<rect x="{x+4}" y="{y+4}" width="{w-8}" height="{h-8}" fill="none" stroke="{stroke}"/>'
            if k in ("external", "entity"):
                label = self._text(n.cx, n.cy, n.label, color=fc, weight="bold", size=size)
            return s + label
        if k == "frame":
            return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{fill}" stroke="{stroke}" stroke-width="1.2" stroke-dasharray="{n.opt.get("dash", "0")}"/>'
                    + self._text(x + 12, y + 16, n.label, anchor="start", color=fc, weight="bold", size=12))
        if k == "umlframe":
            tag = n.label
            tw = max(46, len(tag) * 8 + 16)
            return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="none" stroke="{stroke}" stroke-width="1.2"/>'
                    f'<path d="M{x},{y + 22} L{x + tw},{y + 22} L{x + tw + 10},{y + 12} L{x + tw + 10},{y}" fill="#f1f5f9" stroke="{stroke}"/>'
                    + self._text(x + tw / 2 + 2, y + 11, tag, weight="bold"))
        if k in ("ellipse", "usecase", "process", "attr"):
            s = f'<ellipse cx="{n.cx}" cy="{n.cy}" rx="{w/2}" ry="{h/2}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
            if k == "process" and "\n" in n.label:
                num, rest = n.label.split("\n", 1)
                s += f'<line x1="{x + w*0.15}" y1="{y + h*0.32}" x2="{x + w*0.85}" y2="{y + h*0.32}" stroke="{stroke}"/>'
                s += self._text(n.cx, y + h * 0.2, num, weight="bold")
                s += self._text(n.cx, y + h * 0.62, rest)
                return s
            return s + label
        if k in ("rel", "decision"):
            pts = f"{n.cx},{y} {x+w},{n.cy} {n.cx},{y+h} {x},{n.cy}"
            return f'<polygon points="{pts}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>' + label
        if k == "store":
            idw = n.opt.get("idw", 38)
            ident, name = (n.label.split("|", 1) + [""])[:2] if "|" in n.label else ("", n.label)
            return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="none"/>'
                    f'<path d="M{x+w},{y} L{x},{y} L{x},{y+h} L{x+w},{y+h}" fill="none" stroke="{stroke}" stroke-width="1.6"/>'
                    f'<line x1="{x+idw}" y1="{y}" x2="{x+idw}" y2="{y+h}" stroke="{stroke}" stroke-width="1.2"/>'
                    + self._text(x + idw / 2, n.cy, ident.strip(), weight="bold")
                    + self._text(x + idw + (w - idw) / 2, n.cy, name.strip()))
        if k == "cylinder":
            ry = 12
            return (f'<path d="M{x},{y+ry} L{x},{y+h-ry} A{w/2},{ry} 0 0 0 {x+w},{y+h-ry} L{x+w},{y+ry}" fill="{fill}" stroke="{stroke}" stroke-width="1.4"/>'
                    f'<ellipse cx="{n.cx}" cy="{y+ry}" rx="{w/2}" ry="{ry}" fill="{fill}" stroke="{stroke}" stroke-width="1.4"/>'
                    + self._text(n.cx, n.cy + 6, n.label, weight="bold"))
        if k == "note":
            f = 14
            return (f'<path d="M{x},{y} L{x+w-f},{y} L{x+w},{y+f} L{x+w},{y+h} L{x},{y+h} z" fill="{fill}" stroke="{stroke}"/>'
                    f'<path d="M{x+w-f},{y} L{x+w-f},{y+f} L{x+w},{y+f}" fill="none" stroke="{stroke}"/>'
                    + self._text(x + 10, n.cy, n.label, anchor="start", color=fc, size=size))
        if k == "actor":
            cx, top = n.cx, y
            hr = w * 0.22
            body = (f'<g stroke="{stroke}" stroke-width="1.8" fill="none">'
                    f'<circle cx="{cx}" cy="{top+hr}" r="{hr}" fill="#fff"/>'
                    f'<line x1="{cx}" y1="{top+2*hr}" x2="{cx}" y2="{top+h*0.62}"/>'
                    f'<line x1="{x}" y1="{top+h*0.38}" x2="{x+w}" y2="{top+h*0.38}"/>'
                    f'<line x1="{cx}" y1="{top+h*0.62}" x2="{x+2}" y2="{top+h}"/>'
                    f'<line x1="{cx}" y1="{top+h*0.62}" x2="{x+w-2}" y2="{top+h}"/></g>')
            return body + self._text(cx, y + h + 14, n.label, weight="bold")
        if k == "start":
            return f'<circle cx="{n.cx}" cy="{n.cy}" r="{w/2}" fill="#0f172a"/>'
        if k == "end":
            return (f'<circle cx="{n.cx}" cy="{n.cy}" r="{w/2}" fill="#fff" stroke="#0f172a" stroke-width="1.6"/>'
                    f'<circle cx="{n.cx}" cy="{n.cy}" r="{w/2-5}" fill="#0f172a"/>')
        if k == "dot":
            s = f'<circle cx="{n.cx}" cy="{n.cy}" r="{w/2}" fill="{fill}" stroke="{stroke}"/>'
            if n.label:
                s += self._text(n.cx, n.cy, n.label, color="#ffffff", weight="bold", size=10)
            return s
        if k == "bar":
            return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="2" fill="#0f172a"/>'
        if k == "text":
            anchor = n.opt.get("anchor", "middle")
            tx = {"start": x, "middle": n.cx, "end": x + w}[anchor]
            return self._text(tx, n.cy, n.label, anchor=anchor, color=n.opt.get("color", fc), weight=bold,
                              size=size, italic=n.opt.get("italic", False))
        if k == "lifeline":
            hh = 46
            return (f'<line x1="{n.cx}" y1="{y+hh}" x2="{n.cx}" y2="{y+h}" stroke="#64748b" stroke-width="1.2" stroke-dasharray="6 5"/>'
                    f'<rect x="{x}" y="{y}" width="{w}" height="{hh}" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="1.4"/>'
                    + self._text(n.cx, y + hh / 2, n.label, weight="bold"))
        if k == "class":
            return self._svg_class(n, fill, stroke)
        if k == "table":
            return self._svg_table(n)
        raise ValueError(k)

    def _svg_class(self, n, fill, stroke):
        x, y, w = n.x, n.y, n.w
        parts = [f'<rect x="{x}" y="{y}" width="{w}" height="{n.h}" fill="{fill}" stroke="{stroke}" stroke-width="1.4"/>']
        hy = y + 8
        head_h = 12 + (2 if n.opt.get("stereotype") else 1) * 18
        parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{head_h}" fill="{n.opt.get("head", "#e0e7ff")}" stroke="{stroke}" stroke-width="1.4"/>')
        if n.opt.get("stereotype"):
            parts.append(self._text(n.cx, hy + 8, f"«{n.opt['stereotype']}»", size=11, italic=True))
            hy += 18
        parts.append(self._text(n.cx, hy + 9, n.label, weight="bold", size=13,
                                italic=n.opt.get("abstract", False)))
        cy = y + head_h + 6
        for a in n.opt["attrs"]:
            parts.append(self._text(x + 8, cy + 8, a, anchor="start", size=11.5))
            cy += 17
        if n.opt["methods"]:
            cy += 4
            parts.append(f'<line x1="{x}" y1="{cy}" x2="{x+w}" y2="{cy}" stroke="{stroke}"/>')
            cy += 6
            for m in n.opt["methods"]:
                parts.append(self._text(x + 8, cy + 8, m, anchor="start", size=11.5))
                cy += 17
        return "".join(parts)

    def _svg_table(self, n):
        x, y, w = n.x, n.y, n.w
        parts = [f'<rect x="{x}" y="{y}" width="{w}" height="{n.h}" rx="4" fill="#ffffff" stroke="#1e3a8a" stroke-width="1.4"/>',
                 f'<rect x="{x}" y="{y}" width="{w}" height="28" rx="4" fill="#2547d0"/>',
                 f'<rect x="{x}" y="{y+20}" width="{w}" height="8" fill="#2547d0"/>',
                 self._text(n.cx, y + 14, n.label, color="#ffffff", weight="bold", size=13)]
        cy = y + 30
        for i, (key, col, typ) in enumerate(n.opt["columns"]):
            if i % 2:
                parts.append(f'<rect x="{x+1}" y="{cy}" width="{w-2}" height="20" fill="#f8fafc"/>')
            colour = {"PK": "#b45309", "FK": "#2547d0", "UQ": "#15803d"}.get(key.split(",")[0], "#64748b")
            parts.append(self._text(x + 8, cy + 10, key, anchor="start", color=colour, weight="bold", size=10))
            parts.append(self._text(x + 44, cy + 10, col, anchor="start", size=11.5,
                                    weight="bold" if "PK" in key else "normal", underline="PK" in key))
            parts.append(self._text(x + w - 8, cy + 10, typ, anchor="end", color="#64748b", size=10.5))
            cy += 20
        return "".join(parts)

    def _svg_edge(self, e):
        route = self._route(e)
        d = "M" + " L".join(f"{px:.1f},{py:.1f}" for px, py in route)
        dash = ' stroke-dasharray="7 5"' if e.kind in ("dashed", "return", "dashline", "realize") else ""
        markers = {
            "arrow": ' marker-end="url(#arrow)"', "open": ' marker-end="url(#open)"',
            "dashed": ' marker-end="url(#open)"', "return": ' marker-end="url(#open)"',
            "inherit": ' marker-end="url(#tri)"', "realize": ' marker-end="url(#tri)"',
            "composition": ' marker-start="url(#dfill)"', "aggregation": ' marker-start="url(#dhollow)"',
            "both": ' marker-start="url(#arrow)" marker-end="url(#arrow)"',
        }.get(e.kind, "")
        return f'<path d="{d}" fill="none" stroke="{e.color}" stroke-width="1.4"{dash}{markers}/>'

    def _svg_edge_labels(self, e):
        route = self._route(e)
        parts = []
        if e.label:
            px, py = self._point_at(route, e.label_pos)
            parts.append(self._text(px + e.label_dx, py + e.label_dy, e.label, size=11, color="#1e293b", halo=True))
        for pos, text in e.end_labels:
            px, py = self._point_at(route, pos)
            parts.append(self._text(px + 9, py - 9, text, size=12, weight="bold", color="#b91c1c", halo=True))
        return "".join(parts)

    # ------------------------------------------------------------ draw.io --
    def _html_label(self, n):
        if n.kind == "class":
            head = ""
            if n.opt.get("stereotype"):
                head += f"<i>&laquo;{escape(n.opt['stereotype'])}&raquo;</i><br>"
            name = f"<i>{escape(n.label)}</i>" if n.opt.get("abstract") else escape(n.label)
            head += f"<b>{name}</b>"
            body = "<br>".join(escape(a) for a in n.opt["attrs"])
            html = f'<div style="text-align:center">{head}</div><hr size="1">{body}'
            if n.opt["methods"]:
                html += '<hr size="1">' + "<br>".join(escape(m) for m in n.opt["methods"])
            return html
        if n.kind == "table":
            rows = "".join(
                f"<tr><td><b>{escape(k)}</b></td><td>{'<u>' if 'PK' in k else ''}{escape(c)}{'</u>' if 'PK' in k else ''}</td>"
                f"<td style='color:#64748b'>{escape(t)}</td></tr>" for k, c, t in n.opt["columns"])
            return (f'<div style="text-align:center;background:#2547d0;color:#fff;padding:3px"><b>{escape(n.label)}</b></div>'
                    f'<table style="width:100%;font-size:11px">{rows}</table>')
        if n.kind == "store" and "|" in n.label:
            ident, name = n.label.split("|", 1)
            return f"<b>{escape(ident.strip())}</b> | {escape(name.strip())}"
        return escape(n.label).replace("\n", "<br>")

    def to_drawio(self) -> str:
        # The figure title is the diagram (page tab) name, so it is not repeated as a shape
        cells = ['<mxCell id="0"/>', '<mxCell id="1" parent="0"/>']
        for n in self.nodes.values():
            fill, stroke, fc = STYLE[n.kind]
            fill, stroke = n.opt.get("fill", fill), n.opt.get("stroke", stroke)
            style = DRAWIO_SHAPE[n.kind] + f"fillColor={fill};strokeColor={stroke};fontColor={fc};"
            if n.opt.get("underline"):
                style += "fontStyle=4;"
            if n.opt.get("bold") and n.kind not in ("frame",):
                style += "fontStyle=1;"
            if n.kind == "text" and n.opt.get("anchor") == "start":
                style += "align=left;"
            if n.kind == "frame" and n.opt.get("dash"):
                style += "dashed=1;"
            label = self._html_label(n) if n.kind not in ("start", "end", "bar") else ""
            cells.append(f'<mxCell id="{escape(n.id)}" value={quoteattr(label)} style="{style}" vertex="1" parent="1">'
                         f'<mxGeometry x="{n.x}" y="{n.y}" width="{n.w}" height="{n.h}" as="geometry"/></mxCell>')
        for i, e in enumerate(self.edges):
            eid = f"e{i}"
            style = "edgeStyle=none;rounded=0;html=1;fontSize=11;labelBackgroundColor=#ffffff;" + EDGE_DRAWIO[e.kind]
            attrs = f'id="{eid}" value={quoteattr(escape(e.label).replace(chr(10), "<br>"))} style="{style}" edge="1" parent="1"'
            if e.src and not e.src_pt:
                attrs += f' source="{escape(e.src)}"'
            if e.tgt and not e.tgt_pt:
                attrs += f' target="{escape(e.tgt)}"'
            route = self._route(e)
            geo = [f'<mxGeometry x="{(e.label_pos * 2 - 1):.2f}" relative="1" as="geometry">']
            if e.src_pt or not e.src:
                geo.append(f'<mxPoint x="{route[0][0]:.1f}" y="{route[0][1]:.1f}" as="sourcePoint"/>')
            if e.tgt_pt or not e.tgt:
                geo.append(f'<mxPoint x="{route[-1][0]:.1f}" y="{route[-1][1]:.1f}" as="targetPoint"/>')
            if e.points:
                geo.append('<Array as="points">' + "".join(f'<mxPoint x="{px}" y="{py}"/>' for px, py in e.points) + "</Array>")
            geo.append(f'<mxPoint x="{e.label_dx}" y="{e.label_dy}" as="offset"/>')
            geo.append("</mxGeometry>")
            cells.append(f"<mxCell {attrs}>{''.join(geo)}</mxCell>")
            for j, (pos, text) in enumerate(e.end_labels):
                cells.append(f'<mxCell id="{eid}l{j}" value={quoteattr(escape(text))} style="edgeLabel;html=1;fontStyle=1;fontColor=#b91c1c;" '
                             f'vertex="1" connectable="0" parent="{eid}"><mxGeometry x="{pos * 2 - 1:.2f}" relative="1" as="geometry">'
                             f'<mxPoint x="10" y="-10" as="offset"/></mxGeometry></mxCell>')
        body = "".join(cells)
        return (f'<mxfile host="app.diagrams.net" type="device">'
                f'<diagram id="{self.name}" name={quoteattr(self.title)}>'
                f'<mxGraphModel dx="1200" dy="800" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" '
                f'fold="1" page="1" pageScale="1" pageWidth="{self.width}" pageHeight="{self.height}" math="0" shadow="0">'
                f"<root>{body}</root></mxGraphModel></diagram></mxfile>")

