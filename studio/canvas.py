"""منطقة التصميم: تحديد، سحب، تغيير حجم (مع قفل النسبة للوسائط)، تكبير، شبكة، وإفلات الملفات."""
from PySide6.QtCore import Qt, QRectF, QPointF, Signal
from PySide6.QtGui import QPainter, QColor, QPen, QBrush, QFont, QCursor, QImage, QAction
from PySide6.QtWidgets import QWidget, QMenu
from . import theme
from .model import GUI_OBJECTS
from . import media
from .render import paint_screen, hit_test, layout_screen, screen_size

HANDLES = ["tl", "t", "tr", "r", "br", "b", "bl", "l"]
CURSORS = {"tl": Qt.SizeFDiagCursor, "br": Qt.SizeFDiagCursor, "tr": Qt.SizeBDiagCursor,
           "bl": Qt.SizeBDiagCursor, "t": Qt.SizeVerCursor, "b": Qt.SizeVerCursor,
           "l": Qt.SizeHorCursor, "r": Qt.SizeHorCursor}


class DesignView(QWidget):
    selectionChanged = Signal(object)
    aboutToChange = Signal(str)     # قبل أي تعديل (لتسجيل التراجع)
    changed = Signal()
    message = Signal(str)
    filesDropped = Signal(list, object)   # (مسارات, نقطة بإحداثيات الشاشة)
    contextAction = Signal(str, object)
    captureRegionSelected = Signal(object)

    def __init__(self):
        super().__init__()
        self.setMouseTracking(True)
        self.setAcceptDrops(True)
        self.setFocusPolicy(Qt.StrongFocus)
        self.screen_node = None
        self.selected = None
        self.zoom = 1.0
        self.pan = QPointF(0, 0)
        self.snap = True
        self.grid = 8
        self.show_grid = True
        self._drag = None
        self._sdrag = None
        self._sfdrag = None
        self._hover = None
        self._space = False
        self._panning = None
        self._user_zoomed = False
        self._capture_mode = False
        self._capture_start = None
        self._capture_rect = None

    # ---- إحداثيات ----
    def origin(self):
        w, h = screen_size(self.screen_node) if self.screen_node else (0, 0)
        return QPointF((self.width() - w * self.zoom) / 2, (self.height() - h * self.zoom) / 2 + 6) + self.pan

    def to_screen(self, vp):
        o = self.origin()
        return QPointF((vp.x() - o.x()) / self.zoom, (vp.y() - o.y()) / self.zoom)

    def to_view(self, sp):
        o = self.origin()
        return QPointF(o.x() + sp.x() * self.zoom, o.y() + sp.y() * self.zoom)

    def set_screen(self, node):
        self.screen_node = node
        self.selected = None
        self.fit()
        self.update()

    def fit(self, user=False):
        if user:
            self._user_zoomed = False
        if not self.screen_node:
            return
        w, h = screen_size(self.screen_node)
        self.zoom = max(0.1, min(3.0, min((self.width() - 80) / w, (self.height() - 80) / h)))
        self.pan = QPointF(0, 0)
        self.update()

    def set_zoom(self, z, anchor=None):
        self._user_zoomed = True
        z = max(0.1, min(4.0, z))
        if anchor is not None:
            sp = self.to_screen(anchor)
            self.zoom = z
            o = self.origin()
            self.pan += QPointF(anchor.x() - (o.x() + sp.x() * z), anchor.y() - (o.y() + sp.y() * z))
        else:
            self.zoom = z
        self.update()

    def select(self, node, emit=True):
        self.selected = node
        self.update()
        if emit:
            self.selectionChanged.emit(node)

    def resizeEvent(self, e):
        if not self._user_zoomed and self.width() > 200:
            self.fit()

    # ---- رسم ----
    def paintEvent(self, ev):
        p = QPainter(self)
        p.fillRect(self.rect(), QColor(theme.BG))
        if not self.screen_node:
            return
        o = self.origin()
        w, h = screen_size(self.screen_node)
        frame = QRectF(o.x(), o.y(), w * self.zoom, h * self.zoom)
        # شبكة خلفية خفيفة
        p.setRenderHint(QPainter.Antialiasing, False)
        step = 24
        p.setPen(QPen(QColor(255, 255, 255, 10), 1))
        for x in range(int(self.pan.x() % step), self.width(), step):
            p.drawLine(x, 0, x, self.height())
        for y in range(int(self.pan.y() % step), self.height(), step):
            p.drawLine(0, y, self.width(), y)
        p.setRenderHint(QPainter.Antialiasing, True)
        # لوحة عمل مسطحة: لا إطار هاتف ولا حواف دائرية تفرض شكل جهاز بعينه.
        p.setPen(QPen(QColor("#555760"), 1))
        p.setBrush(QColor("#111216"))
        p.drawRect(frame)
        # العنوان فوق الإطار
        p.setPen(QColor(theme.MUTED))
        f = QFont("Segoe UI"); f.setPixelSize(11); p.setFont(f)
        p.drawText(QRectF(frame.x(), frame.y() - 22, frame.width(), 18), Qt.AlignLeft | Qt.AlignVCenter,
                   f"{self.screen_node.name}  —  {int(w)} × {int(h)}")
        # المحتوى
        p.save()
        p.translate(o)
        p.scale(self.zoom, self.zoom)
        paint_screen(p, self.screen_node)
        if not self.screen_node.gui_children():
            p.setPen(QColor("#A1A1AA"))
            f_empty = QFont("Segoe UI"); f_empty.setPixelSize(max(12, int(16 / self.zoom)))
            p.setFont(f_empty)
            p.drawText(QRectF(0, h / 2 - 30, w, 28), Qt.AlignCenter, "Canvas is empty — choose a GUI tool to begin")
            f_hint = QFont("Segoe UI"); f_hint.setPixelSize(max(10, int(12 / self.zoom)))
            p.setFont(f_hint); p.setPen(QColor("#71717A"))
            p.drawText(QRectF(0, h / 2 + 2, w, 24), Qt.AlignCenter, "ابدأ من الصفر: أضف عنصراً ثم خصّص خصائصه من لوحة Properties")
        if self.show_grid and self.zoom >= 0.6:
            p.setPen(QPen(QColor(255, 255, 255, 14), 1 / self.zoom))
            g = max(2, self.grid * (4 if self.grid < 8 else 1))
            x = g
            while x < w:
                p.drawLine(QPointF(x, 0), QPointF(x, h)); x += g
            y = g
            while y < h:
                p.drawLine(QPointF(0, y), QPointF(w, y)); y += g
        p.restore()
        # التحديد
        if self._capture_rect is not None:
            p.setPen(QPen(QColor("#22C55E"), 2, Qt.DashLine)); p.setBrush(QColor(34, 197, 94, 32))
            p.drawRect(self._capture_rect)
            p.setPen(QColor("#BBF7D0"))
            p.drawText(self._capture_rect.adjusted(8, 6, -8, -6), Qt.AlignTop | Qt.AlignLeft,
                       "Capture area  •  %d × %d" % (max(1, self._capture_rect.width()), max(1, self._capture_rect.height())))
        if self._hover and self._hover is not self.selected and self._hover._rect:
            p.setPen(QPen(QColor(theme.ACCENT), 1, Qt.DashLine)); p.setBrush(Qt.NoBrush)
            p.drawRect(self._view_rect(self._hover))
        if self.selected and self.selected.cls in GUI_OBJECTS and self.selected._rect and not media.hidden_sound(self.selected):
            r = self._view_rect(self.selected)
            p.setPen(QPen(QColor(theme.ACCENT), 1.5)); p.setBrush(Qt.NoBrush)
            p.drawRect(r)
            for name, pt in self._handle_points(r).items():
                p.setBrush(QColor("white")); p.setPen(QPen(QColor(theme.ACCENT), 1.5))
                p.drawRect(QRectF(pt.x() - 4, pt.y() - 4, 8, 8))
            sr = self.selected._rect
            label = f"{int(sr.width())} × {int(sr.height())}"
            f2 = QFont("Segoe UI"); f2.setPixelSize(11); p.setFont(f2)
            tw = p.fontMetrics().horizontalAdvance(label) + 12
            tag = QRectF(r.center().x() - tw / 2, r.bottom() + 8, tw, 18)
            p.setPen(Qt.NoPen); p.setBrush(QColor(theme.ACCENT)); p.drawRoundedRect(tag, 4, 4)
            p.setPen(QColor("white")); p.drawText(tag, Qt.AlignCenter, label)

    def _view_rect(self, node):
        r = node._rect
        a, b = self.to_view(r.topLeft()), self.to_view(r.bottomRight())
        return QRectF(a, b)

    def _handle_points(self, r):
        cx, cy = r.center().x(), r.center().y()
        return {"tl": r.topLeft(), "t": QPointF(cx, r.top()), "tr": r.topRight(), "r": QPointF(r.right(), cy),
                "br": r.bottomRight(), "b": QPointF(cx, r.bottom()), "bl": r.bottomLeft(),
                "l": QPointF(r.left(), cy)}

    def _handle_at(self, pos):
        if not (self.selected and self.selected.cls in GUI_OBJECTS and self.selected._rect) or media.hidden_sound(self.selected):
            return None
        for name, pt in self._handle_points(self._view_rect(self.selected)).items():
            if abs(pos.x() - pt.x()) <= 7 and abs(pos.y() - pt.y()) <= 7:
                return name
        return None

    # ---- ماوس ----
    def begin_capture(self):
        """Enter right-button drag mode; the editor canvas remains unchanged."""
        self._capture_mode = True
        self._capture_start = None
        self._capture_rect = None
        self.setCursor(Qt.CrossCursor)
        self.setFocus()
        self.update()

    def cancel_capture(self):
        self._capture_mode = False
        self._capture_start = None
        self._capture_rect = None
        self.setCursor(Qt.ArrowCursor)
        self.update()

    def mousePressEvent(self, e):
        self.setFocus()
        pos = e.position()
        if self._capture_mode:
            if e.button() == Qt.RightButton and self.screen_node:
                self._capture_start = pos
                self._capture_rect = QRectF(pos, pos)
                self.update()
            return
        if e.button() == Qt.MiddleButton or (e.button() == Qt.LeftButton and self._space):
            self._panning = (pos, QPointF(self.pan))
            self.setCursor(Qt.ClosedHandCursor)
            return
        if e.button() != Qt.LeftButton or not self.screen_node:
            return
        h = self._handle_at(pos)
        if h:
            self._begin_drag("resize:" + h, pos)
            return
        sb = self._scrollbar_at(pos)
        if sb:
            sf, th = sb
            self._sdrag = {"node": sf, "y": pos.y(), "scroll": getattr(sf, "_scroll_y", 0.0), "th": th}
            return
        hit = hit_test(self.screen_node, self.to_screen(pos))
        if hit is None:
            self.select(self.screen_node)
            return
        self.select(hit)
        if hit.cls == "ScrollingFrame" and hit.props.get("ScrollingEnabled", True) and getattr(hit, "_content_h", 0) > hit._rect.height() + 1:
            # Drag empty viewport space to scroll; child elements remain normally editable.
            self._sfdrag = {"node": hit, "y": pos.y(), "scroll": getattr(hit, "_scroll_y", 0.0)}
            return
        if getattr(hit, "_in_list", False):
            self.message.emit("العنصر داخل UIListLayout — ترتيبه يتحكم فيه LayoutOrder")
            return
        self._begin_drag("move", pos)

    def _begin_drag(self, mode, pos):
        n = self.selected
        self._drag = {"mode": mode, "start": pos, "rect": QRectF(n._rect), "pos": list(n.props["Position"]),
                      "size": list(n.props["Size"]), "started": False}

    def _scrollbar_at(self, pos):
        """شريط تمرير ScrollingFrame تحت المؤشر (لسحبه بالماوس)."""
        if not self.screen_node:
            return None
        sp = self.to_screen(pos)
        found = None
        for n in self.screen_node.walk():
            if n.cls == "ScrollingFrame" and n.props.get("ScrollingEnabled", True) and n._rect is not None and getattr(n, "_content_h", 0) > n._rect.height() + 1 and n.props.get("Visible", True):
                r = n._rect
                thickness = max(3.0, float(n.props.get("ScrollBarThickness", 10)))
                if r.right() - thickness - 4 <= sp.x() <= r.right() and r.y() <= sp.y() <= r.bottom():
                    vh, ch = r.height(), n._content_h
                    found = (n, max(24.0, vh * vh / ch))
        return found

    def mouseMoveEvent(self, e):
        pos = e.position()
        if self._capture_mode:
            if self._capture_start is not None:
                self._capture_rect = QRectF(self._capture_start, pos).normalized()
                self.update()
            return
        if self._sdrag:
            d = self._sdrag
            sf = d["node"]; vh, ch = sf._rect.height(), sf._content_h
            dy = (pos.y() - d["y"]) / self.zoom
            sf._scroll_y = max(0.0, min(ch - vh, d["scroll"] + dy * (ch - vh) / max(1.0, vh - d["th"])))
            self.update()
            return
        if self._sfdrag:
            d = self._sfdrag
            sf = d["node"]
            dy = (pos.y() - d["y"]) / self.zoom
            sf._scroll_y = max(0.0, min(sf._content_h - sf._rect.height(), d["scroll"] - dy))
            self.update()
            return
        if self._panning:
            s, p0 = self._panning
            self.pan = p0 + (pos - s)
            self.update()
            return
        d = self._drag
        if d:
            if not d["started"]:
                if (pos - d["start"]).manhattanLength() < 3:
                    return
                d["started"] = True
                self.aboutToChange.emit("drag")
            delta = (pos - d["start"]) / self.zoom
            self._apply_drag(d, delta, bool(e.modifiers() & Qt.ShiftModifier))
            return
        h = self._handle_at(pos)
        if h:
            self.setCursor(CURSORS[h])
        else:
            self.setCursor(Qt.SizeAllCursor if self._space else Qt.ArrowCursor)
            hov = hit_test(self.screen_node, self.to_screen(pos)) if self.screen_node else None
            if hov is not self._hover:
                self._hover = hov
                self.update()

    def _snap(self, v):
        return round(v / self.grid) * self.grid if self.snap else round(v)

    def _apply_drag(self, d, delta, shift=False):
        n = self.selected
        r0 = d["rect"]
        if d["mode"] == "move":
            nr = QRectF(r0)
            nr.moveTo(self._snap(r0.x() + delta.x()), self._snap(r0.y() + delta.y()))
        elif n.cls in media.MEDIA_CLASSES and shift:
            nr = self._locked_resize(d["mode"].split(":")[1], r0, delta, r0.width() / max(1.0, r0.height()))
        else:
            mode = d["mode"].split(":")[1]
            l, t, r_, b = r0.left(), r0.top(), r0.right(), r0.bottom()
            if "l" in mode: l = self._snap(l + delta.x())
            if "r" in mode: r_ = self._snap(r_ + delta.x())
            if "t" in mode: t = self._snap(t + delta.y())
            if "b" in mode: b = self._snap(b + delta.y())
            if r_ - l < 8: l, r_ = (l, l + 8) if "r" in mode else (r_ - 8, r_)
            if b - t < 8: t, b = (t, t + 8) if "b" in mode else (b - 8, b)
            nr = QRectF(QPointF(l, t), QPointF(r_, b))
        self.set_abs_rect(n, nr)
        self.update()
        self.changed.emit()

    def _locked_resize(self, mode, r0, delta, ratio):
        """تغيير حجم مع قفل النسبة: الزاوية/الحافة المقابلة ثابتة، والنسبة الأصلية تُحفظ دائماً."""
        w0, h0 = r0.width(), r0.height()
        ax = r0.right() if "l" in mode else r0.left()
        ay = r0.bottom() if "t" in mode else r0.top()
        if len(mode) == 2:          # زاوية
            sx = -1 if "l" in mode else 1
            sy = -1 if "t" in mode else 1
            w = max(8, w0 + sx * delta.x())
            h = max(8, h0 + sy * delta.y())
            if w / ratio >= h:
                h = w / ratio
            else:
                w = h * ratio
            x = ax - w if sx < 0 else ax
            y = ay - h if sy < 0 else ay
        elif mode in ("l", "r"):    # حافة أفقية: الارتفاع يتبع، من المنتصف
            w = max(8, w0 + (-delta.x() if mode == "l" else delta.x()))
            h = w / ratio
            x = ax - w if mode == "l" else ax
            y = r0.center().y() - h / 2
        else:                       # حافة رأسية
            h = max(8, h0 + (-delta.y() if mode == "t" else delta.y()))
            w = h * ratio
            y = ay - h if mode == "t" else ay
            x = r0.center().x() - w / 2
        return QRectF(round(x), round(y), round(w), round(h))

    def set_abs_rect(self, n, nr):
        """يحوّل مستطيلًا مطلقًا إلى Position/Size (يحافظ على قيم Scale ويعدّل Offset)."""
        parent = n.parent
        nr = nr.translated(0, getattr(parent, "_scroll_y", 0.0))   # تعويض تمرير ScrollingFrame
        pr = parent._rect
        pl, pt, pr_, pb = (0, 0, 0, 0)
        if parent.cls != "ScreenGui":
            from .render import padding_of
            pl, pt, pr_, pb = padding_of(parent)
        cw, ch = max(0, pr.width() - pl - pr_), max(0, pr.height() - pt - pb)
        cx0, cy0 = pr.x() + pl, pr.y() + pt
        pos, size, anc = n.props["Position"], n.props["Size"], n.props["AnchorPoint"]
        size[1] = round(nr.width() - size[0] * cw, 2)
        size[3] = round(nr.height() - size[2] * ch, 2)
        pos[1] = round(nr.x() - cx0 - pos[0] * cw + anc[0] * nr.width(), 2)
        pos[3] = round(nr.y() - cy0 - pos[2] * ch + anc[1] * nr.height(), 2)

    def mouseReleaseEvent(self, e):
        if self._capture_mode:
            if e.button() == Qt.RightButton and self._capture_start is not None:
                view_rect = QRectF(self._capture_start, e.position()).normalized()
                board = QRectF(self.to_screen(view_rect.topLeft()), self.to_screen(view_rect.bottomRight())).normalized()
                w, h = screen_size(self.screen_node)
                board = board.intersected(QRectF(0, 0, w, h))
                self._capture_start = None
                self._capture_rect = None
                self.captureRegionSelected.emit(board)
                self.update()
            return
        if self._sdrag:
            self._sdrag = None
            return
        self._sfdrag = None
        if self._panning:
            self._panning = None
            self.setCursor(Qt.ArrowCursor)
        if self._drag:
            started = self._drag["started"]
            self._drag = None
            if started:
                self.changed.emit()
                self.selectionChanged.emit(self.selected)

    def dragEnterEvent(self, e):
        if e.mimeData().hasUrls():
            e.acceptProposedAction()

    def dragMoveEvent(self, e):
        e.acceptProposedAction()

    def dropEvent(self, e):
        paths = [u.toLocalFile() for u in e.mimeData().urls() if u.isLocalFile() and media.media_kind(u.toLocalFile())]
        if paths and self.screen_node:
            self.filesDropped.emit(paths, self.to_screen(e.position()))
            e.acceptProposedAction()

    def mouseDoubleClickEvent(self, e):
        if self.selected and self.selected.cls in ("ImageLabel", "ImageButton"):
            self.message.emit("upload-image")
        elif self.selected and self.selected.cls == "TextButton":
            self.message.emit("upload-image" if self.selected.props.get("Image") else "edit-text")
        elif self.selected and self.selected.cls == "VideoFrame":
            self.message.emit("upload-video")
        elif self.selected and self.selected.cls == "AudioPlayer":
            self.message.emit("upload-audio")
        elif self.selected and self.selected.cls in ("TextLabel", "TextBox"):
            self.message.emit("edit-text")

    def contextMenuEvent(self, e):
        """Right-click a design node to invoke the same editing operations as the ribbon."""
        if self._capture_mode:
            e.accept()
            return
        if not self.screen_node:
            return
        hit = hit_test(self.screen_node, self.to_screen(e.pos()))
        if hit is not None:
            self.select(hit)
        node = self.selected
        menu = QMenu(self)
        for text, key, shortcut in (("Undo", "undo", "Ctrl+Z"), ("Redo", "redo", "Ctrl+Y"),
                                    ("Save project", "save", "Ctrl+S"),
                                    ("Cut", "cut", "Ctrl+X"), ("Copy", "copy", "Ctrl+C"),
                                    ("Paste", "paste", "Ctrl+V"), ("Duplicate", "dup", "Ctrl+D"),
                                    ("Move Up", "up", ""), ("Move Down", "down", ""),
                                    ("Delete", "del", "Del"), ("Rename", "rename", "F2")):
            a = menu.addAction(text)
            a.setShortcut(shortcut)
            a.setEnabled(key in ("undo", "redo", "save", "paste") or
                         (node is not None and (key not in ("cut", "copy", "dup", "del", "rename") or node is not node.screen())))
            a.triggered.connect(lambda checked=False, k=key, n=node: self.contextAction.emit(k, n))
        menu.exec(e.globalPos())

    def wheelEvent(self, e):
        # فوق ScrollingFrame قابل للتمرير: العجلة تمرّر محتواه (Ctrl = تكبير المحرر)
        if self.screen_node and not (e.modifiers() & Qt.ControlModifier):
            hit = hit_test(self.screen_node, self.to_screen(e.position()))
            n = hit
            while n is not None and not (n.cls == "ScrollingFrame" and getattr(n, "_content_h", 0) > n._rect.height() + 1):
                n = n.parent
            if n is not None and n.props.get("ScrollingEnabled", True):
                max_scroll = max(0.0, n._content_h - n._rect.height())
                n._scroll_y = max(0.0, min(max_scroll, getattr(n, "_scroll_y", 0.0) - e.angleDelta().y() / 120.0 * 48.0))
                self.update()
                self.selectionChanged.emit(self.selected) if False else None
                return
        f = 1.12 if e.angleDelta().y() > 0 else 1 / 1.12
        self.set_zoom(self.zoom * f, e.position())

    def keyPressEvent(self, e):
        k = e.key()
        if k == Qt.Key_Space:
            self._space = True
            self.setCursor(Qt.OpenHandCursor)
            return
        n = self.selected
        if n and n.cls in GUI_OBJECTS and k in (Qt.Key_Left, Qt.Key_Right, Qt.Key_Up, Qt.Key_Down) \
                and not getattr(n, "_in_list", False):
            step = (10 if e.modifiers() & Qt.ShiftModifier else 1) * (self.grid if e.modifiers() & Qt.ControlModifier else 1)
            dx = {Qt.Key_Left: -step, Qt.Key_Right: step}.get(k, 0)
            dy = {Qt.Key_Up: -step, Qt.Key_Down: step}.get(k, 0)
            self.aboutToChange.emit("nudge")
            n.props["Position"][1] += dx
            n.props["Position"][3] += dy
            self.update(); self.changed.emit(); self.selectionChanged.emit(n)
            return
        super().keyPressEvent(e)

    def keyReleaseEvent(self, e):
        if e.key() == Qt.Key_Space:
            self._space = False
            self.setCursor(Qt.ArrowCursor)

    def leaveEvent(self, e):
        self._hover = None
        self.update()

    def render_image(self):
        w, h = screen_size(self.screen_node)
        img = QImage(int(w * 2), int(h * 2), QImage.Format_ARGB32)
        img.fill(Qt.transparent)
        p = QPainter(img)
        p.scale(2, 2)
        paint_screen(p, self.screen_node)
        p.end()
        return img

    def render_capture_image(self, region, scale=3):
        """Render only a board region at native design resolution (no editor chrome)."""
        if not self.screen_node:
            return QImage()
        w, h = screen_size(self.screen_node)
        region = QRectF(region).intersected(QRectF(0, 0, w, h))
        if region.width() < 1 or region.height() < 1:
            return QImage()
        img = QImage(max(1, int(round(region.width() * scale))),
                     max(1, int(round(region.height() * scale))), QImage.Format_ARGB32)
        img.fill(Qt.transparent)
        p = QPainter(img)
        p.scale(scale, scale)
        p.translate(-region.x(), -region.y())
        paint_screen(p, self.screen_node)
        p.end()
        return img

    def render_node_image(self, node, scale=4):
        """Render a GUI node at its complete design size, without editor chrome."""
        if not node or node.cls not in GUI_OBJECTS or node.parent is None:
            return QImage()
        screen = node.screen()
        layout_screen(screen)
        if node._rect is None or node._rect.width() < 1 or node._rect.height() < 1:
            return QImage()
        rect = QRectF(node._rect)
        w, h = screen_size(screen)
        full = QImage(max(1, int(round(w * scale))), max(1, int(round(h * scale))), QImage.Format_ARGB32)
        full.fill(Qt.transparent)
        p = QPainter(full)
        p.scale(scale, scale)
        paint_screen(p, screen)
        p.end()
        crop = QRectF(rect.x() * scale, rect.y() * scale, rect.width() * scale, rect.height() * scale).toAlignedRect()
        crop = crop.intersected(full.rect())
        return full.copy(crop) if not crop.isEmpty() else QImage()
