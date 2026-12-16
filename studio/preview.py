"""نافذة Play: تشغّل نفس HTML الناتج عن التصدير داخل إطار جهاز (معاينة حقيقية 100%)."""
import tempfile
import webbrowser
from pathlib import Path
from PySide6.QtCore import Qt, QUrl, Signal, QTimer, QByteArray, QBuffer, QIODevice, QPointF
from PySide6.QtGui import QCursor, QPainter, QPolygonF
from PySide6.QtWidgets import (QApplication, QDialog, QVBoxLayout, QHBoxLayout, QComboBox, QPushButton, QLabel, QWidget)
from .model import DEVICES

try:
    from PySide6.QtWebEngineWidgets import QWebEngineView
    from PySide6.QtWebEngineCore import QWebEnginePage, QWebEngineSettings
    from PySide6.QtWebChannel import QWebChannel
    from .native import NativeBridge, qwebchannel_js
    from .local_server import AppServer
    HAVE_WEB = True
except Exception:  # pragma: no cover
    HAVE_WEB = False


if HAVE_WEB:
    class _Page(QWebEnginePage):
        console = Signal(str, str)

        def javaScriptConsoleMessage(self, level, msg, line, src):
            lv = "error" if level == QWebEnginePage.ErrorMessageLevel else (
                "warn" if level == QWebEnginePage.WarningMessageLevel else "info")
            self.console.emit(msg, lv)


class PreviewWindow(QDialog):
    def __init__(self, parent, project, build_html, log):
        super().__init__(parent)
        self.project, self.build_html, self.log = project, build_html, log
        self.tmp = Path(tempfile.mkdtemp(prefix="guistudio_play_"))
        self.setWindowTitle("Play — " + project.settings.get("AppTitle", ""))
        self.resize(560, 960)
        v = QVBoxLayout(self)
        bar = QHBoxLayout()
        self.screen_cb = QComboBox()
        self.screen_cb.addItems([s.name for s in project.screens])
        self.dev_cb = QComboBox()
        self.dev_cb.addItems(["iPhone 16 Pro (Preview)", "Android Pixel (Preview)", "iPad (Preview)", "Windows Desktop (Preview)", "Custom Phone (Preview)"])
        self.dev_cb.currentTextChanged.connect(self._device)
        self.screen_cb.currentTextChanged.connect(lambda _: self.reload())
        rl = QPushButton("⟳ Reload"); rl.clicked.connect(self.reload)
        br = QPushButton("Open in browser"); br.clicked.connect(self._browser)
        for w in (QLabel("Start screen:"), self.screen_cb, QLabel("Device:"), self.dev_cb, rl, br):
            bar.addWidget(w)
        bar.addWidget(QLabel("F1: back to Studio"))
        bar.addStretch()
        v.addLayout(bar)
        holder = QWidget()
        hl = QHBoxLayout(holder)
        hl.setAlignment(Qt.AlignCenter)
        self.frame = QWidget()
        self.frame.setStyleSheet("background:#050506;border-radius:34px;")
        fl = QVBoxLayout(self.frame)
        fl.setContentsMargins(10, 10, 10, 10)
        if HAVE_WEB:
            self.view = QWebEngineView()
            self.page = _Page(self.view)
            self.page.console.connect(lambda m, lv: self.log("[Play] " + m, lv))
            self.view.setPage(self.page)
            self.native = NativeBridge(self)
            self.channel = QWebChannel(self.page)
            self.channel.registerObject("native", self.native)
            self.page.setWebChannel(self.channel)
            self.view.settings().setAttribute(QWebEngineSettings.WebAttribute.PlaybackRequiresUserGesture, False)
            self.view.settings().setAttribute(QWebEngineSettings.WebAttribute.FullScreenSupportEnabled, True)
            self.view.page().setAudioMuted(False)
            self.server = AppServer(self.tmp, project.settings.get("PackageId", "app"))
            self.view.loadFinished.connect(self._check_codecs)
            self.view.loadFinished.connect(self._auto_start_screen_sharing)
            self.view.setStyleSheet("border-radius:24px;")
            fl.addWidget(self.view)
        else:
            fl.addWidget(QLabel("QtWebEngine غير متوفر — سيُفتح المتصفح بدلاً منه."))
        hl.addWidget(self.frame)
        v.addWidget(holder, 1)
        self.notch = QLabel("●  ▬  ●", self.frame)
        self.notch.setAlignment(Qt.AlignCenter)
        self.notch.setStyleSheet("background:#050506;color:#050506;border-radius:10px;")
        self.notch.setFixedSize(76, 18)
        self.notch.raise_()
        self._device("iPhone 16 Pro (Preview)")
        self.reload()

    def _device(self, name):
        # Device-shaped responsive preview, not a full operating-system emulator.
        profiles = {
            "iPhone 16 Pro (Preview)": (402, 874, "ios"),
            "Android Pixel (Preview)": (412, 915, "android"),
            "iPad (Preview)": (820, 1180, "tablet"),
            "Windows Desktop (Preview)": (1280, 720, "desktop"),
            "Custom Phone (Preview)": (390, 844, "phone"),
        }
        w, h, skin = profiles.get(name, profiles["iPhone 16 Pro (Preview)"])
        k = min(1.0, 700 / h, 1080 / w)
        pad = 24 if skin != "desktop" else 8
        self.frame.setFixedSize(int(w * k) + pad, int(h * k) + pad)
        radius = {"ios": 38, "android": 28, "tablet": 28, "phone": 32, "desktop": 8}[skin]
        border = "#08090C" if skin in ("ios", "android", "phone") else "#303744"
        self.frame.setStyleSheet(f"background:{border};border:2px solid #454B57;border-radius:{radius}px;")
        if hasattr(self, "notch"):
            if skin == "ios":
                self.notch.setText("●  ▬  ●")
                self.notch.setFixedSize(76, 18)
                self.notch.setStyleSheet("background:#050506;color:#050506;border-radius:10px;")
                self.notch.show()
                self.notch.move(max(8, (self.frame.width() - self.notch.width()) // 2), 4)
            elif skin == "android":
                self.notch.setText("●")
                self.notch.setFixedSize(12, 12)
                self.notch.setStyleSheet("background:#050506;color:#050506;border-radius:6px;")
                self.notch.show()
                self.notch.move((self.frame.width() - 12) // 2, 7)
            else:
                self.notch.hide()
        self.resize(max(520, self.frame.width() + 70), min(980, self.frame.height() + 125))

    def _write(self, native=True):
        from . import export as _ex
        self.log("جارٍ تجهيز الوسائط (تحويل الصيغ غير المدعومة تلقائياً)…", "dim")
        html = self.build_html(self.project, start=self.screen_cb.currentText() or None, assets_dir=self.tmp / "assets", transcode=True)
        for w in _ex.LAST_WARNINGS:
            self.log("⚠ " + w, "warn")
        if native:
            inject = ('<script>' + qwebchannel_js() + '</script><script>(function(){if(typeof QWebChannel==="undefined"||!window.qt)return;'
                      'new QWebChannel(qt.webChannelTransport,function(ch){window.__nativeObj=ch.objects.native;window.dispatchEvent(new Event("guinative"));'
                      'const live=new Set();'
                      'function full(u){try{const x=new URL(u,location.href),h=x.hostname.toLowerCase();return (h==="tiktok.com"||h.endsWith(".tiktok.com"))&&!x.pathname.startsWith("/player/v1/")&&!x.pathname.startsWith("/static/profile-video")}catch(e){return false}}'
                      'function sync(){const seen=new Set();document.querySelectorAll(".o").forEach(el=>{const fr=el.querySelector(":scope > iframe");if(!fr)return;if(!full(fr.src)){fr.style.visibility="visible";return}const n=el.dataset.name||"";if(!n)return;const r=fr.getBoundingClientRect(),owner=(el.dataset.guiRadius||el.dataset.guiStrokeWidth)?el:(el.parentElement&&((el.parentElement.dataset.guiRadius||el.parentElement.dataset.guiStrokeWidth)?el.parentElement:el)),cs=getComputedStyle(owner),scale=r.width/Math.max(1,owner.offsetWidth||r.width);if(r.width<2||r.height<2)return;seen.add(n);fr.style.visibility="hidden";window.__nativeObj.showEmbeddedWebView(n,fr.src,r.left,r.top,r.width,r.height,(parseFloat(owner.dataset.guiRadius)||parseFloat(cs.borderTopLeftRadius)||0)*scale,(parseFloat(owner.dataset.guiStrokeWidth)||parseFloat(cs.borderTopWidth)||0)*scale,owner.dataset.guiStrokeColor||cs.borderTopColor||"transparent")});live.forEach(n=>{if(!seen.has(n)){window.__nativeObj.hideEmbeddedWebView(n);live.delete(n)}});seen.forEach(n=>live.add(n))}'
                      'window.addEventListener("resize",sync);window.addEventListener("scroll",sync,true);new MutationObserver(sync).observe(document.body,{subtree:true,attributes:true,attributeFilter:["src","style","class"]});setInterval(sync,500);setTimeout(sync,300);'
                      '})})();</script>')
            html = html.replace("</head>", inject + "</head>", 1)
        out = self.tmp / "index.html"
        out.write_text(html, encoding="utf-8")
        return out

    def reload(self):
        if HAVE_WEB:
            self._write()
            self.view.load(QUrl(self.server.url()))
            self.log(f"▶ Play: {self.screen_cb.currentText()}", "ok")
        else:
            self._browser()

    def _check_codecs(self, ok):
        """محرك المعاينة (Chromium داخل Qt) لا يحوي ترخيص H.264/AAC — ننبّه بدل ما يظهر الفيديو أسود بصمت."""
        from . import webmedia
        if webmedia.ffmpeg_exe():
            return   # الصيغ غير المدعومة تُحوَّل تلقائياً
        has_mp4 = any(str(n.props.get(k, "")).lower().endswith(ext) for n in self.project.all_nodes()
                      for k, ext in (("Video", (".mp4", ".mov", ".m4v", ".mkv", ".avi")), ("Audio", (".m4a", ".aac"))))
        if not has_mp4:
            return
        self.page.runJavaScript("document.createElement('video').canPlayType('video/mp4; codecs=\"avc1.42E01E\"')",
                                lambda r: self.log("تنبيه: محرك المعاينة الداخلي لا يشغّل MP4/H.264 أو M4A. الفيديو سيعمل في المتصفح (Open in browser) وفي APK. "
                                                   "للـ EXE استخدم WebM/MP3/OGG أو ثبّت ffmpeg ليحوّله التصدير تلقائياً.", "warn") if not r else None)

    def _auto_start_screen_sharing(self, ok):
        """يبدأ ScreenSharing تلقائيًا في Play Here دون إضافة أزرار أو نصوص للتصميم."""
        if not ok:
            return
        self.page.runJavaScript("Boolean(document.querySelector('[data-secure]'))",
                                self._start_screen_preview)

    def _start_screen_preview(self, has_sharing):
        """يعرض نسخة حية من شاشة الجهاز داخل Play Here.

        QtWebEngine لا يسمح عادةً ببدء getDisplayMedia من حدث تحميل الصفحة؛ لذلك
        تستخدم المعاينة التقاط QScreen الأصلي، بينما يبقى التصدير المستقل على
        موافقة النظام الخاصة بالمتصفح.
        """
        if not has_sharing or not HAVE_WEB:
            return
        if not hasattr(self, "_screen_timer"):
            self._screen_timer = QTimer(self)
            self._screen_timer.timeout.connect(self._push_screen_frame)
        self._screen_timer.start(50)
        self._push_screen_frame()

    def _push_screen_frame(self):
        if getattr(self, "_capturing_screen", False):
            return
        # Resolve the monitor on every frame.  Moving Play Here to another
        # display must move the source monitor with it; using the Studio parent
        # window here would leave the broadcast stuck on the old screen.
        handle = self.windowHandle()
        screen = (handle.screen() if handle and handle.screen()
                  else QApplication.primaryScreen())
        if screen is None:
            return
        self._capturing_screen = True
        try:
            # Capture the complete current monitor without hiding Play Here.
            # This keeps the window stable while following monitor changes.
            image = screen.grabWindow(0)
            geo = screen.geometry()
        finally:
            self._capturing_screen = False
        if image.isNull():
            return
        image = image.scaledToWidth(min(image.width(), 1920), Qt.SmoothTransformation)
        # QScreen.grabWindow does not include the OS cursor on all platforms.
        # Paint a clear pointer into the frame so the preview reflects mouse use.
        geo = screen.geometry()
        pos = QCursor.pos()
        sx = image.width() / max(1, geo.width())
        sy = image.height() / max(1, geo.height())
        cx, cy = (pos.x() - geo.x()) * sx, (pos.y() - geo.y()) * sy
        if 0 <= cx < image.width() and 0 <= cy < image.height():
            qp = QPainter(image)
            qp.setRenderHint(QPainter.Antialiasing, True)
            cursor = QApplication.overrideCursor() or QCursor(Qt.ArrowCursor)
            cursor_pm = cursor.pixmap()
            if not cursor_pm.isNull():
                hot = cursor.hotSpot()
                qp.drawPixmap(int(cx - hot.x() * sx), int(cy - hot.y() * sy),
                              cursor_pm.scaled(max(1, int(cursor_pm.width() * sx)),
                                               max(1, int(cursor_pm.height() * sy)),
                                               Qt.KeepAspectRatio, Qt.SmoothTransformation))
            else:
                # Fallback for platforms that do not expose the cursor pixmap.
                qp.setPen(Qt.black)
                qp.setBrush(Qt.white)
                qp.drawPolygon(QPolygonF([QPointF(cx, cy), QPointF(cx + 2, cy + 25),
                                                   QPointF(cx + 9, cy + 19), QPointF(cx + 16, cy + 31),
                                                   QPointF(cx + 21, cy + 28), QPointF(cx + 14, cy + 16),
                                                   QPointF(cx + 24, cy + 16)]))
            qp.end()
        raw = QByteArray()
        buffer = QBuffer(raw)
        buffer.open(QIODevice.WriteOnly)
        image.save(buffer, "JPG", 88)
        buffer.close()
        encoded = bytes(raw.toBase64()).decode("ascii")
        js = "window.__setNativeScreenFrame&&window.__setNativeScreenFrame('data:image/jpeg;base64,%s');" % encoded
        self.page.runJavaScript(js)

    def done(self, r=0):
        try:
            if hasattr(self, "_screen_timer"):
                self._screen_timer.stop()
        except Exception:
            pass
        try:
            native = getattr(self, "native", None)
            for view in list(getattr(native, "embedded_views", {}).values()):
                view.deleteLater()
            getattr(native, "embedded_views", {}).clear()
        except Exception:
            pass
        try:
            self.server.stop()
        except Exception:
            pass
        super().done(r)

    def keyPressEvent(self, event):
        """F1 always leaves Play Here and returns to the editor."""
        if event.key() == Qt.Key_F1:
            self.done(0)
            return
        super().keyPressEvent(event)

    def _browser(self):
        webbrowser.open(self._write(native=False).as_uri())
