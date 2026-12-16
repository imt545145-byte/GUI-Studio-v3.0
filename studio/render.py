"""محرك التخطيط والرسم — نفس منطق التصدير HTML حتى يطابق التصميم الناتج."""
import os
from pathlib import Path
from PySide6.QtCore import Qt, QRectF, QPointF
from PySide6.QtGui import (QColor, QPainter, QPainterPath, QPen, QBrush, QFont, QPixmap,
                           QLinearGradient, QPolygonF)
from .model import GUI_OBJECTS

_pix_cache = {}


def qcolor(hexstr, transparency=0.0):
    c = QColor(hexstr if isinstance(hexstr, str) else "#FFFFFF")
    if not c.isValid():
        c = QColor("#FFFFFF")
    c.setAlphaF(max(0.0, min(1.0, 1.0 - float(transparency))))
    return c


def load_pixmap(path):
    if not path or not os.path.isfile(path):
        return None
    key = (path, os.path.getmtime(path))
    if key not in _pix_cache:
        pm = QPixmap(path)
        _pix_cache[key] = None if pm.isNull() else pm
    return _pix_cache[key]


def screen_size(screen):
    p = screen.props
    return float(p.get("Width", 390)), float(p.get("Height", 844))


def _udim(scale, off, base):
    return scale * base + off


def padding_of(node):
    pad = node.modifier("UIPadding")
    if not pad:
        return 0, 0, 0, 0
    q = pad.props
    return q["Left"], q["Top"], q["Right"], q["Bottom"]


def layout_screen(screen):
    w, h = screen_size(screen)
    screen._rect = QRectF(0, 0, w, h)
    _layout_children(screen)


def _layout_children(node):
    r = node._rect
    kids = node.gui_children()
    lst = node.modifier("UIListLayout")
    # GUI Studio 3.0 supports layout as a first-class container property.
    # A modifier, when present, remains authoritative for compatibility.
    layout_mode = node.props.get("LayoutMode", "Absolute")
    if not lst and layout_mode in ("Vertical", "Horizontal", "Grid"):
        class _LayoutProxy:
            props = {"FillDirection": "Vertical" if layout_mode == "Vertical" else "Horizontal",
                     "Padding": float(node.props.get("LayoutGap", 8)),
                     "Alignment": node.props.get("LayoutAlignment", "Start")}
        lst = _LayoutProxy()
    pl, pt, pr, pb = padding_of(node) if node.cls != "ScreenGui" else (0, 0, 0, 0)
    content = QRectF(r.x() + pl, r.y() + pt, max(0, r.width() - pl - pr), max(0, r.height() - pt - pb))
    if lst:
        ordered = sorted(enumerate(kids), key=lambda t: (t[1].props.get("LayoutOrder", 0), t[0]))
        vertical = lst.props["FillDirection"] == "Vertical"
        gap = float(lst.props["Padding"])
        cursor = content.y() if vertical else content.x()
        align = lst.props.get("Alignment", "Start")
        for _, k in ordered:
            sz = k.props["Size"]
            kw = _udim(sz[0], sz[1], content.width())
            kh = _udim(sz[2], sz[3], content.height())
            if vertical:
                kx = content.x() + {"Start": 0, "Center": (content.width() - kw) / 2,
                                    "End": content.width() - kw}[align]
                ky = cursor
                cursor += kh + gap
            else:
                kx = cursor
                ky = content.y() + {"Start": 0, "Center": (content.height() - kh) / 2,
                                    "End": content.height() - kh}[align]
                cursor += kw + gap
            k._rect = QRectF(kx, ky, kw, kh)
            k._in_list = True
            _layout_children(k)
    else:
        for k in kids:
            p, s, a = k.props["Position"], k.props["Size"], k.props["AnchorPoint"]
            kw = _udim(s[0], s[1], content.width())
            kh = _udim(s[2], s[3], content.height())
            kx = content.x() + _udim(p[0], p[1], content.width()) - a[0] * kw
            ky = content.y() + _udim(p[2], p[3], content.height()) - a[1] * kh
            k._rect = QRectF(kx, ky, kw, kh)
            k._in_list = False
            _layout_children(k)
    if node.cls == "ScrollingFrame":
        # A descendant may extend beyond a small wrapper child. Measure the entire
        # subtree in its unscrolled layout, not only direct children.
        allk = [d for child in node.gui_children() for d in child.walk() if d.cls in GUI_OBJECTS and d._rect is not None]
        bottom = max((k._rect.bottom() for k in allk), default=r.y())
        canvas_h = node.props.get("CanvasHeight")
        if canvas_h is None:  # Legacy/default CanvasSize was previously ignored by the editor.
            canvas_h = (node.props.get("CanvasSize") or [0, 0, 0, 0])[3]
        node._content_h = max(float(canvas_h or 0), max(0.0, bottom + pb - r.y()))
        maxs = max(0.0, node._content_h - r.height())
        node._scroll_y = max(0.0, min(float(getattr(node, "_scroll_y", 0.0)), maxs))
        if node._scroll_y:
            # Shift the scrollable content, then pin marked descendants to the
            # viewport top.  The whole subtree moves together so rounded
            # corners, strokes and nested children remain intact.
            sticky = [(d, d._rect.y()) for child in node.gui_children() for d in child.walk()
                      if d.cls in GUI_OBJECTS and d.props.get("Sticky", False) and d._rect is not None]
            _shift_subtree(node, -node._scroll_y)
            top = r.y() + pt
            cursor = top
            for d, original_y in sticky:
                target = max(top, original_y - node._scroll_y)
                target = max(target, cursor)
                delta = target - d._rect.y()
                if abs(delta) > 0.01:
                    d._rect.translate(0, delta)
                    _shift_subtree(d, delta)
                cursor = d._rect.bottom() + 2


def _shift_subtree(node, dy):
    for k in node.gui_children():
        k._rect.translate(0, dy)
        _shift_subtree(k, dy)


def sorted_kids(node):
    kids = node.gui_children()
    return [k for _, k in sorted(enumerate(kids), key=lambda t: (t[1].props.get("ZIndex", 1), t[0]))]


def corner_of(node):
    c = node.modifier("UICorner")
    return float(c.props["CornerRadius"]) if c else 0.0


def _rr_path(rect, radius):
    path = QPainterPath()
    r = min(radius, rect.width() / 2, rect.height() / 2)
    if r > 0:
        path.addRoundedRect(rect, r, r)
    else:
        path.addRect(rect)
    return path


def _font(p):
    f = QFont(p.get("Font", "Segoe UI"))
    f.setPixelSize(max(4, int(p.get("TextSize", 16))))
    f.setBold(bool(p.get("Bold", False)))
    return f


def _halign(name):
    return {"Left": Qt.AlignLeft, "Right": Qt.AlignRight}.get(name, Qt.AlignHCenter) | Qt.AlignVCenter


def paint_screen(painter, screen):
    layout_screen(screen)
    painter.setRenderHint(QPainter.Antialiasing, True)
    painter.setRenderHint(QPainter.TextAntialiasing, True)
    painter.setRenderHint(QPainter.SmoothPixmapTransform, True)
    painter.save()
    painter.setClipRect(screen._rect)
    painter.fillRect(screen._rect, qcolor(screen.props.get("BackgroundColor3", "#FFFFFF")))
    for k in sorted_kids(screen):
        paint_node(painter, k)
    painter.restore()


def paint_node(painter, n):
    p = n.props
    if not p.get("Visible", True) or (n.cls == "AudioPlayer" and not p.get("ShowControls")):
        return
    r = n._rect
    painter.save()
    rot = float(p.get("Rotation", 0))
    if rot:
        c = r.center()
        painter.translate(c)
        painter.rotate(rot)
        painter.translate(-c)
    radius = corner_of(n)
    path = _rr_path(r, radius)

    # الخلفية
    grad = n.modifier("UIGradient")
    bt = float(p.get("BackgroundTransparency", 0))
    if n.cls == "AudioPlayer" or (n.cls in ("Slider", "ProgressBar", "Toggle", "TextLabel", "ImageLabel", "ImageButton") and bt >= 1):
        pass
    elif bt < 1 or grad:
        if grad:
            import math
            a = math.radians(grad.props.get("Rotation", 90) - 90)
            cx, cy = r.center().x(), r.center().y()
            dx, dy = math.cos(a) * r.width() / 2, math.sin(a) * r.height() / 2
            g = QLinearGradient(QPointF(cx - dx, cy - dy), QPointF(cx + dx, cy + dy))
            g.setColorAt(0, qcolor(grad.props["Color0"], bt))
            g.setColorAt(1, qcolor(grad.props["Color1"], bt))
            painter.fillPath(path, QBrush(g))
        else:
            if n.cls == "Slider":
                pass
            elif n.cls == "ProgressBar":
                painter.fillPath(_rr_path(r, radius or r.height() / 2), qcolor(p["BackgroundColor3"], bt))
            else:
                painter.fillPath(path, qcolor(p["BackgroundColor3"], bt))

    # المحتوى حسب النوع
    _paint_content(painter, n, r, radius)

    # الأبناء (مع قص عند الحاجة)
    kids = sorted_kids(n)
    if kids:
        painter.save()
        if p.get("ClipsDescendants") or n.cls == "ScrollingFrame":
            painter.setClipPath(path, Qt.IntersectClip)
        for k in kids:
            paint_node(painter, k)
        painter.restore()

    if n.cls == "ScrollingFrame" and getattr(n, "_content_h", 0) > r.height() + 1:
        ch, vh = n._content_h, r.height()
        thickness = max(3.0, float(p.get("ScrollBarThickness", 10)))
        th = max(24.0, vh * vh / ch)
        ty = r.y() + (vh - th) * (n._scroll_y / max(1.0, ch - vh))
        painter.setPen(Qt.NoPen)
        painter.setBrush(qcolor(p.get("ScrollBarTrackColor", "#334155"), 0.30))
        painter.drawRoundedRect(QRectF(r.right() - thickness - 2, r.y() + 3, thickness, vh - 6), thickness / 2, thickness / 2)
        painter.setBrush(qcolor(p.get("ScrollBarColor", "#94A3B8"), 0.10))
        painter.drawRoundedRect(QRectF(r.right() - thickness - 2, ty + 3, thickness, max(4.0, th - 6)), thickness / 2, thickness / 2)
    # الحدود (UIStroke) داخل العنصر
    st = n.modifier("UIStroke")
    if st and float(st.props["Thickness"]) > 0:
        t = float(st.props["Thickness"])
        inner = r.adjusted(t / 2, t / 2, -t / 2, -t / 2)
        stroke_gradient = st.modifier("UIGradient")
        if stroke_gradient:
            import math
            a = math.radians(stroke_gradient.props.get("Rotation", 90) - 90)
            cx, cy = r.center().x(), r.center().y()
            dx, dy = math.cos(a) * r.width() / 2, math.sin(a) * r.height() / 2
            brush = QLinearGradient(QPointF(cx - dx, cy - dy), QPointF(cx + dx, cy + dy))
            alpha = float(st.props.get("Transparency", 0))
            brush.setColorAt(0, qcolor(stroke_gradient.props["Color0"], alpha))
            brush.setColorAt(1, qcolor(stroke_gradient.props["Color1"], alpha))
            pen = QPen(brush, t)
        else:
            pen = QPen(qcolor(st.props["Color"], st.props.get("Transparency", 0)), t)
        painter.setPen(pen)
        painter.setBrush(Qt.NoBrush)
        painter.drawPath(_rr_path(inner, max(0, radius - t / 2)))
    painter.restore()


def _paint_content(painter, n, r, radius):
    p = n.props
    c = n.cls
    if c in ("ScreenSharing", "RemoteDesktop"):
        # These are intentionally empty frames.  The live image is supplied by
        # Play Here/export runtime; the editor must not add labels or controls.
        return
    elif c in ("TextLabel", "TextButton"):
        if c == "TextButton" and p.get("Image"):
            pm = load_pixmap(p.get("Image"))
            if pm is not None:
                painter.save()
                painter.setClipPath(_rr_path(r, radius), Qt.IntersectClip)
                painter.setOpacity(1 - float(p.get("ImageTransparency", 0)))
                mode = p.get("ScaleType", "Fit")
                if mode == "Stretch":
                    painter.drawPixmap(r, pm, QRectF(pm.rect()))
                else:
                    sx, sy = r.width() / pm.width(), r.height() / pm.height()
                    scale = max(sx, sy) if mode == "Crop" else min(sx, sy)
                    w, h = pm.width() * scale, pm.height() * scale
                    painter.drawPixmap(QRectF(r.center().x() - w / 2, r.center().y() - h / 2, w, h),
                                       pm, QRectF(pm.rect()))
                painter.restore()
        painter.setPen(qcolor(p["TextColor3"]))
        painter.setFont(_font(p))
        painter.drawText(r.adjusted(8, 2, -8, -2), _halign(p["TextXAlignment"]) | (Qt.TextWordWrap if p.get("TextWrapped", True) else 0), str(p["Text"]))
    elif c == "TextBox":
        txt = str(p.get("Text", ""))
        col = qcolor(p["TextColor3"])
        if not txt:
            txt = str(p.get("PlaceholderText", ""))
            col.setAlphaF(0.5)
        painter.setPen(col)
        painter.setFont(_font(p))
        if p.get("MultiLine"):
            fl = {"Left": Qt.AlignLeft, "Right": Qt.AlignRight}.get(p["TextXAlignment"], Qt.AlignHCenter) | Qt.AlignTop | Qt.TextWordWrap
            painter.drawText(r.adjusted(12, 10, -12, -10), fl, txt)
        else:
            painter.drawText(r.adjusted(12, 2, -12, -2), _halign(p["TextXAlignment"]), txt)
    elif c in ("ImageLabel", "ImageButton"):
        pm = load_pixmap(p.get("Image", ""))
        if pm is None:
            # Placeholder is only a glyph, never a frame/card behind the image.
            painter.save()
            painter.setPen(QColor("#9AA6B8"))
            f = QFont("Segoe UI Symbol"); f.setPixelSize(max(16, min(34, int(min(r.width(), r.height()) * .30))))
            painter.setFont(f)
            painter.drawText(r.adjusted(0, -5, 0, -5), Qt.AlignCenter, "⊠")
            f2 = QFont("Segoe UI"); f2.setPixelSize(10); painter.setFont(f2)
            painter.drawText(r.adjusted(3, r.height() * .58, -3, -2), Qt.AlignHCenter | Qt.AlignTop, "Double-click to add image")
            painter.restore()
        else:
            painter.save()
            painter.setClipPath(_rr_path(r, radius), Qt.IntersectClip)
            painter.setOpacity(1 - float(p.get("ImageTransparency", 0)))
            mode = p.get("ScaleType", "Fit")
            if mode == "Stretch":
                painter.drawPixmap(r, pm, QRectF(pm.rect()))
            else:
                sx, sy = r.width() / pm.width(), r.height() / pm.height()
                s = max(sx, sy) if mode == "Crop" else min(sx, sy)
                w, h = pm.width() * s, pm.height() * s
                painter.drawPixmap(QRectF(r.center().x() - w / 2, r.center().y() - h / 2, w, h), pm,
                                   QRectF(pm.rect()))
            painter.restore()
    elif c == "VideoFrame":
        _paint_video(painter, n, r, radius)
    elif c == "AudioPlayer":
        _paint_audio(painter, n, r)
    elif c == "WebView":
        _paint_webview(painter, n, r)
    elif c == "Toggle":
        box = min(r.height() - 8, 22)
        right = p["TextXAlignment"] == "Right"
        bx = r.right() - box - 2 if right else r.x() + 2
        br = QRectF(bx, r.center().y() - box / 2, box, box)
        painter.setPen(QPen(QColor("#94A3B8"), 1.5))
        painter.setBrush(QColor("#0D99FF") if p.get("Checked") else Qt.NoBrush)
        painter.drawRoundedRect(br, 6, 6)
        if p.get("Checked"):
            painter.setPen(QPen(QColor("white"), 2.2, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
            painter.drawPolyline(QPolygonF([QPointF(br.x() + box * .25, br.center().y()),
                                            QPointF(br.x() + box * .44, br.y() + box * .72),
                                            QPointF(br.x() + box * .76, br.y() + box * .3)]))
        painter.setPen(qcolor(p["TextColor3"]))
        painter.setFont(_font(p))
        tr = QRectF(r.x() + (4 if right else box + 12), r.y(), r.width() - box - 16, r.height())
        painter.drawText(tr, Qt.AlignVCenter | (Qt.AlignRight if right else Qt.AlignLeft), str(p["Text"]))
    elif c == "Slider":
        v = max(0, min(100, float(p.get("Value", 50)))) / 100
        ty = r.center().y()
        track = QRectF(r.x() + 8, ty - 3, r.width() - 16, 6)
        painter.setPen(Qt.NoPen)
        painter.setBrush(QColor("#CBD5E1"))
        painter.drawRoundedRect(track, 3, 3)
        painter.setBrush(qcolor(p["BackgroundColor3"]))
        painter.drawRoundedRect(QRectF(track.x(), track.y(), track.width() * v, 6), 3, 3)
        painter.setBrush(QColor("white"))
        painter.setPen(QPen(qcolor(p["BackgroundColor3"]), 2))
        painter.drawEllipse(QPointF(track.x() + track.width() * v, ty), 9, 9)
    elif c == "ProgressBar":
        v = max(0, min(100, float(p.get("Value", 60)))) / 100
        rr = radius or r.height() / 2
        fill = QRectF(r.x(), r.y(), r.width() * v, r.height())
        painter.save()
        painter.setClipPath(_rr_path(r, rr))
        painter.fillRect(fill, qcolor(p.get("FillColor3", "#0D99FF")))
        painter.restore()
    elif c == "Dropdown":
        painter.setPen(qcolor(p["TextColor3"]))
        painter.setFont(_font(p))
        first = str(p["Text"]).split(",")[0].strip()
        painter.drawText(r.adjusted(12, 0, -34, 0), _halign(p["TextXAlignment"]), first)
        painter.setPen(QPen(qcolor(p["TextColor3"]), 2, Qt.SolidLine, Qt.RoundCap))
        cx, cy = r.right() - 18, r.center().y()
        painter.drawPolyline(QPolygonF([QPointF(cx - 5, cy - 2), QPointF(cx, cy + 3), QPointF(cx + 5, cy - 2)]))


def hit_test(screen, pt):
    """أعلى عنصر تحت النقطة (إحداثيات الشاشة). يحترم القص داخل ScrollingFrame."""
    layout_screen(screen)

    def rec(node, clip):
        for k in reversed(sorted_kids(node)):
            if not k.props.get("Visible", True) or (k.cls == "AudioPlayer" and not k.props.get("ShowControls")):
                continue
            inside_clip = clip is None or clip.contains(pt)
            sub_clip = clip
            if k.props.get("ClipsDescendants") or k.cls == "ScrollingFrame":
                sub_clip = k._rect if clip is None else k._rect.intersected(clip)
            hit = rec(k, sub_clip)
            if hit:
                return hit
            if inside_clip and k._rect.contains(pt):
                return k
        return None
    return rec(screen, None)


def _paint_video(painter, n, r, radius):
    """يعرض إطار الفيديو الحقيقي (QtMultimedia) ويتحدث أثناء المعاينة داخل المحرر."""
    from . import videoframes
    p = n.props
    path = str(p.get("Video", "") or "")
    painter.save()
    painter.setClipPath(_rr_path(r, radius), Qt.IntersectClip)
    painter.fillRect(r, QColor("#05070B"))
    auto = {"loop": p.get("Looped", True), "start": p.get("StartTime", 0), "end": p.get("EndTime", 0)} if p.get("Playing", True) else None
    img = videoframes.get().frame(path, auto) if path and os.path.isfile(path) else None
    playing = bool(path) and videoframes.get().is_playing(path)
    if img is not None and not img.isNull():
        mode = p.get("ScaleType", "Fit")
        sx, sy = r.width() / img.width(), r.height() / img.height()
        sc = max(sx, sy) if mode == "Crop" else min(sx, sy)
        if mode == "Stretch":
            painter.drawImage(r, img)
        else:
            w, h = img.width() * sc, img.height() * sc
            painter.drawImage(QRectF(r.center().x() - w / 2, r.center().y() - h / 2, w, h), img)
    else:
        g = QLinearGradient(r.topLeft(), r.bottomRight())
        g.setColorAt(0, QColor("#16203A")); g.setColorAt(1, QColor("#0A0F1E"))
        painter.fillRect(r, QBrush(g))
    if not playing and not p.get("Playing", True):
        d = max(34.0, min(64.0, min(r.width(), r.height()) * 0.28))
        c0 = r.center()
        painter.setPen(Qt.NoPen)
        painter.setBrush(QColor(0, 0, 0, 120))
        painter.drawEllipse(c0, d / 2 + 5, d / 2 + 5)
        painter.setBrush(QColor("#FFFFFF"))
        painter.drawPolygon(QPolygonF([QPointF(c0.x() - d * .14, c0.y() - d * .24), QPointF(c0.x() - d * .14, c0.y() + d * .24),
                                       QPointF(c0.x() + d * .26, c0.y())]))
    if not path:
        painter.setPen(QColor("#9AA6B8"))
        f = QFont("Segoe UI"); f.setPixelSize(12); painter.setFont(f)
        painter.drawText(r.adjusted(4, r.height() * .62, -4, -4), Qt.AlignHCenter | Qt.AlignTop, "Double-click to choose a video")
    elif img is None:
        painter.setPen(QColor("#9AA6B8"))
        f = QFont("Segoe UI"); f.setPixelSize(11); painter.setFont(f)
        painter.drawText(r.adjusted(4, r.height() * .66, -4, -4), Qt.AlignHCenter | Qt.AlignTop, Path(path).name[:48])
    painter.restore()


def _paint_audio(painter, n, r):
    p = n.props
    from .media import fmt_time
    dur = float(p.get("NaturalDuration", 0) or 0)
    name = p.get("Title") or (Path(p.get("Audio", "")).name if p.get("Audio") else "Choose an audio file")
    if not p.get("ShowControls"):
        # علامة في المحرر فقط — الصوت غير مرئي تماماً في التطبيق
        painter.save()
        acc = QColor("#8B5CF6")
        fill = QColor(acc); fill.setAlpha(46)
        painter.setPen(QPen(QColor(139, 92, 246, 200), 1.4, Qt.DashLine))
        painter.setBrush(fill)
        painter.drawRoundedRect(r.adjusted(.7, .7, -.7, -.7), 9, 9)
        cy = r.center().y()
        painter.setPen(Qt.NoPen); painter.setBrush(QColor("#C4B5FD"))
        x = r.x() + 12
        painter.drawPolygon(QPolygonF([QPointF(x, cy - 4), QPointF(x + 6, cy - 4), QPointF(x + 13, cy - 10), QPointF(x + 13, cy + 10),
                                       QPointF(x + 6, cy + 4), QPointF(x, cy + 4)]))
        painter.setPen(QPen(QColor("#C4B5FD"), 1.8, Qt.SolidLine, Qt.RoundCap))
        painter.setBrush(Qt.NoBrush)
        painter.drawArc(QRectF(x + 11, cy - 6, 8, 12), -60 * 16, 120 * 16)
        painter.drawArc(QRectF(x + 12, cy - 11, 14, 22), -60 * 16, 120 * 16)
        f = QFont("Segoe UI"); f.setPixelSize(max(10, min(13, int(r.height() * .32)))); f.setBold(True)
        painter.setFont(f); painter.setPen(QColor("#EDE9FE"))
        label = name + (f"  •  {fmt_time(dur)}" if dur else "")
        painter.drawText(QRectF(x + 34, r.y(), r.width() - 50, r.height()), Qt.AlignVCenter | Qt.AlignLeft, label[:44])
        painter.restore()
        return
    # وضع المشغّل المرئي (اختياري)
    painter.fillPath(_rr_path(r, 12), qcolor(p.get("BackgroundColor3", "#1E293B"), p.get("BackgroundTransparency", 0)))
    acc = qcolor(p.get("AccentColor3", "#4F8CFF"))
    fg = qcolor(p.get("TextColor3", "#F1F5F9"))
    h = r.height()
    d = min(h - 16, 44)
    cx, cy = r.x() + 14 + d / 2, r.center().y()
    painter.setPen(Qt.NoPen)
    painter.setBrush(acc)
    painter.drawEllipse(QPointF(cx, cy), d / 2, d / 2)
    painter.setBrush(QColor("white"))
    painter.drawPolygon(QPolygonF([QPointF(cx - d * .1, cy - d * .2), QPointF(cx - d * .1, cy + d * .2), QPointF(cx + d * .22, cy)]))
    f = QFont("Segoe UI"); f.setPixelSize(max(10, int(h * 0.24))); f.setBold(True)
    painter.setFont(f); painter.setPen(fg)
    left = r.x() + 14 + d + 12
    painter.drawText(QRectF(left, r.y() + 6, r.width() - (left - r.x()) - 80, h * .45), Qt.AlignLeft | Qt.AlignVCenter, name[:60])
    seed = sum(map(ord, str(p.get("Audio", "x")))) or 7
    x0, x1 = left, r.right() - 14
    bars = max(8, int((x1 - x0) / 5))
    painter.setPen(Qt.NoPen)
    for i in range(bars):
        hh = (0.25 + 0.75 * (((seed * (i + 3) * 2654435761) >> 7) % 100) / 100.0) * (h * 0.26)
        col = QColor(acc) if i < bars * 0.3 else QColor(fg); col.setAlphaF(1.0 if i < bars * 0.3 else 0.35)
        painter.setBrush(col)
        painter.drawRoundedRect(QRectF(x0 + i * 5, r.y() + h * 0.66 - hh / 2, 3, hh), 1.5, 1.5)
    f2 = QFont("Segoe UI"); f2.setPixelSize(max(9, int(h * 0.19))); painter.setFont(f2); painter.setPen(qcolor(p.get("TextColor3", "#F1F5F9"), 0.35))
    painter.drawText(QRectF(r.right() - 80, r.y() + 6, 68, h * .45), Qt.AlignRight | Qt.AlignVCenter, fmt_time(dur) if dur else "0:00")


def _paint_webview(painter, n, r):
    p = n.props
    painter.save()
    painter.setClipRect(r)
    painter.fillRect(r, QColor("#FFFFFF"))
    bar = QRectF(r.x(), r.y(), r.width(), 34)
    painter.fillRect(bar, QColor("#EEF1F6"))
    painter.setPen(Qt.NoPen)
    for i, col in enumerate(("#FF5F57", "#FEBC2E", "#28C840")):
        painter.setBrush(QColor(col)); painter.drawEllipse(QPointF(r.x() + 16 + i * 16, r.y() + 17), 4.5, 4.5)
    pill = QRectF(r.x() + 76, r.y() + 6, max(40, r.width() - 92), 22)
    painter.setBrush(QColor("#FFFFFF")); painter.drawRoundedRect(pill, 11, 11)
    f = QFont("Segoe UI"); f.setPixelSize(11); painter.setFont(f); painter.setPen(QColor("#475569"))
    painter.drawText(pill.adjusted(12, 0, -8, 0), Qt.AlignVCenter | Qt.AlignLeft, str(p.get("Url", ""))[:90])
    painter.setPen(QPen(QColor("#CBD5E1"), 2))
    c = QPointF(r.center().x(), r.center().y() + 14)
    painter.setBrush(Qt.NoBrush)
    painter.drawEllipse(c, 26, 26); painter.drawEllipse(c, 11, 26); painter.drawLine(QPointF(c.x() - 26, c.y()), QPointF(c.x() + 26, c.y()))
    painter.setPen(QColor("#94A3B8")); f.setPixelSize(12); painter.setFont(f)
    painter.drawText(QRectF(r.x(), c.y() + 34, r.width(), 20), Qt.AlignHCenter, "Web page (loads when the app runs)")
    painter.restore()
