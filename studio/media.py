"""نظام الوسائط الذكي: تحديد مقاس الصورة/الفيديو تلقائياً + تحكم مباشر بدون إطار أو نص حولها."""
import os
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QImageReader
from PySide6.QtWidgets import (QSlider, QSizePolicy, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QCheckBox, QComboBox,
                               QDoubleSpinBox, QGridLayout)

MEDIA_CLASSES = ("ImageLabel", "ImageButton", "VideoFrame")
AV_CLASSES = ("VideoFrame", "AudioPlayer")
IMAGE_EXT = {".png", ".jpg", ".jpeg", ".webp", ".bmp", ".gif", ".svg"}
VIDEO_EXT = {".mp4", ".webm", ".mov", ".m4v", ".mkv", ".avi"}
AUDIO_EXT = {".mp3", ".wav", ".ogg", ".m4a", ".aac", ".flac", ".opus"}
IMAGE_FILTER = "Images (*.png *.jpg *.jpeg *.webp *.bmp *.gif *.svg)"
VIDEO_FILTER = "Videos (*.mp4 *.webm *.mov *.m4v *.mkv *.avi)"
AUDIO_FILTER = "Audio (*.mp3 *.wav *.ogg *.m4a *.aac *.flac *.opus)"


def media_kind(path):
    ext = os.path.splitext(str(path))[1].lower()
    return "image" if ext in IMAGE_EXT else "video" if ext in VIDEO_EXT else "audio" if ext in AUDIO_EXT else None


def image_size(path):
    r = QImageReader(str(path))
    s = r.size()
    return (s.width(), s.height()) if s.isValid() and s.width() > 0 else None


def probe_full(path, timeout_ms=3000):
    """يقرأ من الفيديو/الصوت: الأبعاد، المدة، وهل فيه مسار صوت."""
    out = {"size": None, "dur": 0.0, "audio": False}
    try:
        from PySide6.QtMultimedia import QMediaPlayer, QMediaMetaData
        from PySide6.QtCore import QEventLoop, QTimer, QUrl
        player = QMediaPlayer()
        loop = QEventLoop()

        def check(*_):
            r = player.metaData().value(QMediaMetaData.Resolution)
            if r is not None and hasattr(r, "width") and r.width() > 0:
                out["size"] = (r.width(), r.height())
            if player.duration() > 0:
                out["dur"] = player.duration() / 1000.0
            out["audio"] = bool(player.hasAudio())
            if player.mediaStatus() in (QMediaPlayer.LoadedMedia, QMediaPlayer.BufferedMedia) and out["dur"] > 0:
                if out["audio"]:
                    loop.quit()
                elif not state["late"]:       # نمهل لحظة لتظهر معلومات مسار الصوت
                    state["late"] = True
                    QTimer.singleShot(500, loop.quit)
        state = {"late": False}
        player.hasAudioChanged.connect(check)
        player.tracksChanged.connect(check)
        player.metaDataChanged.connect(check)
        player.durationChanged.connect(check)
        player.mediaStatusChanged.connect(check)
        player.errorOccurred.connect(lambda *a: loop.quit())
        QTimer.singleShot(timeout_ms, loop.quit)
        player.setSource(QUrl.fromLocalFile(str(path)))
        loop.exec()
        check()
        player.setSource(QUrl())
    except Exception:
        pass
    try:
        from . import webmedia
        ha = webmedia.has_audio_track(path)
        if ha is not None:
            out["audio"] = ha
    except Exception:
        pass
    return out


def probe_media(path, timeout_ms=3000):
    r = probe_full(path, timeout_ms)
    return r["size"], r["dur"]


def hidden_sound(node):
    """صوت بلا واجهة: لا يُرسم ولا يُحدَّد على الشاشة — يظهر فقط في Explorer."""
    return node.cls == "AudioPlayer" and not node.props.get("ShowControls")


def video_size(path, timeout_ms=2500):
    return probe_media(path, timeout_ms)[0]


def fmt_time(sec):
    sec = int(round(sec or 0))
    return f"{sec // 60}:{sec % 60:02d}" if sec < 3600 else f"{sec // 3600}:{sec % 3600 // 60:02d}:{sec % 60:02d}"


def natural_size(path, kind=None):
    kind = kind or media_kind(path)
    if kind == "image":
        return image_size(path)
    if kind == "video":
        return video_size(path)
    return None


def fit_inside(w, h, max_w, max_h):
    """يصغّر (ولا يكبّر) مع الحفاظ على النسبة."""
    s = min(1.0, max_w / max(1, w), max_h / max(1, h))
    return max(8, round(w * s)), max(8, round(h * s))


def initial_size(path, container_w, container_h, kind=None):
    """المقاس الذكي عند الإدراج: الحجم الأصلي، لكن بحد أقصى 60% من الحاوية، والنسبة ثابتة."""
    nat = natural_size(path, kind) or (1280, 720)
    w, h = fit_inside(nat[0], nat[1], container_w * 0.6, container_h * 0.6)
    return nat, (w, h)


def ratio_of(node):
    nw, nh = node.props.get("NaturalW", 0), node.props.get("NaturalH", 0)
    if nw and nh:
        return nw / nh
    r = getattr(node, "_rect", None)
    return (r.width() / max(1, r.height())) if r is not None else 1.0


def lock_enabled(node):
    """لا يوجد قفل نسبة تلقائي: الحجم حرّ تماماً (Shift أثناء السحب يحافظ على النسبة مؤقتاً)."""
    return False


def set_pixel_size(node, w, h):
    """يضبط حجماً صريحاً بالبكسل مع إبقاء مركز العنصر في مكانه."""
    r = node._rect
    ow, oh = (r.width(), r.height()) if r is not None else (w, h)
    a = node.props["AnchorPoint"]
    pos = node.props["Position"]
    pos[1] = round(pos[1] + (w - ow) * (a[0] - 0.5), 2)
    pos[3] = round(pos[3] + (h - oh) * (a[1] - 0.5), 2)
    node.props["Size"] = [0, int(round(w)), 0, int(round(h))]


class MediaBox(QWidget):
    """لوحة تحكم مباشرة بالوسائط داخل Properties — بدون زر Apply."""
    before = Signal(object, str)
    after = Signal(object, str)
    replaceRequested = Signal(object)
    previewRequested = Signal(object)

    def __init__(self):
        super().__init__()
        self.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Maximum)
        v = QVBoxLayout(self)
        v.setContentsMargins(0, 0, 0, 6)
        v.setSpacing(5)
        cat = QLabel("▾ MEDIA  •  الوسائط")
        cat.setObjectName("cat")
        cat.setFixedHeight(24)
        v.addWidget(cat)
        body = QVBoxLayout()
        body.setContentsMargins(10, 2, 10, 0)
        body.setSpacing(6)
        v.addLayout(body)
        self.file_lbl = QLabel("")
        self.file_lbl.setWordWrap(True)
        self.replace_btn = QPushButton("Choose / Replace file…")
        self.replace_btn.setObjectName("primary")
        self.replace_btn.clicked.connect(lambda: self.node and self.replaceRequested.emit(self.node))
        body.addWidget(self.file_lbl)
        body.addWidget(self.replace_btn)
        self.preview_btn = QPushButton("▶  Preview in editor  •  معاينة")
        self.preview_btn.clicked.connect(lambda: self.node and self.previewRequested.emit(self.node))
        body.addWidget(self.preview_btn)
        self.sound_cb = QCheckBox("🔊 This video has sound — enable it?  •  هل تريد تفعيل الصوت؟")
        self.sound_cb.setChecked(True)
        self.sound_cb.toggled.connect(self._sound_toggled)
        body.addWidget(self.sound_cb)
        vr = QHBoxLayout(); vr.setSpacing(6)
        self.vol_lbl = QLabel("Volume")
        self.vol = QSlider(Qt.Horizontal); self.vol.setRange(0, 100)
        self.vol.valueChanged.connect(self._vol_changed)
        vr.addWidget(self.vol_lbl); vr.addWidget(self.vol, 1)
        self.vol_row = QWidget(); self.vol_row.setLayout(vr); vr.setContentsMargins(0, 0, 0, 0)
        body.addWidget(self.vol_row)
        self.info = QLabel("")
        self.info.setObjectName("hint")
        self.info.setWordWrap(True)
        body.addWidget(self.info)
        row = QHBoxLayout()
        row.setSpacing(4)
        self.w = QDoubleSpinBox(); self.h = QDoubleSpinBox()
        for s in (self.w, self.h):
            s.setDecimals(0); s.setRange(8, 20000); s.setKeyboardTracking(False)
        row.addWidget(QLabel("W")); row.addWidget(self.w, 1)
        row.addWidget(QLabel("H")); row.addWidget(self.h, 1)
        body.addLayout(row)
        self.lock = QCheckBox("Lock ratio")
        self.lock.setChecked(False)
        self.lock.hide()
        body.addWidget(self.lock)
        self.grid_w = QWidget()
        grid = QGridLayout(self.grid_w); grid.setContentsMargins(0, 0, 0, 0); grid.setSpacing(4)
        self._presets = [("Original", "original"), ("Fit screen", "fit"), ("Fill width", "fill"),
                         ("50%", "half"), ("200%", "double"), ("Reset", "reset")]
        for i, (label, key) in enumerate(self._presets):
            b = QPushButton(label)
            b.clicked.connect(lambda _=False, k=key: self._preset(k))
            grid.addWidget(b, i // 3, i % 3)
        body.addWidget(self.grid_w)
        self.fit_cb = QComboBox()
        self.fit_cb.addItems(["Fill (crop)", "Stretch", "Fit (keep all)"])
        fr = QHBoxLayout(); fr.addWidget(QLabel("Scale type")); fr.addWidget(self.fit_cb, 1)
        self.fit_row = QWidget(); self.fit_row.setLayout(fr); fr.setContentsMargins(0, 0, 0, 0)
        body.addWidget(self.fit_row)
        self.node = None
        self._busy = False
        self.w.valueChanged.connect(lambda v: self._size_edit("w", v))
        self.h.valueChanged.connect(lambda v: self._size_edit("h", v))
        self.lock.toggled.connect(self._lock_toggled)
        self.fit_cb.currentTextChanged.connect(self._fit_changed)
        hint = QLabel("الحجم حرّ تماماً: اسحب أي مقبض. Shift = حافظ على النسبة. نوع التعبئة يتحكم بكيف تظهر الصورة داخل الإطار.")
        hint.setObjectName("hint"); hint.setWordWrap(True)
        body.addWidget(hint)

    # ---- ربط بالعقدة ----
    def bind(self, node, screen_size):
        self.node, self.screen_size = node, screen_size
        p = node.props
        key = {"VideoFrame": "Video", "AudioPlayer": "Audio"}.get(node.cls, "Image")
        src = str(p.get(key, ""))
        is_audio, is_av = node.cls == "AudioPlayer", node.cls in AV_CLASSES
        self.preview_btn.setVisible(is_av)
        has_snd = bool(p.get("HasAudio", True))
        self.sound_cb.setVisible(node.cls == "VideoFrame" and has_snd)
        self.vol_row.setVisible(is_av)
        self._busy = True
        self.sound_cb.setChecked(not bool(p.get("Muted", False)))
        self.vol.setValue(int(float(p.get("Volume", 1.0)) * 100))
        self._busy = False
        self.lock.hide()
        self.grid_w.setVisible(not is_audio)
        self.file_lbl.setText(("📄 " + os.path.basename(src)) if src else "لا يوجد ملف — اضغط الزر لاختيار " + {"Video": "فيديو", "Audio": "صوت"}.get(key, "صورة"))
        self.fit_row.setVisible(node.cls in ("ImageLabel", "ImageButton"))
        self._busy = True
        r = node._rect
        if r is not None:
            self.w.setValue(round(r.width())); self.h.setValue(round(r.height()))
        self.lock.setChecked(False)
        self.fit_cb.setCurrentText({"Crop": "Fill (crop)", "Stretch": "Stretch", "Fit": "Fit (keep all)"}.get(p.get("ScaleType", "Crop"), "Fill (crop)"))
        self._busy = False
        self._info()

    def _info(self):
        p, n = self.node.props, self.node
        nw, nh = p.get("NaturalW", 0), p.get("NaturalH", 0)
        dur = p.get("NaturalDuration", 0) or 0
        durtxt = f" • المدة {fmt_time(dur)}" if dur else ""
        if n.cls == "AudioPlayer":
            self.info.setText(("المدة " + fmt_time(dur)) if dur else "المدة غير معروفة — تُقرأ عند التشغيل. أي مدة مدعومة.")
        elif nw and nh:
            self.info.setText(f"الأصلي: {nw}×{nh} px • النسبة {nw / nh:.3f}:1{durtxt}" + ("" if p.get("HasAudio", True) else " • 🔇 هذا الفيديو بدون مسار صوت"))
        else:
            self.info.setText("المقاس الأصلي غير معروف — اختر ملفاً محلياً ليُحدَّد تلقائياً.")

    # ---- تعديل ----
    def _commit(self, w, h):
        n = self.node
        self.before.emit(n, "Size")
        set_pixel_size(n, w, h)
        self.after.emit(n, "Size")

    def _size_edit(self, which, v):
        if self._busy or not self.node:
            return
        w, h = self.w.value(), self.h.value()
        if self.lock.isChecked():
            r = ratio_of(self.node)
            if which == "w":
                h = max(8, round(v / r))
            else:
                w = max(8, round(v * r))
            self._busy = True
            self.w.setValue(w); self.h.setValue(h)
            self._busy = False
        self._commit(w, h)

    def _sound_toggled(self, on):
        if self._busy or not self.node:
            return
        self.before.emit(self.node, "Muted")
        self.node.props["Muted"] = not on
        self.after.emit(self.node, "Muted")

    def _vol_changed(self, v):
        if self._busy or not self.node:
            return
        self.before.emit(self.node, "Volume")
        self.node.props["Volume"] = round(v / 100.0, 2)
        self.after.emit(self.node, "Volume")

    def _lock_toggled(self, on):
        if self._busy or not self.node:
            return
        self.before.emit(self.node, "LockAspect")
        self.node.props["LockAspect"] = bool(on)
        self.after.emit(self.node, "!LockAspect")

    def _fit_changed(self, t):
        if self._busy or not self.node:
            return
        self.before.emit(self.node, "ScaleType")
        self.node.props["ScaleType"] = {"Fill (crop)": "Crop", "Stretch": "Stretch", "Fit (keep all)": "Fit"}.get(t, "Crop")
        self.after.emit(self.node, "ScaleType")

    def _preset(self, key):
        n = self.node
        if not n:
            return
        sw, sh = self.screen_size
        nw, nh = n.props.get("NaturalW", 0), n.props.get("NaturalH", 0)
        r = ratio_of(n)
        cur_w = n._rect.width() if n._rect is not None else (nw or 200)
        if key == "original" and nw:
            w, h = nw, nh
        elif key == "fit":
            w, h = fit_inside(*(nw or sw, nh or sh), sw, sh) if nw else (sw, round(sw / r))
            if h > sh:
                h = sh; w = round(h * r)
            w, h = round(w), round(h)
            if nw:  # يكبّر ليملأ أكبر قدر من الشاشة بدون قص
                s = min(sw / nw, sh / nh)
                w, h = round(nw * s), round(nh * s)
        elif key == "fill":
            w, h = sw, round(sw / r)
        elif key == "half":
            w, h = round(cur_w * 0.5), round(cur_w * 0.5 / r)
        elif key == "double":
            w, h = round(cur_w * 2), round(cur_w * 2 / r)
        elif key == "reset":
            w, h = fit_inside(nw or 640, nh or 360, sw * 0.6, sh * 0.6)
        else:
            return
        self._busy = True
        self.w.setValue(w); self.h.setValue(h)
        self._busy = False
        self._commit(max(8, w), max(8, h))
