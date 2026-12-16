"""مجموعة أيقونات مرسومة (Vector) لكل أزرار المحرر — بلا ملفات خارجية وبجودة عالية على أي دقة."""
from PySide6.QtCore import Qt, QPointF, QRectF
from PySide6.QtGui import (QIcon, QPixmap, QPainter, QColor, QPen, QBrush, QLinearGradient, QPainterPath, QFont)

# اسم الأيقونة -> لون البلاطة
PALETTE = {
    "file": "#4F8CFF", "edit": "#64748B", "insert": "#8B5CF6", "view": "#06B6D4",
    "run": "#22C55E", "export": "#F59E0B", "danger": "#EF4444", "mod": "#F97316",
}
CATEGORY = {
    "new": "file", "importsite": "export", "open": "file", "save": "file", "saveas": "file", "templates": "insert", "settings": "edit",
    "undo": "edit", "redo": "edit", "duplicate": "edit", "delete": "danger", "up": "edit", "down": "edit",
    "snap": "edit", "frame": "insert", "text": "insert", "button": "insert", "textbox": "insert",
    "image": "insert", "video": "insert", "audio": "insert", "browser": "insert", "allgui": "insert", "imagebutton": "insert", "scroll": "insert",
    "canvasgroup": "insert", "toggle": "insert", "slider": "insert", "progress": "insert", "dropdown": "insert",
    "script": "run", "corner": "mod", "stroke": "mod", "gradient": "mod", "list": "mod", "padding": "mod",
    "panel_toolbox": "view", "panel_explorer": "view", "panel_props": "view", "panel_output": "view",
    "zoom_in": "view", "zoom_out": "view", "fit": "view", "zoom100": "view", "grid": "view", "clear": "view",
    "play": "run", "playhere": "run", "screen_new": "file", "screen_del": "danger",
    "html": "export", "exe": "export", "apk": "export", "screenshot": "export", "screen": "insert", "previewscreen": "insert", "screensharing": "run", "remotedesktop": "run",
}


def _pen(w=4.2, c="white", a=255):
    col = QColor(c); col.setAlpha(a)
    return QPen(col, w, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin)


def _line(p, x1, y1, x2, y2):
    p.drawLine(QPointF(x1, y1), QPointF(x2, y2))


def _rr(p, x, y, w, h, r=6):
    p.drawRoundedRect(QRectF(x, y, w, h), r, r)


def _text(p, s, size=30, weight=QFont.Bold):
    f = QFont("Segoe UI"); f.setPixelSize(size); f.setWeight(weight)
    p.setFont(f); p.drawText(QRectF(0, 0, 64, 64), Qt.AlignCenter, s)


def _poly(p, pts, fill=False):
    path = QPainterPath(QPointF(*pts[0]))
    for q in pts[1:]:
        path.lineTo(QPointF(*q))
    if fill:
        path.closeSubpath()
        p.setBrush(QColor("white")); p.setPen(Qt.NoPen); p.drawPath(path); p.setBrush(Qt.NoBrush); p.setPen(_pen())
    else:
        p.setBrush(Qt.NoBrush); p.drawPath(path)


def _arrow(p, x1, y1, x2, y2, head=9):
    import math
    _line(p, x1, y1, x2, y2)
    a = math.atan2(y2 - y1, x2 - x1)
    for d in (2.5, -2.5):
        _line(p, x2, y2, x2 - head * math.cos(a + d * 0.2 + 0.0) , y2 - head * math.sin(a + d * 0.2))
    # رأس سهم واضح
    _line(p, x2, y2, x2 - head * math.cos(a - 0.6), y2 - head * math.sin(a - 0.6))
    _line(p, x2, y2, x2 - head * math.cos(a + 0.6), y2 - head * math.sin(a + 0.6))


def _fill(p, color="white"):
    p.setBrush(QColor(color)); p.setPen(Qt.NoPen)


def _stroke(p):
    p.setBrush(Qt.NoBrush); p.setPen(_pen())


def _d_new(p): _line(p, 32, 16, 32, 48); _line(p, 16, 32, 48, 32)
def _d_open(p):
    _poly(p, [(14, 22), (14, 48), (50, 48), (50, 26), (30, 26), (26, 20), (14, 20), (14, 22)])
    _line(p, 14, 34, 50, 34)
def _d_save(p):
    _rr(p, 14, 14, 36, 36, 5); _rr(p, 22, 14, 20, 12, 2); _rr(p, 21, 34, 22, 16, 2)
def _d_saveas(p):
    _d_save(p); _fill(p); p.drawEllipse(QPointF(48, 48), 9, 9); p.setPen(_pen(3.4, "#4F8CFF")); _line(p, 48, 43, 48, 53); _line(p, 43, 48, 53, 48)
def _d_templates(p):
    for x, y in ((14, 14), (35, 14), (14, 35), (35, 35)): _rr(p, x, y, 15, 15, 4)
def _d_settings(p):
    import math
    p.drawEllipse(QPointF(32, 32), 9, 9)
    for i in range(8):
        a = i * math.pi / 4
        _line(p, 32 + 15 * math.cos(a), 32 + 15 * math.sin(a), 32 + 21 * math.cos(a), 32 + 21 * math.sin(a))
    p.drawEllipse(QPointF(32, 32), 15, 15)
def _d_undo(p):
    path = QPainterPath(QPointF(20, 26)); path.cubicTo(QPointF(30, 14), QPointF(52, 18), QPointF(50, 38)); p.drawPath(path)
    _poly(p, [(30, 22), (19, 25), (22, 14)])
def _d_redo(p):
    path = QPainterPath(QPointF(44, 26)); path.cubicTo(QPointF(34, 14), QPointF(12, 18), QPointF(14, 38)); p.drawPath(path)
    _poly(p, [(34, 22), (45, 25), (42, 14)])
def _d_duplicate(p): _rr(p, 22, 22, 26, 26, 5); _poly(p, [(16, 40), (16, 16), (40, 16)])
def _d_delete(p):
    _line(p, 16, 20, 48, 20); _line(p, 26, 20, 26, 14); _line(p, 38, 20, 38, 14); _line(p, 26, 14, 38, 14)
    _poly(p, [(20, 20), (23, 50), (41, 50), (44, 20)]); _line(p, 28, 28, 28, 42); _line(p, 36, 28, 36, 42)
def _d_up(p): _line(p, 32, 48, 32, 18); _poly(p, [(20, 29), (32, 17), (44, 29)])
def _d_down(p): _line(p, 32, 16, 32, 46); _poly(p, [(20, 35), (32, 47), (44, 35)])
def _d_snap(p):
    for v in (22, 42): _line(p, v, 14, v, 50); _line(p, 14, v, 50, v)
    _fill(p); p.drawEllipse(QPointF(42, 22), 4, 4)
def _d_frame(p):
    _rr(p, 14, 18, 36, 28, 5)
    _fill(p)
    for x, y in ((14, 18), (50, 18), (14, 46), (50, 46)): p.drawRect(QRectF(x - 3.5, y - 3.5, 7, 7))
def _d_text(p): _text(p, "T", 36)
def _d_button(p): _rr(p, 12, 20, 40, 22, 11); _line(p, 22, 31, 42, 31)
def _d_textbox(p): _rr(p, 12, 20, 40, 24, 5); _line(p, 21, 27, 21, 37); _line(p, 28, 32, 40, 32)
def _d_image(p):
    _rr(p, 13, 16, 38, 32, 5); _poly(p, [(16, 44), (28, 30), (36, 40), (42, 34), (49, 44)]); _fill(p); p.drawEllipse(QPointF(40, 26), 4, 4)
def _d_video(p):
    _rr(p, 12, 16, 40, 32, 6); _poly(p, [(27, 25), (27, 39), (40, 32)], fill=True)
def _d_allgui(p):
    _fill(p)
    for x in (18, 32, 46):
        for y in (18, 32, 46): p.drawEllipse(QPointF(x, y), 3.6, 3.6)
def _d_audio(p):
    _poly(p, [(14, 26), (24, 26), (36, 16), (36, 48), (24, 38), (14, 38)], fill=True)
    p.setPen(_pen(3.6)); a = QPainterPath(QPointF(43, 24)); a.cubicTo(QPointF(50, 29), QPointF(50, 35), QPointF(43, 40)); p.drawPath(a)
    b = QPainterPath(QPointF(47, 17)); b.cubicTo(QPointF(58, 26), QPointF(58, 38), QPointF(47, 47)); p.drawPath(b)
def _d_browser(p):
    _rr(p, 10, 14, 44, 36, 6); _line(p, 10, 24, 54, 24); _fill(p)
    for x in (17, 24, 31): p.drawEllipse(QPointF(x, 19), 1.8, 1.8)
    p.setBrush(Qt.NoBrush); p.setPen(_pen(3.4)); p.drawEllipse(QPointF(32, 38), 9, 9); _line(p, 23, 38, 41, 38); p.drawEllipse(QPointF(32, 38), 4, 9)
def _d_imagebutton(p): _d_image(p); _fill(p); _poly(p, [(40, 36), (40, 54), (45, 49), (49, 57), (53, 55), (49, 47), (56, 47)], fill=True)
def _d_scroll(p): _rr(p, 14, 14, 32, 36, 5); _line(p, 53, 18, 53, 46); _line(p, 21, 24, 39, 24); _line(p, 21, 32, 39, 32)
def _d_canvasgroup(p): _rr(p, 20, 12, 30, 24, 5); _rr(p, 14, 22, 30, 24, 5); _rr(p, 22, 32, 28, 20, 5)
def _d_toggle(p): _rr(p, 11, 21, 42, 22, 11); _fill(p); p.drawEllipse(QPointF(42, 32), 7, 7)
def _d_slider(p): _line(p, 12, 32, 52, 32); _fill(p); p.drawEllipse(QPointF(36, 32), 7.5, 7.5)
def _d_progress(p): _rr(p, 11, 25, 42, 14, 7); _fill(p); _rr(p, 11, 25, 26, 14, 7)
def _d_dropdown(p): _rr(p, 11, 20, 42, 24, 6); _poly(p, [(40, 28), (45, 35), (50, 28)])
def _d_script(p): _text(p, "{ }", 28)
def _d_corner(p):
    path = QPainterPath(QPointF(16, 50)); path.lineTo(16, 30); path.quadTo(QPointF(16, 16), QPointF(30, 16)); path.lineTo(50, 16); p.drawPath(path)
def _d_stroke(p): p.setPen(_pen(5)); _rr(p, 15, 15, 34, 34, 6)
def _d_gradient(p):
    _rr(p, 13, 14, 38, 36, 6)
    for i, a in enumerate((220, 150, 90, 40)): p.setPen(_pen(5, "white", a)); _line(p, 20 + i * 8, 46, 32 + i * 5 + 4, 18)
def _d_list(p):
    for y in (20, 32, 44): _line(p, 24, y, 50, y)
    _fill(p)
    for y in (20, 32, 44): p.drawEllipse(QPointF(15, y), 2.6, 2.6)
def _d_padding(p): p.setPen(_pen(3.6)); _rr(p, 12, 12, 40, 40, 4); p.setPen(QPen(QColor(255, 255, 255, 210), 3.6, Qt.DashLine)); _rr(p, 22, 22, 20, 20, 3)
def _d_panel(variant):
    def f(p):
        _rr(p, 11, 14, 42, 36, 5)
        if variant == "toolbox": _line(p, 24, 14, 24, 50)
        elif variant == "explorer": _line(p, 40, 14, 40, 50)
        elif variant == "props": _line(p, 40, 14, 40, 50); _line(p, 40, 32, 53, 32)
        else: _line(p, 11, 38, 53, 38)
    return f
def _d_zoom(sign):
    def f(p):
        p.drawEllipse(QPointF(28, 28), 13, 13); _line(p, 38, 38, 50, 50); _line(p, 22, 28, 34, 28)
        if sign: _line(p, 28, 22, 28, 34)
    return f
def _d_fit(p):
    for (x, y, dx, dy) in ((14, 14, 1, 1), (50, 14, -1, 1), (14, 50, 1, -1), (50, 50, -1, -1)):
        _line(p, x, y, x + 12 * dx, y); _line(p, x, y, x, y + 12 * dy)
def _d_zoom100(p): _text(p, "1:1", 24)
def _d_grid(p):
    _fill(p)
    for x in (18, 32, 46):
        for y in (18, 32, 46): p.drawRect(QRectF(x - 2, y - 2, 4, 4))
def _d_clear(p): _line(p, 18, 46, 46, 18); _line(p, 18, 18, 46, 46)
def _d_play(p): _poly(p, [(22, 14), (22, 50), (52, 32)], fill=True)
def _d_playhere(p): _poly(p, [(26, 16), (26, 48), (52, 32)], fill=True); _line(p, 14, 16, 14, 48)
def _d_screen_new(p): _rr(p, 14, 12, 28, 40, 6); _line(p, 28, 46, 28, 46); p.setPen(_pen(4)); _line(p, 50, 32, 50, 48); _line(p, 42, 40, 58, 40)
def _d_screen_del(p): _rr(p, 14, 12, 28, 40, 6); _line(p, 46, 36, 58, 48); _line(p, 58, 36, 46, 48)
def _d_screen(p): _rr(p, 18, 10, 28, 44, 6); _line(p, 28, 47, 36, 47)
def _d_previewscreen(p):
    _rr(p, 14, 10, 36, 44, 7); _rr(p, 19, 17, 26, 28, 3); _line(p, 27, 47, 37, 47)
def _d_screensharing(p):
    _rr(p, 10, 14, 44, 34, 5); _line(p, 10, 24, 54, 24); p.drawEllipse(QPointF(32, 36), 8, 8); _line(p, 32, 28, 32, 44)
def _d_remotedesktop(p):
    _rr(p, 10, 14, 44, 32, 5); _line(p, 32, 46, 32, 53); _line(p, 24, 53, 40, 53); _line(p, 20, 30, 44, 30); _line(p, 32, 22, 32, 38)
def _d_html(p): _poly(p, [(24, 20), (12, 32), (24, 44)]); _poly(p, [(40, 20), (52, 32), (40, 44)]); _line(p, 35, 16, 29, 48)
def _d_exe(p): _rr(p, 11, 14, 42, 36, 5); _line(p, 11, 24, 53, 24); _line(p, 32, 30, 32, 44); _poly(p, [(25, 38), (32, 45), (39, 38)])
def _d_apk(p):
    _rr(p, 14, 26, 36, 22, 6); _line(p, 18, 20, 22, 26); _line(p, 46, 20, 42, 26); _fill(p)
    p.drawEllipse(QPointF(25, 35), 2.6, 2.6); p.drawEllipse(QPointF(39, 35), 2.6, 2.6)
def _d_screenshot(p): _rr(p, 11, 22, 42, 28, 6); p.drawEllipse(QPointF(32, 36), 8, 8); _line(p, 22, 22, 26, 15); _line(p, 26, 15, 38, 15); _line(p, 38, 15, 42, 22)


def _d_importsite(p):
    _rr(p, 10, 22, 44, 32, 6); _line(p, 10, 32, 54, 32); _fill(p)
    for x in (17, 24): p.drawEllipse(QPointF(x, 27), 1.8, 1.8)
    p.setPen(_pen(4.2)); _line(p, 32, 6, 32, 24); _poly(p, [(24, 17), (32, 25), (40, 17)])


DRAW = {k[3:]: v for k, v in list(globals().items()) if k.startswith("_d_") and callable(v) and k not in ("_d_panel", "_d_zoom")}
DRAW.update({"panel_toolbox": _d_panel("toolbox"), "panel_explorer": _d_panel("explorer"),
             "panel_props": _d_panel("props"), "panel_output": _d_panel("output"),
             "zoom_in": _d_zoom(True), "zoom_out": _d_zoom(False)})

_cache = {}


def has(name):
    return name in DRAW


def icon(name, size=28):
    key = (name, size)
    if key in _cache:
        return _cache[key]
    px = size * 2
    pm = QPixmap(px, px); pm.fill(Qt.transparent)
    p = QPainter(pm)
    p.setRenderHint(QPainter.Antialiasing); p.setRenderHint(QPainter.TextAntialiasing)
    p.scale(px / 64.0, px / 64.0)
    base = QColor(PALETTE[CATEGORY.get(name, "edit")])
    g = QLinearGradient(0, 0, 0, 64)
    g.setColorAt(0, base.lighter(125)); g.setColorAt(1, base.darker(135))
    p.setPen(Qt.NoPen); p.setBrush(QBrush(g)); p.drawRoundedRect(QRectF(2, 2, 60, 60), 15, 15)
    p.setPen(QPen(QColor(255, 255, 255, 40), 1.4)); p.setBrush(Qt.NoBrush); p.drawRoundedRect(QRectF(2.7, 2.7, 58.6, 58.6), 14, 14)
    p.setPen(_pen()); p.setBrush(Qt.NoBrush)
    DRAW[name](p)
    p.end()
    pm.setDevicePixelRatio(2)
    ic = QIcon(pm)
    _cache[key] = ic
    return ic
