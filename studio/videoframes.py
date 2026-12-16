"""معاينة الفيديو والصوت داخل المحرر نفسه (QtMultimedia): يعرض إطار الفيديو الحقيقي ويشغّله."""
import os
from PySide6.QtCore import QObject, Signal, QUrl, QTimer
from . import webmedia

try:
    from PySide6.QtMultimedia import QMediaPlayer, QAudioOutput, QVideoSink, QMediaDevices
    HAVE = True
except Exception:  # pragma: no cover
    HAVE = False


def _have_audio():
    """بيئات بدون واجهة (اختبارات/سيرفرات) لا تملك جهاز صوت — نتجنب إنشاء QAudioOutput فيها."""
    import os
    if os.environ.get("GUI_STUDIO_NO_AUDIO") or os.environ.get("QT_QPA_PLATFORM") == "offscreen":
        return False
    try:
        return bool(QMediaDevices.audioOutputs())
    except Exception:
        return False


class EditorMedia(QObject):
    changed = Signal()
    error = Signal(str)

    def __init__(self):
        super().__init__()
        self._e = {}
        self._pending = set()

    def _open(self, path, auto=None):
        e = {"img": None, "want": False, "end": 0.0, "start": 0.0, "loop": False}
        if auto:
            e.update(want=True, loop=bool(auto.get("loop")), start=float(auto.get("start", 0)), end=float(auto.get("end", 0)), probing=False)
        pl, sink = QMediaPlayer(), QVideoSink()
        pl.setVideoSink(sink)
        e.update(player=pl, sink=sink, out=None)
        sink.videoFrameChanged.connect(lambda f, p=path: self._on_frame(p, f))
        pl.positionChanged.connect(lambda ms, p=path: self._on_pos(p, ms))
        pl.mediaStatusChanged.connect(lambda st, p=path: self._on_status(p, st))
        self._e[path] = e
        pl.errorOccurred.connect(lambda err, msg, p=path: self.error.emit(f"تعذر تشغيل {os.path.basename(p)} في المحرر: {msg}"))
        pl.setSource(QUrl.fromLocalFile(path))
        if not e["want"] and webmedia.kind_of(path) != "audio":
            pl.play()  # لتلتقط أول إطار ثم تتوقف (الصوت فقط ما يحتاج)
        return e

    def _on_frame(self, path, frame):
        e = self._e.get(path)
        if not e or not frame.isValid():
            return
        e["img"] = frame.toImage()
        if not e["want"] and e.get("probing", True):
            e["probing"] = False
            e["player"].pause()
        self.changed.emit()

    def _on_pos(self, path, ms):
        e = self._e.get(path)
        if e and e["want"] and e["end"] > 0 and ms >= e["end"] * 1000:
            if e["loop"]:
                e["player"].setPosition(int(e["start"] * 1000))
            else:
                self.stop(path)

    def _on_status(self, path, st):
        e = self._e.get(path)
        if e and e["want"] and st == QMediaPlayer.EndOfMedia:
            if e["loop"]:
                e["player"].setPosition(int(e["start"] * 1000)); e["player"].play()
            else:
                e["want"] = False
                self.changed.emit()

    # ---- واجهة عامة ----
    def frame(self, path, auto=None):
        if not HAVE or not path:
            return None
        e = self._e.get(path)
        if e is None:
            if path not in self._pending:       # لا نفتح المشغّل داخل paintEvent
                self._pending.add(path)
                QTimer.singleShot(0, lambda p=path, a=auto: (self._pending.discard(p), self._e.get(p) or self._open(p, a)))
            return None
        return e["img"]

    def is_playing(self, path):
        e = self._e.get(path)
        return bool(e and e["want"])

    def toggle(self, path, start=0.0, end=0.0, volume=1.0, loop=False):
        if not HAVE or not path:
            return False
        e = self._e.get(path) or self._open(path)
        if e["want"]:
            self.stop(path)
            return False
        if webmedia.kind_of(path) == "audio" and not _have_audio():
            self.error.emit("لا يوجد جهاز إخراج صوت (سماعات) متصل بالكمبيوتر — ما أقدر أشغّل الصوت.")
            return False
        e.update(want=True, start=float(start), end=float(end), loop=bool(loop), probing=False)
        if e["out"] is None and _have_audio():    # بدون جهاز صوت: تشغيل صامت بدل الانهيار
            try:
                e["out"] = QAudioOutput(QMediaDevices.defaultAudioOutput())
                e["player"].setAudioOutput(e["out"])
            except Exception:
                e["out"] = None
        if e["out"] is not None:
            e["out"].setVolume(max(0.0, min(1.0, float(volume))))
        e["player"].setPosition(int(float(start) * 1000))
        e["player"].play()
        self.changed.emit()
        return True

    def stop(self, path):
        e = self._e.get(path)
        if e:
            e["want"] = False
            e["player"].pause()
            self.changed.emit()

    def stop_all(self):
        for p in list(self._e):
            self.stop(p)

    def refresh(self, path):
        """بعد استبدال الملف."""
        e = self._e.pop(path, None)
        if e:
            e["player"].stop()


_inst = None


def get():
    global _inst
    if _inst is None:
        _inst = EditorMedia()
    return _inst
