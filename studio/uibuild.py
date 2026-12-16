"""IR (تمثيل وسيط للواجهة) ← عناصر GUI Studio. كل القارئات (Qt/WinForms/Swing/Python/Android/XAML/FXML) تنتج IR واحد."""
import os
import re
from .model import Node
from .starter_projects import Ctx, PAL

DEFAULT = {"button": (112, 34), "label": (120, 24), "input": (180, 34), "textarea": (260, 120), "toggle": (150, 28), "dropdown": (180, 34),
           "slider": (180, 28), "progress": (180, 14), "image": (96, 96), "frame": (220, 160), "group": (240, 160), "list": (220, 160),
           "scroll": (260, 200), "tab": (300, 200), "divider": (200, 2)}


def ir(kind, **kw):
    d = {"kind": kind, "x": None, "y": None, "w": None, "h": None, "text": "", "children": [], "layout": None}
    d.update(kw)
    return d


def size_of(c):
    dw, dh = DEFAULT.get(c["kind"], (120, 34))
    fs = c.get("fs", 14) or 14
    if c["kind"] == "label" and c.get("text"):
        dw = max(40, min(700, int(len(c["text"]) * fs * (0.72 if c.get("bold") else 0.64) + 22)))
        dh = max(24, int(fs * 1.7))
    elif c["kind"] in ("toggle", "button") and c.get("text"):
        dw = max(dw, int(len(c["text"]) * 8.6 + (44 if c["kind"] == "toggle" else 34)))
    w = c["w"] if c.get("w") not in (None, -1) else dw
    h = c["h"] if c.get("h") not in (None, -1) else dh
    return float(w), float(h)


def _axis_flow(items, total, pad, gap, axis):
    """يوزع على محور واحد: عناصر ثابتة + عناصر مرنة (weight أو fill). يرجع [(pos,size)]."""
    sizes, flex = [], []
    for i, c in enumerate(items):
        w, h = size_of(c)
        main = (c.get("w") if axis == 0 else c.get("h"))
        weight = c.get("weight") or 0
        is_flex = weight > 0 or main == -1
        sizes.append(w if axis == 0 else h)
        if is_flex:
            flex.append((i, weight if weight > 0 else 1))
    used = sum(s for i, s in enumerate(sizes) if i not in [f[0] for f in flex]) + gap * max(0, len(items) - 1) + 2 * pad
    free = max(40.0 * len(flex), total - used)
    tw = sum(w for _, w in flex) or 1
    for i, wt in flex:
        sizes[i] = free * wt / tw
    out, cur = [], pad
    for s in sizes:
        out.append((cur, s))
        cur += s + gap
    return out


def flow(children, W, H, layout, pad=10, gap=8, rowdefs=None, coldefs=None):
    todo = [c for c in children if c.get("x") is None or c.get("y") is None]
    if not todo:
        return
    layout = layout or "v"
    if layout == "grid":
        cells = {}
        for c in todo:
            cells[(c.get("row", 0), c.get("col", 0))] = c
        nrows = max([r for r, _ in cells] + [len(rowdefs or []) - 1, 0]) + 1
        ncols = max([k for _, k in cells] + [len(coldefs or []) - 1, 0]) + 1
        def sizes(n, total, defs, axis):
            out = []
            for i in range(n):
                d = (defs[i] if defs and i < len(defs) else "*")
                if d == "auto":
                    cs = [size_of(c)[axis] for (r, k), c in cells.items() if (k if axis == 0 else r) == i]
                    out.append(("fix", max(cs) if cs else 30.0))
                elif isinstance(d, (int, float)):
                    out.append(("fix", float(d)))
                else:
                    out.append(("star", float(d.rstrip("*") or 1) if isinstance(d, str) and d.rstrip("*").replace(".", "").isdigit() else 1.0))
            fixed = sum(v for t, v in out if t == "fix") + gap * (n - 1) + 2 * pad
            stars = sum(v for t, v in out if t == "star") or 1
            room = max(30.0 * n, total - fixed)
            return [v if t == "fix" else room * v / stars for t, v in out]
        cw, rh = sizes(ncols, W, coldefs, 0), sizes(nrows, H, rowdefs, 1)
        xs = [pad + sum(cw[:i]) + gap * i for i in range(ncols)]
        ys = [pad + sum(rh[:i]) + gap * i for i in range(nrows)]
        for (r, k), c in cells.items():
            span = c.get("colspan", 1)
            c["x"], c["y"] = xs[k], ys[r]
            if c.get("w") in (None, -1) and c["kind"] not in ("label",):
                c["w"] = sum(cw[k:k + span]) + gap * (span - 1)
            if c.get("h") in (None, -1) and c["kind"] not in ("label",):
                c["h"] = rh[r]
        return
    axis = 0 if layout == "h" else 1
    pos = _axis_flow(todo, W if axis == 0 else H, pad, gap, axis)
    for c, (p, s) in zip(todo, pos):
        w, h = size_of(c)
        if axis == 1:
            c["x"], c["y"], c["h"] = pad, p, s
            c["w"] = (W - 2 * pad) if c.get("w") == -1 else w
        else:
            c["x"], c["y"], c["w"] = p, pad, s
            c["h"] = (H - 2 * pad) if c.get("h") == -1 else h
            if c["kind"] in ("button", "input", "dropdown", "label") and c.get("h") is None:
                c["h"] = h


class Builder:
    def __init__(self, project, pal="light", assets_root=None):
        self.project, self.pal = project, PAL[pal]
        self.assets_root = assets_root
        self.count = {}

    def screen(self, spec):
        """spec: {title,w,h,bg,children,layout} → ScreenGui."""
        title = re.sub(r"[^\w]+", "", spec.get("title") or "Screen")[:22] or "Screen"
        bg = spec.get("bg") or self.pal["bg"]
        s = Node("ScreenGui", self.project.unique_name(title), DisplaySize="Custom", Width=int(spec.get("w") or 800), Height=int(spec.get("h") or 600), BackgroundColor3=bg)
        self.project.screens.append(s)
        ctx = Ctx(self.project, s, self.pal)
        flow(spec["children"], s.props["Width"], s.props["Height"], spec.get("layout"))
        for c in spec["children"]:
            self._node(ctx, s, c)
        return s

    def _img(self, src):
        if not src:
            return ""
        for base in (self.assets_root, ""):
            p = os.path.join(base, src) if base else src
            if os.path.isfile(p):
                return p
        if self.assets_root and not os.path.splitext(src)[1]:
            for dp, dn, fn in os.walk(self.assets_root):
                dn[:] = [d for d in dn if d not in ("node_modules", ".git")]
                for f in fn:
                    if os.path.splitext(f)[0] == src and os.path.splitext(f)[1].lower() in (".png", ".jpg", ".jpeg", ".webp", ".svg", ".gif"):
                        return os.path.join(dp, f)
        return ""

    def _node(self, ctx, parent, c):
        p = ctx.p
        k = c["kind"]
        x, y = float(c["x"] or 0), float(c["y"] or 0)
        w, h = size_of(c)
        fg = c.get("fg") or p["fg"]
        fs = int(c.get("fs") or 14)
        n = None
        if k == "label":
            n = ctx.text(parent, x, y, w, h, c.get("text", ""), fs, fg, bool(c.get("bold")), c.get("align", "Left"), "Label")
        elif k == "button":
            n = ctx.button(parent, x, y, w, h, c.get("text", "Button"), c.get("bg") or p["accent"], fg if c.get("fg") else "#FFFFFF", 6, "None", "", "Button", size=fs)
        elif k in ("input", "textarea"):
            n = ctx.inp(parent, x, y, w, h, c.get("hint", ""), "Input", 6)
            n.props.update(Text=c.get("text", ""), TextSize=fs, MultiLine=(k == "textarea" or bool(c.get("multi"))))
            if c.get("bg"):
                n.props["BackgroundColor3"] = c["bg"]
            n.props["TextColor3"] = fg
        elif k == "toggle":
            n = ctx.toggle(parent, x, y, w, h, c.get("text", ""), bool(c.get("checked")), "Check")
            n.props["TextColor3"] = fg
        elif k == "dropdown":
            n = ctx.add(parent, "Dropdown", "Dropdown", x, y, w, h, Text=", ".join(str(i).replace(",", " ") for i in (c.get("items") or [c.get("text") or "Option"])),
                        TextColor3=fg, BackgroundColor3=p["bg"], BackgroundTransparency=0, TextXAlignment="Left")
            n.add(Node("UICorner", "UICorner", CornerRadius=6)); n.add(Node("UIStroke", "UIStroke", Color=p["line"], Thickness=1))
        elif k == "slider":
            n = ctx.slider(parent, x, y, w, float(c.get("value", 50)), "Slider")
        elif k == "progress":
            n = ctx.bar(parent, x, y, w, h, float(c.get("value", 40)), None, "Progress")
        elif k == "image":
            path = self._img(c.get("src"))
            n = ctx.add(parent, "ImageLabel", "Image", x, y, w, h, Image=path, ScaleType="Crop")
            if not path:
                n.props.update(BackgroundTransparency=0.0, BackgroundColor3=p["line"])
        elif k == "divider":
            n = ctx.box(parent, x, y, max(w, 1), max(h, 1), p["line"], 0, "Divider")
        else:   # frame / group / tab / scroll / list
            cls = "ScrollingFrame" if k in ("scroll", "list") else "Frame"
            n = ctx.add(parent, cls, k.capitalize(), x, y, w, h, BackgroundColor3=c.get("bg") or p["card"], BackgroundTransparency=0.0 if (c.get("bg") or k in ("group", "list", "tab")) else 1.0)
            if k in ("group", "list", "tab"):
                n.add(Node("UIStroke", "UIStroke", Color=p["line"], Thickness=1)); n.add(Node("UICorner", "UICorner", CornerRadius=8))
            if c.get("text") and k in ("group", "tab"):
                ctx.text(n, 12, 4, max(40, w - 24), 22, c["text"], 13, p["muted"], True, "Left", "Title")
            top = 28 if (c.get("text") and k in ("group", "tab")) else 0
            ch = c.get("children", [])
            if c.get("text") and k in ("group", "tab") and any(cc.get("y") is not None for cc in ch):
                top = 18        # الإحداثيات المطلقة تبدأ بعد عنوان المجموعة مباشرة
            flow(ch, w, max(30, h - top), c.get("layout"), pad=c.get("pad", 8), rowdefs=c.get("rowdefs"), coldefs=c.get("coldefs"))
            for cc in ch:
                if top and cc.get("y") is not None:
                    cc["y"] = cc["y"] + top
                self._node(ctx, n, cc)
        if n is not None:
            self.count[n.cls] = self.count.get(n.cls, 0) + 1
            if c.get("name"):
                try:
                    n.name = self.project.unique_name(re.sub(r"\W+", "", c["name"])[:24] or n.cls)
                except Exception:
                    pass
        return n
