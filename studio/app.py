"""النافذة الرئيسية: Ribbon + Toolbox + Design + Explorer + Properties + Output."""
import json
import os
import shutil
import sys
import tempfile
import subprocess
import time
from pathlib import Path
from PySide6.QtCore import Qt, QSize, QProcess, QTimer, QRectF
from PySide6.QtGui import QAction, QKeySequence, QIcon
from PySide6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QTabBar, QTabWidget,
                               QStackedWidget, QFrame, QToolButton, QDockWidget, QFileDialog, QMessageBox,
                               QInputDialog, QComboBox, QDialog, QFormLayout, QLineEdit, QPushButton,
                               QDialogButtonBox, QApplication, QMenu)
from . import theme
from .model import (Project, Node, build_demo_project, build_blank_project, DEVICES, GUI_OBJECTS, MODIFIERS, SCRIPTS)
from .canvas import DesignView
from .panels import Explorer, Properties, Toolbox, Output
from .editor import ScriptDocument, LanguagePicker
from .export import (build_html, write_exe_project, exe_commands, write_android_project, safe_name)
from .preview import PreviewWindow
from . import media, videoframes
from .starter_projects import template_names, create_template
from .nova_assistant import NovaAssistant
from .components import save_component, load_component

APP = "GUI Studio"
VERSION = "3.0"


class Ribbon(QWidget):
    def __init__(self):
        super().__init__()
        v = QVBoxLayout(self)
        v.setContentsMargins(0, 0, 0, 0)
        v.setSpacing(0)
        self.tabs = QTabBar()
        self.tabs.setObjectName("ribbonTabs")
        self.tabs.setExpanding(False)
        self.tabs.setDrawBase(False)
        self.stack = QStackedWidget()
        self.stack.setObjectName("ribbonBody")
        self.stack.setFixedHeight(88)
        self.tabs.currentChanged.connect(self.stack.setCurrentIndex)
        v.addWidget(self.tabs)
        v.addWidget(self.stack)

    def add_tab(self, name):
        page = QWidget()
        page.setObjectName("ribbonBody")
        row = QHBoxLayout(page)
        row.setContentsMargins(6, 4, 6, 2)
        row.setSpacing(0)
        self.stack.addWidget(page)
        self.tabs.addTab(name)
        return row

    @staticmethod
    def group(row, title, widgets):
        f = QFrame()
        f.setObjectName("group")
        v = QVBoxLayout(f)
        v.setContentsMargins(6, 0, 6, 0)
        v.setSpacing(0)
        h = QHBoxLayout()
        h.setSpacing(2)
        for w in widgets:
            h.addWidget(w)
        v.addLayout(h, 1)
        lab = QLabel(title)
        lab.setObjectName("groupLabel")
        lab.setAlignment(Qt.AlignCenter)
        v.addWidget(lab)
        row.addWidget(f)


def tool(text, glyph, slot=None, tip="", color=theme.TEXT, checkable=False, name=None):
    b = QToolButton()
    b.setText(text)
    b.setIcon(theme.glyph_icon(glyph, color, 26))
    b.setIconSize(QSize(26, 26))
    b.setToolButtonStyle(Qt.ToolButtonTextUnderIcon)
    b.setFixedSize(70, 60)
    b.setToolTip(tip or text)
    b.setCheckable(checkable)
    if name:
        b.setObjectName(name)
    if slot:
        b.clicked.connect(slot)
    return b


class GUIStudio(QMainWindow):
    def __init__(self, project=None):
        super().__init__()
        self.setWindowTitle(APP)
        self.resize(1600, 960)
        self.project = project or build_blank_project()
        self.undo, self.redo = [], []
        self._last_tag = None
        self.dirty = False
        self._procs = []
        self._preview = None
        self._capture_region = None
        self._recording = None
        self._record_node = None
        self._record_preview_window = None

        # ---------- اللوحات ----------
        self.explorer = Explorer()
        self.props = Properties()
        self.toolbox = Toolbox()
        self.output = Output()
        self.canvas = DesignView()
        self.screen_tabs = QTabBar()
        self.screen_tabs.setExpanding(False)
        self.screen_tabs.setMovable(True)
        self.screen_tabs.setStyleSheet(
            f"QTabBar::tab{{background:{theme.PANEL};padding:5px 14px;border-radius:5px;margin:4px 2px;color:{theme.MUTED}}}"
            f"QTabBar::tab:selected{{background:{theme.SEL};color:white}}")

        design = QWidget()
        dv = QVBoxLayout(design)
        dv.setContentsMargins(0, 0, 0, 0)
        dv.setSpacing(0)
        strip = QHBoxLayout()
        strip.setContentsMargins(8, 0, 8, 0)
        strip.addWidget(QLabel("Screens:"))
        strip.addWidget(self.screen_tabs)
        add_scr = QToolButton(); add_scr.setText("＋"); add_scr.setToolTip("New Screen / Choose device size")
        add_menu = QMenu(add_scr)
        for label, preset in (("Phone  •  390 × 844", "Phone"),
                              ("Computer  •  1280 × 720", "Desktop"),
                              ("iPad  •  820 × 1180", "Tablet"),
                              ("Custom size", "Custom")):
            add_menu.addAction(label, lambda checked=False, p=preset: self.new_screen(p))
        add_scr.setMenu(add_menu)
        add_scr.setPopupMode(QToolButton.InstantPopup)
        strip.addWidget(add_scr)
        strip.addStretch()
        self.zoom_lbl = QLabel("100%")
        strip.addWidget(self.zoom_lbl)
        dv.addLayout(strip)
        dv.addWidget(self.canvas, 1)

        self.docs = QTabWidget()
        self.docs.setObjectName("docs")
        self.docs.setTabsClosable(True)
        self.docs.setDocumentMode(True)
        self.docs.addTab(design, "▭  Design")
        self.docs.tabBar().setTabButton(0, QTabBar.RightSide, None)
        self.docs.tabCloseRequested.connect(self._close_tab)
        self.setCentralWidget(self.docs)

        def dock(title, widget, area, name):
            d = QDockWidget(title, self)
            d.setObjectName(name)
            d.setWidget(widget)
            d.setFeatures(QDockWidget.DockWidgetMovable | QDockWidget.DockWidgetFloatable | QDockWidget.DockWidgetClosable)
            self.addDockWidget(area, d)
            return d
        self.d_tool = dock("Toolbox", self.toolbox, Qt.LeftDockWidgetArea, "toolbox")
        self.d_exp = dock("Explorer", self.explorer, Qt.RightDockWidgetArea, "explorer")
        self.d_prop = dock("Properties", self.props, Qt.RightDockWidgetArea, "props")
        self.d_out = dock("Output", self.output, Qt.BottomDockWidgetArea, "output")
        self.nova = NovaAssistant(self.nova_context, self.nova_canvas_image)
        self.nova.planReady.connect(self.apply_nova_plan)
        self.d_nova = dock("Nova AI", self.nova, Qt.RightDockWidgetArea, "nova")
        self.splitDockWidget(self.d_exp, self.d_prop, Qt.Vertical)
        self.tabifyDockWidget(self.d_prop, self.d_nova)
        self.d_prop.raise_()
        self.resizeDocks([self.d_exp, self.d_prop], [320, 560], Qt.Vertical)
        self.resizeDocks([self.d_tool, self.d_exp], [190, 380], Qt.Horizontal)
        self.resizeDocks([self.d_out], [150], Qt.Vertical)
        self.setCorner(Qt.BottomLeftCorner, Qt.LeftDockWidgetArea)
        self.setCorner(Qt.BottomRightCorner, Qt.RightDockWidgetArea)

        self._build_ribbon()
        self.statusBar().setSizeGripEnabled(False)
        self.status_sel = QLabel("")
        self.statusBar().addPermanentWidget(self.status_sel)

        # ---------- ربط الإشارات ----------
        self.toolbox.insert.connect(self.insert)
        self.explorer.nodeSelected.connect(self.on_explorer_select)
        self.explorer.contextAction.connect(self.context_action)
        self.explorer.reparented.connect(self.reparent)
        self.props.edited.connect(self.on_prop_edit)
        self.props.openScript.connect(self.open_script)
        self.canvas.selectionChanged.connect(self.on_canvas_select)
        self.canvas.aboutToChange.connect(lambda t: self.checkpoint("canvas-" + t, always=True))
        self.canvas.changed.connect(self.on_canvas_changed)
        self.canvas.message.connect(self.on_canvas_message)
        self.canvas.filesDropped.connect(self.add_media_files)
        self.canvas.contextAction.connect(self.context_action)
        self.canvas.captureRegionSelected.connect(self._capture_region_selected)
        self.props.replaceMedia.connect(self.replace_media)
        self.props.previewMedia.connect(self.toggle_media_preview)
        if videoframes.HAVE:
            videoframes.get().changed.connect(self.canvas.update)
            videoframes.get().error.connect(lambda m: self.output.log("⚠ " + m, "warn"))
        self.screen_tabs.currentChanged.connect(self.on_screen_tab)
        self.screen_tabs.tabMoved.connect(self.on_screen_moved)
        self._shortcuts()

        self.reload_all()
        self.output.log(f"{APP} v{VERSION} — جاهز. Nova AI يعمل محليًا لتنفيذ أوامر الواجهة.", "ok")
        self.output.log("نصيحة: العجلة = تكبير • Space+سحب = تحريك • الأسهم = تحريك دقيق • Shift = ×10", "dim")

    # ================= Ribbon =================
    def _build_ribbon(self):
        self.ribbon = Ribbon()
        r = self.ribbon
        # --- File ---
        row = r.add_tab("FILE")
        r.group(row, "Project", [tool("New", "new", self.new_project, "Ctrl+N"), tool("Open", "open", self.open_project, "Ctrl+O"),
                                 tool("Save", "save", self.save_project, "Ctrl+S", theme.ACCENT),
                                 tool("Save As", "saveas", self.save_project_as)])
        templates_btn = tool("Starter Apps", "templates", tip=f"{len(template_names())} مشروع جاهز قابل للتعديل — ⚡ Working Apps تعمل فعلاً")
        templates_menu = QMenu(templates_btn)
        categories = {}
        for idx, item in enumerate(template_names()):
            category, title = item[0], item[1]
            if category not in categories:
                categories[category] = templates_menu.addMenu(category)
            action = categories[category].addAction(title)
            action.setToolTip("Editable UI starter project • external service not connected")
            action.triggered.connect(lambda checked=False, i=idx: self.load_starter_template(i))
        templates_btn.setMenu(templates_menu)
        templates_btn.setPopupMode(QToolButton.InstantPopup)
        r.group(row, "Templates", [templates_btn])
        r.group(row, "Import", [tool("Import Site", "importsite", self.open_import_dialog, "اقرأ موقع أو ملفات ويب وحوّلها لتصميم قابل للتعديل"),
                                 tool("Component", "component", self.insert_component, "إدراج Component محفوظ")])
        r.group(row, "Components", [tool("Save Component", "saveas", self.save_component, "حفظ العنصر المحدد كقالب قابل لإعادة الاستخدام")])
        r.group(row, "Settings", [tool("App Settings", "settings", self.app_settings, "اسم التطبيق والـ Package ID")])
        row.addStretch()
        # --- Home ---
        row = r.add_tab("HOME")
        r.group(row, "History", [tool("Undo", "undo", self.do_undo, "Ctrl+Z"), tool("Redo", "redo", self.do_redo, "Ctrl+Y")])
        r.group(row, "Insert", [tool("Frame", "frame", lambda: self.insert("Frame"), color=theme.ICON_COLORS["Frame"]),
                                tool("Text", "text", lambda: self.insert("TextLabel"), color=theme.ICON_COLORS["TextLabel"]),
                                tool("Button", "button", lambda: self.insert("TextButton"), color=theme.ICON_COLORS["TextButton"]),
                                tool("TextBox", "textbox", lambda: self.insert("TextBox"), color=theme.ICON_COLORS["TextBox"]),
                                tool("Image", "image", lambda: self.insert("ImageLabel"), color=theme.ICON_COLORS["ImageLabel"]),
                                tool("Video", "video", lambda: self.insert("VideoFrame"), "أضف فيديو يُعرض داخل الإطار"),
                                tool("Sound", "audio", lambda: self.insert("AudioPlayer"), "أضف صوت — غير مرئي في التطبيق، يشتغل تلقائياً أو بزر/سكربت"),
                                tool("Web", "browser", lambda: self.insert("WebView"), "إطار متصفح (WebView)")])
        all_tools = tool("All GUI", "allgui", tip="Insert any GUI object, modifier or script")
        insert_menu = QMenu(all_tools)
        for cls in GUI_OBJECTS + MODIFIERS + SCRIPTS:
            shown = "Script Host" if cls == "LocalScript" else cls
            insert_menu.addAction(shown, lambda checked=False, c=cls: self.insert(c))
        all_tools.setMenu(insert_menu)
        all_tools.setPopupMode(QToolButton.InstantPopup)
        r.group(row, "Everything", [all_tools])
        r.group(row, "Nova AI", [tool("Assistant", "sparkles", self._show_nova,
                                      "مساعد يبني الأحداث والتخطيطات من وصفك باللغة الطبيعية", theme.ACCENT)])
        r.group(row, "Modifiers", [tool("Corner", "corner", lambda: self.insert("UICorner"), color="#FDBA74"),
                                   tool("Stroke", "stroke", lambda: self.insert("UIStroke"), color="#FDBA74"),
                                   tool("Gradient", "gradient", lambda: self.insert("UIGradient"), color="#FDBA74"),
                                   tool("List", "list", lambda: self.insert("UIListLayout"), color="#FDBA74")])
        r.group(row, "Edit", [tool("Duplicate", "duplicate", self.duplicate, "Ctrl+D"), tool("Delete", "delete", self.delete, "Del", theme.BAD),
                              tool("Up", "up", lambda: self.move_sel(-1), "Move Up"), tool("Down", "down", lambda: self.move_sel(1), "Move Down")])
        snap = tool("Snap", "snap", self._snap_toggle, "Grid snapping", checkable=True)
        snap.setChecked(True)
        self.snap_btn = snap
        self.grid_cb = QComboBox()
        self.grid_cb.addItems(["1", "2", "4", "8", "10", "16"])
        self.grid_cb.setCurrentText("8")
        self.grid_cb.currentTextChanged.connect(lambda t: self._set_grid(int(t)))
        self.grid_cb.setFixedWidth(52)
        w = QWidget(); wl = QVBoxLayout(w); wl.setContentsMargins(0, 8, 0, 0); wl.addWidget(self.grid_cb); wl.addStretch()
        r.group(row, "Snap", [snap, w])
        row.addStretch()
        # --- View ---
        row = r.add_tab("VIEW")
        views = []
        for d, g in ((self.d_tool, "panel_toolbox"), (self.d_exp, "panel_explorer"), (self.d_prop, "panel_props"), (self.d_out, "panel_output")):
            b = tool(d.windowTitle(), g, checkable=True)
            b.setChecked(True)
            b.toggled.connect(d.setVisible)
            d.visibilityChanged.connect(b.setChecked)
            views.append(b)
        r.group(row, "Panels", views)
        r.group(row, "Zoom", [tool("Zoom In", "zoom_in", lambda: self.canvas.set_zoom(self.canvas.zoom * 1.25)),
                              tool("Zoom Out", "zoom_out", lambda: self.canvas.set_zoom(self.canvas.zoom / 1.25)),
                              tool("Fit", "fit", lambda: self.canvas.fit(True)), tool("100%", "zoom100", lambda: self.canvas.set_zoom(1.0))])
        g = tool("Grid", "grid", self._grid_toggle, "إظهار الشبكة", checkable=True)
        g.setChecked(True)
        r.group(row, "Display", [g, tool("Clear Output", "clear", self.output.clear)])
        row.addStretch()
        # --- Test ---
        row = r.add_tab("TEST")
        r.group(row, "Play", [tool("Device Preview", "play", self.play, "Interactive iPhone, Android, iPad and Windows layout preview", theme.GOOD, name="playBtn"),
                              tool("Play Here", "playhere", lambda: self.play(True), "تشغيل من الشاشة الحالية", theme.GOOD)])
        self.capture_btn = tool("Screenshot", "screenshot", self.start_screenshot,
                                "اكتب اسم الـFrame ليتم تصويره بالحجم الكامل وبدقة 4x", theme.ACCENT,
                                name="captureScreenshotBtn")
        self.record_btn = tool("Record clip", "video", self.start_recording,
                               "يفتح Play Here ويسجل كل ما يظهر حتى إغلاقه", theme.BAD,
                               name="recordClipBtn")
        r.group(row, "Capture", [self.capture_btn, self.record_btn])
        r.group(row, "Screens", [tool("New Screen", "screen_new", self.new_screen), tool("Delete Screen", "screen_del", self.delete_screen, color=theme.BAD)])
        row.addStretch()
        # --- Export ---
        row = r.add_tab("EXPORT")
        r.group(row, "Web", [tool("HTML", "html", self.export_html, "ملف HTML مستقل")])
        r.group(row, "Windows", [tool("Build EXE", "exe", self.export_exe, "تطبيق EXE مستقل من تصميمك", theme.ACCENT)])
        r.group(row, "Android", [tool("APK Project", "apk", self.export_android, "مشروع Capacitor جاهز + GitHub Actions", theme.GOOD),
                                 tool("Screenshot", "screenshot", self.export_png, "صورة PNG للشاشة الحالية")])
        row.addStretch()
        r.tabs.setCurrentIndex(1)
        dock = QDockWidget(self)
        dock.setTitleBarWidget(QWidget())
        dock.setWidget(r)
        dock.setFeatures(QDockWidget.NoDockWidgetFeatures)
        dock.setObjectName("ribbon")
        self.addDockWidget(Qt.TopDockWidgetArea, dock)
        self._ribbon_dock = dock

    def _shortcuts(self):
        def act(seq, fn):
            a = QAction(self); a.setShortcut(QKeySequence(seq)); a.triggered.connect(fn); self.addAction(a)
        act("Ctrl+Z", self.do_undo); act("Ctrl+Y", self.do_redo); act("Ctrl+Shift+Z", self.do_redo)
        act("Ctrl+S", self.save_project); act("Ctrl+Shift+S", self.save_project_as)
        act("Ctrl+O", self.open_project); act("Ctrl+N", self.new_project)
        act("Ctrl+D", self.duplicate); act("Delete", self.delete); act("F2", self.rename)
        act("F5", self.play)
        act("F1", self.stop_play)
        # Scoped to the canvas so text editors retain their native clipboard shortcuts.
        for seq, fn in (("Ctrl+C", self.copy_node), ("Ctrl+X", self.cut_node), ("Ctrl+V", self.paste_node)):
            a = QAction(self.canvas); a.setShortcut(QKeySequence(seq)); a.setShortcutContext(Qt.WidgetShortcut)
            a.triggered.connect(fn); self.canvas.addAction(a)

    # ================= الحالة / التراجع =================
    def _snapshot(self):
        return json.dumps(self.project.to_dict(), ensure_ascii=False)

    def _path_of(self, n):
        path = []
        while n and n.parent:
            path.append(n.parent.children.index(n))
            n = n.parent
        idx = self.project.screens.index(n) if n in self.project.screens else 0
        return idx, list(reversed(path))

    def _node_at(self, loc):
        idx, path = loc
        n = self.project.screens[min(idx, len(self.project.screens) - 1)]
        for i in path:
            if i < len(n.children):
                n = n.children[i]
        return n

    def checkpoint(self, tag=None, always=False):
        if not always and tag is not None and tag == self._last_tag:
            return
        self._last_tag = tag
        self.undo.append((self._snapshot(), self._path_of(self.selected_node())))
        del self.undo[:-80]
        self.redo.clear()
        self.mark_dirty()

    def break_tag(self):
        self._last_tag = None

    def _restore(self, snap, loc):
        path, settings = self.project.path, None
        self.project = Project.from_dict(json.loads(snap))
        self.project.path = path
        for i in range(self.docs.count() - 1, 0, -1):
            self.docs.removeTab(i)
        self.reload_all(select=self._node_at(loc))
        self.mark_dirty()

    def do_undo(self):
        if not self.undo:
            return
        self.redo.append((self._snapshot(), self._path_of(self.selected_node())))
        snap, loc = self.undo.pop()
        self.break_tag()
        self._restore(snap, loc)
        self.statusBar().showMessage("Undo", 1500)

    def do_redo(self):
        if not self.redo:
            return
        self.undo.append((self._snapshot(), self._path_of(self.selected_node())))
        snap, loc = self.redo.pop()
        self.break_tag()
        self._restore(snap, loc)
        self.statusBar().showMessage("Redo", 1500)

    def mark_dirty(self, d=True):
        self.dirty = d
        name = Path(self.project.path).name if self.project.path else "Untitled"
        self.setWindowTitle(f"{APP} — {name}{' *' if d else ''}")

    # ================= اختيار / تحميل =================
    def selected_node(self):
        return self.canvas.selected or self.canvas.screen_node

    def reload_all(self, select=None):
        self.explorer.load(self.project, keep=select)
        self.screen_tabs.blockSignals(True)
        while self.screen_tabs.count():
            self.screen_tabs.removeTab(0)
        for s in self.project.screens:
            self.screen_tabs.addTab(s.name)
        self.screen_tabs.blockSignals(False)
        scr = select.screen() if select else self.project.screens[0]
        if scr not in self.project.screens:
            scr = self.project.screens[0]
        self.screen_tabs.setCurrentIndex(self.project.screens.index(scr))
        self.canvas.set_screen(scr)
        self.canvas._user_zoomed = False
        sel = select or scr
        self.canvas.select(sel, emit=False)
        self.explorer.select_node(sel)
        self.props.show_node(sel, self.project)
        self._update_status()

    def on_screen_tab(self, i):
        if 0 <= i < len(self.project.screens):
            s = self.project.screens[i]
            if self.canvas.screen_node is not s:
                self.canvas.set_screen(s)
                self.canvas.select(s)
                self.break_tag()

    def on_screen_moved(self, a, b):
        self.checkpoint(always=True)
        s = self.project.screens
        s[a], s[b] = s[b], s[a]
        self.explorer.load(self.project)

    def on_explorer_select(self, node):
        self.break_tag()
        if not node:
            return
        scr = node.screen()
        if scr is not self.canvas.screen_node and scr in self.project.screens:
            self.screen_tabs.blockSignals(True)
            self.screen_tabs.setCurrentIndex(self.project.screens.index(scr))
            self.screen_tabs.blockSignals(False)
            self.canvas.set_screen(scr)
        self.canvas.select(node, emit=False)
        self.props.show_node(node, self.project)
        self._update_status()

    def on_canvas_select(self, node):
        self.break_tag()
        self.explorer.select_node(node)
        self.props.show_node(node, self.project)
        self._update_status()

    def on_canvas_changed(self):
        self.mark_dirty()
        self._update_status()

    def on_canvas_message(self, m):
        if m in ("upload-image", "upload-video", "upload-audio"):
            n = self.canvas.selected
            if not n:
                return
            if n.cls in media.MEDIA_CLASSES or n.cls == "AudioPlayer":
                self.replace_media(n)
                return
            if m == "upload-image":
                path, _ = QFileDialog.getOpenFileName(self, "Choose image", "", "Images (*.png *.jpg *.jpeg *.webp *.bmp *.gif *.svg)")
                key = "Image"
            else:
                path, _ = QFileDialog.getOpenFileName(self, "Choose video", "", "Videos (*.mp4 *.webm *.ogg *.mov *.m4v)")
                key = "Video"
            if path:
                self.checkpoint(always=True)
                n.props[key] = path
                if key == "Video":
                    n.props["Playing"] = True
                if n.cls == "TextButton" and key == "Image":
                    n.props["BackgroundTransparency"] = 1.0
                    n.props["Text"] = ""
                self.canvas.update()
                self.props.show_node(n, self.project)
                self.mark_dirty()
            return
        if m == "edit-text":
            n = self.canvas.selected
            t, ok = QInputDialog.getText(self, "Text", "Text:", text=str(n.props.get("Text", "")))
            if ok:
                self.checkpoint(always=True)
                n.props["Text"] = t
                self.canvas.update()
                self.props.show_node(n, self.project)
        else:
            self.statusBar().showMessage(m, 4000)

    def _update_status(self):
        n = self.canvas.selected
        self.zoom_lbl.setText(f"{int(self.canvas.zoom * 100)}%")
        if n and n._rect is not None and n.cls in GUI_OBJECTS:
            r = n._rect
            self.status_sel.setText(f"{n.name}  •  x:{int(r.x())} y:{int(r.y())}  •  {int(r.width())}×{int(r.height())}")
        else:
            self.status_sel.setText(n.name if n else "")

    def save_component(self):
        n = self.canvas.selected
        if not n or n.cls == "ScreenGui":
            self.statusBar().showMessage("حدد عنصرًا أو Frame لحفظه كـ Component", 2500)
            return
        path, _ = QFileDialog.getSaveFileName(self, "Save Component", f"{n.name}.guicomp", "GUI Component (*.guicomp)")
        if path:
            try:
                save_component(n, path)
                self.output.log(f"Component saved: {path}", "ok")
            except Exception as exc:
                QMessageBox.warning(self, APP, str(exc))

    def insert_component(self):
        path, _ = QFileDialog.getOpenFileName(self, "Insert Component", "", "GUI Component (*.guicomp)")
        if not path:
            return
        try:
            node = load_component(path)
            parent = self.selected_node()
            while parent and not parent.can_contain(node.cls):
                parent = parent.parent
            parent = parent or self.canvas.screen_node
            if not parent or not parent.can_contain(node.cls):
                raise ValueError("حدد Frame أو Screen مناسبًا لإدراج Component")
            self.checkpoint(always=True)
            parent.add(node)
            self._unique_subtree(node)
            self.reload_all(select=node)
            self.output.log(f"Component inserted: {node.name}", "ok")
        except Exception as exc:
            QMessageBox.warning(self, APP, str(exc))

    def _show_nova(self):
        self.d_nova.show()
        self.d_nova.raise_()
        self.nova.input.setFocus()

    def nova_context(self):
        """Compact project snapshot supplied to Nova without embedding media bytes."""
        selected = self.selected_node()
        return {"app": APP, "settings": self.project.settings,
                "selection": selected.name if selected else None,
                "screens": [s.to_dict() for s in self.project.screens]}

    def nova_canvas_image(self):
        return self.canvas.grab()

    def apply_nova_plan(self, actions):
        """Execute only known editor tools; every mutation is undo-safe."""
        changed = False
        for item in actions or []:
            tool_name, args = item.get("tool"), item.get("args") or {}
            if tool_name == "set_action":
                src = self.project.find(str(args.get("source", "")))
                target = self.project.find(str(args.get("value", "")))
                if not src or not target:
                    self.nova.append("Nova", "لم أجد عنصر المصدر أو الهدف في المشروع الحالي.")
                    continue
                if not changed: self.checkpoint(always=True); changed = True
                src.props["Action"] = str(args.get("action", "Toggle visibility")); src.props["ActionValue"] = target.name
            elif tool_name == "set_property":
                node = self.project.find(str(args.get("target", ""))); key = str(args.get("property", ""))
                if not node or not key or key.startswith("_"): continue
                if not changed: self.checkpoint(always=True); changed = True
                node.props[key] = args.get("value")
            elif tool_name == "add_layout":
                parent = self.selected_node() if args.get("parent") == "selection" else self.project.find(str(args.get("parent", "")))
                if parent:
                    if not changed: self.checkpoint(always=True); changed = True
                    layout = parent.modifier("UIListLayout") or self.project.new_node("UIListLayout")
                    if layout.parent is None: parent.add(layout)
                    layout.props["FillDirection"] = str(args.get("mode", "Vertical")); layout.props["Padding"] = float(args.get("gap", 8))
            elif tool_name == "create_node":
                cls = str(args.get("class", "Frame")); parent = self.selected_node() if args.get("parent") == "selection" else self.canvas.screen_node
                if parent and cls in GUI_OBJECTS and parent.can_contain(cls):
                    if not changed: self.checkpoint(always=True); changed = True
                    node = self.project.new_node(cls); node.name = self.project.unique_name(str(args.get("name", node.name))); parent.add(node)
            elif tool_name == "delete_node":
                node = self.selected_node() if args.get("target") == "selection" else self.project.find(str(args.get("target", "")))
                if node and node.cls != "ScreenGui":
                    if not changed: self.checkpoint(always=True); changed = True
                    node.detach()
            elif tool_name == "set_script":
                source = str(args.get("source", ""))
                if not source.strip():
                    self.nova.append("Nova", "خطة السكربت فارغة، لذلك لم أنفذها.")
                    continue
                target = self.project.find(str(args.get("target", ""))) if args.get("target") else self.selected_node()
                if not target:
                    self.nova.append("Nova", "لم أجد العنصر الذي سيحمل Script Host.")
                    continue
                script = next((c for c in target.children if c.cls == "LocalScript"), None)
                if not script:
                    if not target.can_contain("LocalScript"):
                        self.nova.append("Nova", f"العنصر {target.name} لا يقبل Script Host.")
                        continue
                    if not changed: self.checkpoint(always=True); changed = True
                    script = self.project.new_node("LocalScript")
                    script.name = self.project.unique_name(f"{target.name} Script")
                    target.add(script)
                else:
                    if not changed: self.checkpoint(always=True); changed = True
                script.props["Language"] = "JavaScript"
                script.props["Source"] = source
                script.props["Enabled"] = bool(args.get("enabled", True))
        if changed:
            self.reload_all(select=self.selected_node()); self.output.log(f"Nova نفّذ {len(actions)} إجراء/إجراءات مع إمكانية التراجع.", "ok")

    def apply_nova_command(self, text):
        """Apply safe, deterministic Nova commands to the current project.

        The local command layer deliberately handles common editor operations
        without sending project data to a remote provider.
        """
        import re
        low = text.lower()
        src_name, target_name = NovaAssistant._names(text)
        if src_name and target_name and any(k in low for k in ("يغلق", "يفتح", "يبدل", "يظهر", "يخفي", "toggle", "open", "close", "show", "hide")):
            src = self.project.find(src_name)
            target = self.project.find(target_name)
            if not src:
                self.nova.append("Nova", f"لم أجد العنصر المصدر: {src_name}")
                return
            if not target:
                self.nova.append("Nova", f"لم أجد العنصر المستهدف: {target_name}")
                return
            self.checkpoint(always=True)
            src.props["Action"] = "Toggle visibility"
            src.props["ActionValue"] = target.name
            if src.cls not in ("TextButton", "ImageButton"):
                src.props["Text"] = src.props.get("Text", "") or "تنفيذ"
            self.reload_all(select=src)
            self.output.log(f"Nova: {src.name} → Toggle visibility → {target.name}", "ok")
            self.nova.append("Nova", f"تم الربط: عند الضغط على {src.name} سيتم فتح/إغلاق {target.name}. يمكنك التراجع بـ Ctrl+Z.")
            return
        if any(k in low for k in ("أضف زر", "انشئ زر", "أنشئ زر", "add button", "create button")):
            m = re.search(r"(?:زر|button)\s*(?:باسم|اسمه|name)?\s*[\"“]?([^\"”،,؛;\s]+)", text, re.I)
            name = m.group(1) if m else None
            self.insert("TextButton")
            n = self.selected_node()
            if name and n:
                self.checkpoint(always=True)
                n.name = self.project.unique_name(name)
                n.props["Text"] = name
                self.reload_all(select=n)
            self.nova.append("Nova", f"تم إنشاء الزر {n.name if n else ''}.")
            return
        if any(k in low for k in ("رتب", "رتّب", "عمودي", "vertical", "auto layout", "تخطيط تلقائي")):
            parent = self.selected_node()
            if parent and parent.cls not in ("Frame", "ScrollingFrame", "CanvasGroup", "ScreenGui", "PreviewScreen"):
                parent = parent.parent or self.canvas.screen_node
            if not parent:
                self.nova.append("Nova", "حدد Frame أو Screen أولًا.")
                return
            self.checkpoint(always=True)
            layout = parent.modifier("UIListLayout")
            if not layout:
                layout = self.project.new_node("UIListLayout")
                parent.add(layout)
            layout.props["FillDirection"] = "Vertical"
            layout.props["Padding"] = 8
            self.reload_all(select=parent)
            self.nova.append("Nova", f"تم تفعيل Auto Layout العمودي داخل {parent.name}.")
            return
        self.nova.append("Nova", "لم أستطع تنفيذ هذا الطلب محليًا. جرّب: زر X يبدل ظهور Frame SS، أو رتّب العناصر عموديًا.")

    # ================= تعديل الخصائص =================
    def on_prop_edit(self, node, key):
        if not key.startswith("!"):
            self.checkpoint(f"{node.uid}:{key}")
            return
        key = key[1:]
        if node.cls == "ScreenGui" and key == "DisplaySize":
            v = node.props["DisplaySize"]
            if v != "Custom":
                node.props["Width"], node.props["Height"] = DEVICES[v]
            self.props.show_node(node, self.project)
            self.canvas.fit()
        if node.cls == "ScreenGui" and key in ("Width", "Height"):
            node.props["DisplaySize"] = "Custom"
        if key == "Name":
            self.explorer.load(self.project, keep=node)
            if node.cls == "ScreenGui":
                self.screen_tabs.setTabText(self.project.screens.index(node), node.name)
        self.canvas.update()
        self.mark_dirty()
        self._update_status()

    # ================= إدراج / حذف =================
    def insert(self, cls):
        if cls in media.MEDIA_CLASSES or cls == "AudioPlayer":
            path = self._pick_media(cls)
            if path:
                self._create_media(cls, path)
            return
        script_language = None
        if cls == "LocalScript":
            picker = LanguagePicker(self)
            if picker.exec() != QDialog.DialogCode.Accepted or not picker.selected_language:
                return
            script_language = picker.selected_language
        sel = self.selected_node()
        parent = sel
        while parent and not parent.can_contain(cls):
            parent = parent.parent
        parent = parent or self.canvas.screen_node
        if cls in MODIFIERS and parent.modifier(cls):
            self.statusBar().showMessage(f"{parent.name} يحتوي {cls} بالفعل", 3000)
            self.canvas.select(parent.modifier(cls))
            return
        self.checkpoint(always=True)
        node = self.project.new_node(cls)
        if cls == "LocalScript" and script_language:
            node.name = self.project.unique_name(f"{script_language} Script")
            node.props["Language"] = script_language
            if script_language != "JavaScript":
                node.props["Source"] = f"// {script_language} source\n// Note: this editor stores source; only JavaScript currently runs in exported HTML.\n"
        if cls in GUI_OBJECTS:
            if parent.cls == "ScrollingFrame":
                # Append in unscrolled content coordinates, then reveal the inserted child.
                scroll_y = float(getattr(parent, "_scroll_y", 0.0))
                content_bottom = max((child._rect.bottom() + scroll_y - parent._rect.y()
                                      for child in parent.gui_children() if child._rect is not None), default=12.0)
                y = max(20.0, content_bottom + 12.0)
                node.props["Position"] = [0, 20, 0, y]
            else:
                k = len(parent.children) % 8
                node.props["Position"] = [0, 30 + k * 18, 0, 30 + k * 18]
        parent.add(node)
        if parent.cls == "ScrollingFrame" and cls in GUI_OBJECTS:
            from .render import layout_screen
            layout_screen(parent.screen())
            target_bottom = node.props["Position"][3] + node.props["Size"][3] + float(node.props["Size"][2]) * parent._rect.height()
            parent._scroll_y = max(0.0, min(parent._content_h - parent._rect.height(), target_bottom - parent._rect.height()))
            layout_screen(parent.screen())
        self.explorer.load(self.project, keep=node)
        self.canvas.select(node)
        self.canvas.update()
        self.mark_dirty()
        self.output.log(f"+ {cls} → {parent.name}", "dim")
        if cls in SCRIPTS:
            self.open_script(node)

    # ================= الوسائط (صور / فيديو) =================
    def _pick_media(self, cls):
        if cls == "AudioPlayer":
            path, _ = QFileDialog.getOpenFileName(self, "Choose audio  •  اختر ملف صوت (أي مدة)", "", media.AUDIO_FILTER)
        elif cls == "VideoFrame":
            path, _ = QFileDialog.getOpenFileName(self, "Choose video  •  اختر فيديو", "", media.VIDEO_FILTER)
        else:
            path, _ = QFileDialog.getOpenFileName(self, "Choose image  •  اختر صورة", "", media.IMAGE_FILTER)
        return path

    def _media_parent(self, cls):
        sel = self.selected_node()
        parent = sel
        while parent and not parent.can_contain(cls):
            parent = parent.parent
        return parent or self.canvas.screen_node

    def _create_media(self, cls, path, at=None, parent=None):
        """ينشئ عنصر وسائط مباشرة (بدون إطار ولا نص) بمقاس ذكي ومتمركز، أو في نقطة الإفلات."""
        kind = media.media_kind(path)
        if kind is None:
            QMessageBox.warning(self, APP, "نوع الملف غير مدعوم.")
            return None
        cls = {"video": "VideoFrame", "audio": "AudioPlayer", "image": cls if cls in ("ImageLabel", "ImageButton") else "ImageLabel"}[kind]
        parent = parent or self._media_parent(cls)
        pr = parent._rect
        cw, ch = (pr.width(), pr.height()) if pr is not None else (1280, 720)
        size, dur, has_audio = (None, 0.0, True)
        if kind in ("video", "audio"):
            info = media.probe_full(path)
            size, dur, has_audio = info["size"], info["dur"], info["audio"]
        if kind == "audio":
            nat, (w, h) = (0, 0), (230, 40)
        elif kind == "video":
            nat = size or (1280, 720)
            w, h = media.fit_inside(nat[0], nat[1], cw * 0.6, ch * 0.6)
        else:
            nat, (w, h) = media.initial_size(path, cw, ch, kind)
        self.checkpoint(always=True)
        node = self.project.new_node(cls)
        key = {"VideoFrame": "Video", "AudioPlayer": "Audio"}.get(cls, "Image")
        node.props[key] = path
        node.props["NaturalDuration"] = round(dur, 2)
        if cls == "VideoFrame":
            node.props["HasAudio"] = bool(has_audio)
        if cls == "AudioPlayer":
            node.props["Title"] = os.path.splitext(os.path.basename(path))[0]
        else:
            node.props.update(NaturalW=nat[0], NaturalH=nat[1], BackgroundTransparency=1.0, ScaleType="Crop")
        node.props["Size"] = [0, w, 0, h]
        node.props["AnchorPoint"] = [0.5, 0.5]
        if at is not None:
            node.props["Position"] = [0, round(at.x() - (pr.x() if pr is not None else 0)), 0, round(at.y() - (pr.y() if pr is not None else 0))]
        else:
            node.props["Position"] = [0.5, 0, 0.5, 0]
        parent.add(node)
        self.explorer.load(self.project, keep=node)
        self.canvas.select(node)
        self.canvas.update()
        self.mark_dirty()
        self.output.log(f"+ {cls}: {os.path.basename(path)}" + (f" — {nat[0]}×{nat[1]} → {w}×{h}" if nat[0] else "") + (f" • {media.fmt_time(dur)}" if dur else "") + ("  — صوت غير مرئي في التطبيق (يظهر هنا كعلامة فقط)" if cls == "AudioPlayer" else ""), "ok")
        return node

    def toggle_media_preview(self, node):
        key = {"VideoFrame": "Video", "AudioPlayer": "Audio"}.get(node.cls)
        path = str(node.props.get(key, "")) if key else ""
        if not path or not os.path.isfile(path):
            self.statusBar().showMessage("اختر ملفاً أولاً", 3000)
            return
        if not videoframes.HAVE:
            self.output.log("QtMultimedia غير متوفر — استخدم Play للمعاينة.", "warn")
            return
        vol = 0.0 if node.props.get("Muted") else node.props.get("Volume", 1.0)
        pl = videoframes.get().toggle(path, node.props.get("StartTime", 0), node.props.get("EndTime", 0),
                                      vol, node.props.get("Looped", False))
        self.output.log(("▶ معاينة: " if pl else "⏸ توقف: ") + os.path.basename(path), "dim")
        self.canvas.update()

    def add_media_files(self, paths, at):
        for i, path in enumerate(paths):
            from PySide6.QtCore import QPointF
            self._create_media({"video": "VideoFrame", "audio": "AudioPlayer"}.get(media.media_kind(path), "ImageLabel"), path,
                               at=QPointF(at.x() + i * 24, at.y() + i * 24), parent=self.canvas.screen_node)

    def replace_media(self, node):
        if not node:
            return
        path = self._pick_media(node.cls)
        if not path:
            return
        kind = media.media_kind(path)
        want = {"VideoFrame": "video", "AudioPlayer": "audio"}.get(node.cls, "image")
        if kind != want:
            QMessageBox.information(self, APP, "نوع الملف لا يطابق العنصر. احذف العنصر وأدرج النوع المناسب.")
            return
        self.checkpoint(always=True)
        key = {"VideoFrame": "Video", "AudioPlayer": "Audio"}.get(node.cls, "Image")
        videoframes.get().refresh(str(node.props.get(key, "")))
        node.props[key] = path
        if node.cls == "AudioPlayer":
            node.props["NaturalDuration"] = round(media.probe_media(path)[1], 2)
            node.props["Title"] = os.path.splitext(os.path.basename(path))[0]
        else:
            info = media.probe_full(path) if kind == "video" else {"size": media.natural_size(path, kind), "dur": 0.0, "audio": False}
            size, dur = info["size"], info["dur"]
            nat = size or (node.props.get("NaturalW", 1280), node.props.get("NaturalH", 720))
            node.props.update(NaturalW=nat[0], NaturalH=nat[1], NaturalDuration=round(dur, 2))
            if kind == "video":
                node.props["HasAudio"] = bool(info["audio"])
        self.canvas.update()
        self.props.show_node(node, self.project)
        self.mark_dirty()

    def delete(self):
        n = self.canvas.selected
        if not n:
            return
        if n.cls == "ScreenGui":
            return self.delete_screen()
        self.checkpoint(always=True)
        parent = n.parent
        n.detach()
        self.explorer.load(self.project, keep=parent)
        self.canvas.select(parent)
        self.mark_dirty()

    def duplicate(self):
        n = self.canvas.selected
        if not n or n.cls == "ScreenGui":
            return
        self.checkpoint(always=True)
        c = n.clone()
        self.project.ensure_unique_subtree(c) if False else None
        n.parent.add(c, n.parent.children.index(n) + 1)
        self._unique_subtree(c)
        if c.cls in GUI_OBJECTS:
            c.props["Position"][1] += 16
            c.props["Position"][3] += 16
        self.explorer.load(self.project, keep=c)
        self.canvas.select(c)
        self.mark_dirty()

    def copy_node(self):
        n = self.canvas.selected
        if n and n.cls != "ScreenGui":
            self._node_clipboard = n.to_dict()
            self.statusBar().showMessage(f"Copied {n.name}", 1500)

    def cut_node(self):
        n = self.canvas.selected
        if n and n.cls != "ScreenGui":
            self.copy_node()
            self.delete()

    def paste_node(self):
        data = getattr(self, "_node_clipboard", None)
        if not data:
            return
        from .model import Node
        parent = self.canvas.selected
        template = Node.from_dict(data)
        if not parent or not parent.can_contain(template.cls):
            parent = parent.parent if parent and parent.parent else self.canvas.screen_node
        if not parent or not parent.can_contain(template.cls):
            self.statusBar().showMessage("اختر حاوية مناسبة للصق العنصر", 2500)
            return
        self.checkpoint(always=True)
        parent.add(template)
        self._unique_subtree(template)
        if template.cls in GUI_OBJECTS:
            template.props["Position"][1] += 16
            template.props["Position"][3] += 16
        self.reload_all(select=template)
        self.mark_dirty()

    def _unique_subtree(self, node):
        inside = set(id(x) for x in node.walk())
        seen = {x.name for x in self.project.all_nodes() if id(x) not in inside}
        for x in node.walk():
            if x.cls in MODIFIERS:
                continue
            base, i, name = x.name.rstrip("0123456789") or x.name, 1, x.name
            while name in seen:
                name = f"{base}{i}"; i += 1
            x.name = name
            seen.add(name)

    def rename(self):
        n = self.canvas.selected
        if not n:
            return
        t, ok = QInputDialog.getText(self, "Rename", "Name:", text=n.name)
        if ok and t and t != n.name:
            self.checkpoint(always=True)
            n.name = t
            self.explorer.load(self.project, keep=n)
            self.props.show_node(n, self.project)
            if n.cls == "ScreenGui":
                self.screen_tabs.setTabText(self.project.screens.index(n), t)

    def move_sel(self, d):
        n = self.canvas.selected
        if not n or not n.parent:
            return
        sib = n.parent.children
        i = sib.index(n)
        j = i + d
        if 0 <= j < len(sib):
            self.checkpoint(always=True)
            sib[i], sib[j] = sib[j], sib[i]
            self.explorer.load(self.project, keep=n)
            self.canvas.update()

    def reparent(self, src, parent, idx):
        self.checkpoint(always=True)
        if src.parent is parent and parent.children.index(src) < idx:
            idx -= 1
        src.detach()
        parent.add(src, idx)
        if src.cls in GUI_OBJECTS and parent.cls != "ScreenGui":
            pass
        self.explorer.load(self.project, keep=src)
        self.canvas.set_screen(self.canvas.screen_node) if src.screen() is not self.canvas.screen_node else None
        self.canvas.select(src)
        self.mark_dirty()

    def context_action(self, key, node):
        self.canvas.select(node)
        {"undo": self.do_undo, "redo": self.do_redo, "save": self.save_project,
         "rename": self.rename, "dup": self.duplicate, "del": self.delete,
         "copy": self.copy_node, "cut": self.cut_node, "paste": self.paste_node,
         "up": lambda: self.move_sel(-1), "down": lambda: self.move_sel(1),
         "script": lambda: self.open_script(node)}[key]()

    # ================= الشاشات =================
    def new_screen(self, preset="Custom"):
        self.checkpoint(always=True)
        s = Node("ScreenGui", self.project.unique_name("Screen"))
        if preset in DEVICES:
            s.props["DisplaySize"] = preset
            s.props["Width"], s.props["Height"] = DEVICES[preset]
        self.project.screens.append(s)
        self.reload_all(select=s)
        self.mark_dirty()

    def delete_screen(self):
        scr = self.canvas.screen_node
        if len(self.project.screens) <= 1:
            QMessageBox.information(self, APP, "لا يمكن حذف الشاشة الوحيدة في المشروع.")
            return
        if QMessageBox.question(self, "Delete Screen", f"حذف الشاشة «{scr.name}» بكل ما فيها؟") != QMessageBox.Yes:
            return
        self.checkpoint(always=True)
        self.project.screens.remove(scr)
        self.reload_all()
        self.mark_dirty()

    # ================= السكربت =================
    def open_script(self, node):
        for i in range(1, self.docs.count()):
            if getattr(self.docs.widget(i), "node", None) is node:
                self.docs.setCurrentIndex(i)
                return
        ed = ScriptDocument(node)
        ed.code.textChanged.connect(lambda: (self.checkpoint(f"src{node.uid}"), node.props.__setitem__("Source", ed.code.toPlainText())))
        ed.languageChanged.connect(lambda lang: self._script_language_changed(node, ed, lang))
        i = self.docs.addTab(ed, f"≫  {node.name}")
        self.docs.setCurrentIndex(i)

    def _script_language_changed(self, node, editor, language):
        self.checkpoint(f"language{node.uid}", always=True)
        node.props["Language"] = language
        editor.set_language(language)
        self.mark_dirty()

    def _close_tab(self, i):
        if i > 0:
            self.docs.removeTab(i)

    # ================= الملفات =================
    def _confirm_discard(self):
        if not self.dirty:
            return True
        r = QMessageBox.question(self, APP, "هناك تغييرات غير محفوظة. هل تريد حفظها؟",
                                 QMessageBox.Save | QMessageBox.Discard | QMessageBox.Cancel)
        if r == QMessageBox.Save:
            return self.save_project()
        return r == QMessageBox.Discard

    def load_starter_template(self, index):
        if not self._confirm_discard():
            return
        try:
            self.project = create_template(index)
            self.undo.clear(); self.redo.clear()
            for i in range(self.docs.count() - 1, 0, -1):
                self.docs.removeTab(i)
            self.reload_all()
            self.mark_dirty(True)
            self.output.log(f"Loaded starter app: {self.project.settings.get('AppTitle', 'Starter App')} — editable UI template", "ok")
        except Exception as e:
            QMessageBox.critical(self, APP, f"Could not load starter project:\n{e}")

    def new_project(self):
        if not self._confirm_discard():
            return
        p = build_blank_project()
        self.project = p
        self.undo.clear(); self.redo.clear()
        for i in range(self.docs.count() - 1, 0, -1):
            self.docs.removeTab(i)
        self.reload_all()
        self.mark_dirty(False)

    def open_project(self):
        if not self._confirm_discard():
            return
        path, _ = QFileDialog.getOpenFileName(self, "Open", "", "GUI Studio (*.guistudio *.json)")
        if not path:
            return
        try:
            self.project = Project.load(path)
        except Exception as e:
            QMessageBox.critical(self, APP, f"فشل فتح الملف:\n{e}")
            return
        self.undo.clear(); self.redo.clear()
        for i in range(self.docs.count() - 1, 0, -1):
            self.docs.removeTab(i)
        self.reload_all()
        self.mark_dirty(False)
        self.output.log(f"فُتح: {path}", "ok")

    def save_project(self):
        if not self.project.path:
            return self.save_project_as()
        try:
            self.project.save(self.project.path)
        except OSError as e:
            QMessageBox.critical(self, APP, str(e))
            return False
        self._sync_imported_source_files()
        self.mark_dirty(False)
        self.statusBar().showMessage("Saved", 2000)
        return True

    def _sync_imported_source_files(self):
        """Write edited imported Script Host text back only to GUI Studio's retained copy."""
        allowed = (Path.home() / "GUIStudio_assets" / "imports").resolve()
        changed = 0
        for node in self.project.all_nodes():
            if node.cls != "LocalScript" or not node.props.get("ImportedDiskPath"):
                continue
            try:
                target = Path(node.props["ImportedDiskPath"])
                resolved = target.resolve()
                if "source_bundle" not in resolved.parts or not resolved.is_relative_to(allowed):
                    continue
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(str(node.props.get("Source", "")), encoding="utf-8")
                changed += 1
            except (OSError, ValueError):
                continue
        if changed:
            self.output.log(f"✔ Updated {changed} edited source file(s) in the retained import copy.", "ok")

    def save_project_as(self):
        path, _ = QFileDialog.getSaveFileName(self, "Save As", "MyApp.guistudio", "GUI Studio (*.guistudio)")
        if not path:
            return False
        self.project.path = path
        return self.save_project()

    def app_settings(self):
        d = QDialog(self)
        d.setWindowTitle("App Settings")
        f = QFormLayout(d)
        edits = {}
        for k, lab in (("AppTitle", "App title"), ("PackageId", "Package ID (Android)"), ("Version", "Version")):
            e = QLineEdit(str(self.project.settings.get(k, "")))
            edits[k] = e
            f.addRow(lab, e)
        bb = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        bb.accepted.connect(d.accept); bb.rejected.connect(d.reject)
        f.addRow(bb)
        if d.exec():
            self.checkpoint(always=True)
            for k, e in edits.items():
                self.project.settings[k] = e.text().strip()

    # ================= Play / Export =================
    def play(self, here=False):
        if not self.project.screens:
            return None
        w = PreviewWindow(self, self.project, build_html, self.output.log)
        if here and self.canvas.screen_node:
            w.screen_cb.setCurrentText(self.canvas.screen_node.name)
        w.show()
        self._preview = w
        return w

    # ================= التقاط اللوحة =================
    def _capture_region_selected(self, region):
        """Receive a board-space rectangle selected with the right mouse button."""
        self._capture_region = QRectF(region)
        mode = getattr(self, "_capture_mode", None)
        self.canvas.cancel_capture()
        if mode == "screenshot":
            self._save_screenshot_region()
        elif mode == "record":
            self._begin_recording_region()

    def _capture_message(self, text):
        self.statusBar().showMessage(text, 6000)
        self.output.log(text, "info")

    def start_screenshot(self):
        if self._recording:
            return
        selected = self.canvas.selected
        default = selected.name if selected and selected.cls in GUI_OBJECTS else ""
        name, ok = QInputDialog.getText(self, "تصوير Frame", "اكتب اسم الـ Frame الذي تريد تصويره:",
                                        QLineEdit.EchoMode.Normal, default)
        if not ok or not name.strip():
            return
        node = self.project.find(name.strip())
        if not node or node.cls not in GUI_OBJECTS or node.cls == "AudioPlayer":
            QMessageBox.warning(self, APP, f"لم أجد عنصراً مرئياً باسم «{name.strip()}».\nتأكد من اسم Frame في Explorer.")
            return
        self._save_screenshot_node(node)

    def start_recording(self):
        if self._recording:
            self.stop_recording()
            return
        if not shutil.which("ffmpeg"):
            QMessageBox.warning(self, APP, "لتسجيل المقاطع يلزم تثبيت ffmpeg وإضافته إلى PATH.")
            return
        path, _ = QFileDialog.getSaveFileName(self, "Save Play Here recording",
                                               self._capture_default_name("mp4"),
                                               "MP4 video (*.mp4);;WebM video (*.webm)")
        if not path:
            return
        folder = Path(tempfile.mkdtemp(prefix="guistudio_play_record_"))
        self._recording = {"path": path, "folder": folder,
                           "index": 0, "started": time.monotonic(), "window": None}
        self._record_node = None
        self._record_preview_window = self.play(True)
        if self._record_preview_window is None:
            self._recording = None
            shutil.rmtree(folder, ignore_errors=True)
            return
        self._recording["window"] = self._record_preview_window
        self._record_preview_window.finished.connect(self._preview_recording_closed)
        self.record_btn.setText("Stop recording")
        self.record_btn.setToolTip("إيقاف التسجيل أو أغلق Play Here لإنهائه")
        self._capture_message("● بدأ تسجيل Play Here — سيستمر حتى إغلاق نافذة Play Here.")
        self._record_timer = QTimer(self)
        self._record_timer.setTimerType(Qt.PreciseTimer)
        self._record_timer.timeout.connect(self._record_frame)
        self._record_timer.start(1000 // 30)
        QTimer.singleShot(250, self._record_frame)

    def _capture_default_name(self, suffix):
        base = safe_name(self.canvas.screen_node.name if self.canvas.screen_node else "screen")
        stamp = time.strftime("%Y%m%d-%H%M%S")
        return f"{base}-{stamp}.{suffix}"

    def _save_screenshot_region(self):
        if not self._capture_region:
            return
        path, _ = QFileDialog.getSaveFileName(self, "Save screenshot", self._capture_default_name("png"), "PNG (*.png)")
        if not path:
            return
        img = self.canvas.render_capture_image(self._capture_region, scale=3)
        if img.isNull() or not img.save(path, "PNG", 100):
            QMessageBox.warning(self, APP, "تعذّر حفظ الصورة.")
            return
        self.output.log(f"✔ Screenshot: {path} — {img.width()}×{img.height()} PNG", "ok")

    def _save_screenshot_node(self, node):
        """Save the named Frame only, at 4x its design dimensions as lossless PNG."""
        img = self.canvas.render_node_image(node, scale=4)
        if img.isNull():
            QMessageBox.warning(self, APP, "تعذّر تصوير الـ Frame. تأكد أنه ظاهر وله حجم أكبر من صفر.")
            return
        default = f"{safe_name(node.name)}-{time.strftime('%Y%m%d-%H%M%S')}.png"
        path, _ = QFileDialog.getSaveFileName(self, "Save Frame screenshot", default, "PNG (*.png)")
        if not path:
            return
        if not img.save(path, "PNG", 100):
            QMessageBox.warning(self, APP, "تعذّر حفظ صورة الـ Frame.")
            return
        self.output.log(f"✔ Frame screenshot: {node.name} → {path} — {img.width()}×{img.height()} PNG", "ok")

    def _begin_recording_region(self):
        if not self._capture_region:
            return
        if not shutil.which("ffmpeg"):
            QMessageBox.warning(self, APP, "لتسجيل المقاطع يلزم تثبيت ffmpeg وإضافته إلى PATH.")
            return
        path, _ = QFileDialog.getSaveFileName(self, "Save video", self._capture_default_name("mp4"), "MP4 video (*.mp4);;WebM video (*.webm)")
        if not path:
            return
        folder = Path(tempfile.mkdtemp(prefix="guistudio_capture_"))
        ext = Path(path).suffix.lower()
        codec = ["-c:v", "libvpx-vp9", "-crf", "18", "-b:v", "0"] if ext == ".webm" else ["-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p"]
        self._recording = {"path": path, "folder": folder, "index": 0, "started": time.monotonic()}
        self.record_btn.setText("Stop recording")
        self.record_btn.setToolTip("إيقاف التسجيل وحفظ المقطع")
        self._capture_message("● بدأ التسجيل — اضغط Stop recording عند الانتهاء.")
        self._record_timer = QTimer(self)
        self._record_timer.setTimerType(Qt.PreciseTimer)
        self._record_timer.timeout.connect(self._record_frame)
        self._record_timer.start(1000 // 30)
        self._record_frame()

    def _begin_recording_node(self, node):
        """Start recording a named GUI node at its complete design size."""
        if not shutil.which("ffmpeg"):
            QMessageBox.warning(self, APP, "لتسجيل المقاطع يلزم تثبيت ffmpeg وإضافته إلى PATH.")
            self._record_node = None
            return
        default = f"{safe_name(node.name)}-{time.strftime('%Y%m%d-%H%M%S')}.mp4"
        path, _ = QFileDialog.getSaveFileName(self, "Save Frame video", default,
                                               "MP4 video (*.mp4);;WebM video (*.webm)")
        if not path:
            self._record_node = None
            return
        folder = Path(tempfile.mkdtemp(prefix="guistudio_capture_"))
        self._recording = {"path": path, "folder": folder, "index": 0, "started": time.monotonic()}
        self.record_btn.setText("Stop recording")
        self.record_btn.setToolTip("إيقاف التسجيل وحفظ المقطع")
        self._capture_message(f"● بدأ تسجيل {node.name} — اضغط Stop recording عند الانتهاء.")
        self._record_timer = QTimer(self)
        self._record_timer.setTimerType(Qt.PreciseTimer)
        self._record_timer.timeout.connect(self._record_frame)
        self._record_timer.start(1000 // 30)
        self._record_frame()

    def _record_frame(self):
        if not self._recording:
            return
        r = self._recording
        window = r.get("window")
        if window is not None:
            if not window.isVisible() or window.width() < 2 or window.height() < 2:
                return
            img = window.grab().toImage()
        else:
            img = (self.canvas.render_node_image(self._record_node, scale=4)
                   if self._record_node else self.canvas.render_capture_image(self._capture_region, scale=3))
        if img.isNull():
            return
        img.save(str(r["folder"] / f"frame-{r['index']:06d}.png"), "PNG", 100)
        r["index"] += 1

    def stop_recording(self):
        r = self._recording
        if not r:
            return
        self._record_timer.stop()
        self._record_timer.deleteLater()
        self._recording = None
        self._record_node = None
        self._record_preview_window = None
        self.record_btn.setText("Record clip")
        self.record_btn.setToolTip("يفتح Play Here ويسجل كل ما يظهر حتى إغلاقه")
        frame_count = r["index"]
        if not frame_count:
            shutil.rmtree(r["folder"], ignore_errors=True)
            return
        out = Path(r["path"])
        cmd = ["ffmpeg", "-y", "-framerate", "30", "-i", str(r["folder"] / "frame-%06d.png"), *(["-c:v", "libvpx-vp9", "-crf", "18", "-b:v", "0"] if out.suffix.lower() == ".webm" else ["-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p"]), str(out)]
        self.output.log("⏳ Encoding recording…", "dim")
        proc = QProcess(self)
        proc.setProcessChannelMode(QProcess.MergedChannels)
        proc.finished.connect(lambda code, _status, p=proc, d=r["folder"]: self._record_finished(code, p, d, out))
        proc.start(cmd[0], cmd[1:])
        self._record_process = proc

    def _record_finished(self, code, proc, folder, out):
        proc.deleteLater()
        shutil.rmtree(folder, ignore_errors=True)
        if code == 0 and out.exists():
            self.output.log(f"✔ Video: {out}", "ok")
        else:
            self.output.log("✘ فشل تحويل الإطارات إلى فيديو.", "error")

    def _preview_recording_closed(self, _result=0):
        """Closing Play Here is the normal end-of-recording action."""
        if self._recording and self._recording.get("window") is not None:
            self.stop_recording()

    def stop_play(self):
        """Close the active Play/Play Here window and return to Design."""
        if self._preview is not None:
            self._preview.close()
            self._preview = None

    def _snap_toggle(self):
        self.canvas.snap = self.snap_btn.isChecked()

    def _set_grid(self, v):
        self.canvas.grid = v
        self.canvas.update()

    def _grid_toggle(self):
        self.canvas.show_grid = not self.canvas.show_grid
        self.canvas.update()

    def export_html(self):
        path, _ = QFileDialog.getSaveFileName(self, "Export HTML", safe_name(self.project.settings["AppTitle"]) + ".html", "HTML (*.html)")
        if path:
            from . import export as _ex
            big = _ex.media_total_size(self.project) > 20 * 1024 * 1024
            has_imported_runtime = any(s.props.get("PlayImportedRuntime") and s.props.get("ImportedRuntimePath")
                                       for s in self.project.screens)
            assets = Path(path).parent / "assets" if big or has_imported_runtime else None
            Path(path).write_text(build_html(self.project, assets_dir=assets), encoding="utf-8")
            if assets:
                self.output.log(f"✔ HTML: {path} — انقل مجلد assets بجانب الملف ليعمل التطبيق والموارد المستوردة.", "ok")
            else:
                self.output.log(f"✔ HTML: {path}", "ok")

    def export_png(self):
        path, _ = QFileDialog.getSaveFileName(self, "Screenshot", self.canvas.screen_node.name + ".png", "PNG (*.png)")
        if path:
            self.canvas.render_image().save(path)
            self.output.log(f"✔ PNG: {path}", "ok")

    def _run_chain(self, cmds, cwd, done):
        if not cmds:
            done(True)
            return
        prog, args = cmds[0]
        p = QProcess(self)
        p.setWorkingDirectory(str(cwd))
        p.setProcessChannelMode(QProcess.MergedChannels)
        p.readyReadStandardOutput.connect(lambda: self.output.log(bytes(p.readAllStandardOutput()).decode(errors="replace").rstrip(), "dim"))
        p.finished.connect(lambda code, _s: self._run_chain(cmds[1:], cwd, done) if code == 0 else done(False))
        p.errorOccurred.connect(lambda _e: done(False))
        self._procs.append(p)
        self.output.log("$ " + " ".join([prog] + args), "dim")
        p.start(prog, args)

    def open_import_dialog(self):
        from .import_dialog import ImportDialog
        from .smart_import import SmartImporter
        d = ImportDialog(self)
        if not d.exec():
            return
        src, w, h, full, build = d.values()
        self.output.log(f"⏳ استيراد ذكي: {src}", "warn")
        self.checkpoint(always=True)
        self._importer = SmartImporter(self.project, parent=self)
        self._importer.progress.connect(lambda m: self.output.log(m, "dim"))

        def done(screens, report):
            for line in report.splitlines():
                self.output.log(line, "error" if line.startswith("✘") else "ok" if line.startswith("✔") else "info")
            if not screens:
                self.undo.pop() if self.undo else None
                QMessageBox.information(self, APP, report or "ما لقيت شي أقدر أستورده.")
                return
            self.reload_all(select=screens[0])
            self.mark_dirty()
            QMessageBox.information(self, APP, "اكتمل الاستيراد وأُضيفت الواجهات وملفات المصدر القابلة للقراءة إلى المشروع.\n\n" + report)
        self._importer.done.connect(done)
        self._importer.start(src, w, h, full, build)

    def export_exe(self):
        """Build either a standalone executable or a portable folder distribution."""
        import shutil, tempfile
        from . import export as _ex
        mode_box = QMessageBox(self)
        mode_box.setWindowTitle("Windows export")
        mode_box.setText("اختر نوع التصدير")
        mode_box.setInformativeText("Single EXE: ملف واحد أكبر حجماً.\nPortable folder: تشغيل أسرع عادةً مع ملفات البرنامج بجانبه.")
        one_btn = mode_box.addButton("ملف واحد (.exe)", QMessageBox.AcceptRole)
        folder_btn = mode_box.addButton("مجلد كامل (Portable)", QMessageBox.ActionRole)
        mode_box.addButton("إلغاء", QMessageBox.RejectRole)
        mode_box.exec()
        if mode_box.clickedButton() not in (one_btn, folder_btn):
            return
        onefile = mode_box.clickedButton() is one_btn
        base = QFileDialog.getExistingDirectory(self, "اختر المجلد الذي سيوضع فيه ملف EXE")
        if not base:
            return
        icon_src, _ = QFileDialog.getOpenFileName(self, "اختر صورة أيقونة التطبيق (اختياري)", "",
                                                   "Image files (*.png *.jpg *.jpeg *.webp *.bmp *.gif *.tif *.tiff);;All files (*.*)")
        app_title, ok = QInputDialog.getText(self, "اسم التطبيق", "وش تبي تسمي التطبيق؟",
                                             QLineEdit.EchoMode.Normal,
                                             str(self.project.settings.get("AppTitle", "My App")))
        if not ok:
            return
        app_title = app_title.strip()
        if not app_title:
            QMessageBox.warning(self, APP, "اكتب اسمًا للتطبيق قبل بدء التصدير.")
            return
        name = safe_name(app_title)
        work = Path(tempfile.mkdtemp(prefix="guistudio_exe_"))
        self.output.log("جارٍ تجهيز الوسائط والتطبيق…", "warn")
        icon_path = None
        if icon_src:
            icon_path = work / "app_icon.ico"
            try:
                _ex.convert_app_icon(icon_src, ico_path=icon_path)
            except Exception as exc:
                shutil.rmtree(work, ignore_errors=True)
                QMessageBox.critical(self, APP, f"تعذّر تحويل الصورة إلى أيقونة: {exc}")
                return
        write_exe_project(self.project, work, icon_path=icon_path, app_name=app_title)
        for _w in _ex.LAST_WARNINGS:
            self.output.log("⚠ " + _w, "warn")
        attempts = (_ex.exe_attempts(work, name, onefile=True, icon_path=icon_path) if onefile else
                    [_ex.exe_commands(work, name, onefile=False, icon_path=icon_path)])
        self.output.log("جارٍ بناء " + ("ملف EXE واحد" if onefile else "مجلد تطبيق Portable") + " (قد يستغرق عدة دقائق)…", "warn")

        def finish():
            built = work / "dist" / (name + (".exe" if os.name == "nt" else ""))
            if not onefile:
                built = work / "dist" / name
            if not built.exists():
                self.output.log(f"✘ ما لقيت الملف الناتج في {built}", "error")
                return
            dst = Path(base) / (built.name if onefile else name)
            i = 1
            while dst.exists():
                dst = Path(base) / (f"{name} ({i}){built.suffix}" if onefile else f"{name} ({i})")
                i += 1
            if onefile:
                shutil.copy2(built, dst)
            else:
                shutil.copytree(built, dst)
            shutil.rmtree(work, ignore_errors=True)
            mb = (dst.stat().st_size if onefile else sum(p.stat().st_size for p in dst.rglob("*" ) if p.is_file())) / 1048576
            self.output.log(f"✔ تم! {'ملف EXE' if onefile else 'مجلد Portable'} جاهز: {dst}  ({mb:.0f} MB)", "ok")
            box = QMessageBox(self)
            box.setWindowTitle("EXE")
            box.setText(f"تم إنشاء {'ملف EXE واحد' if onefile else 'مجلد تطبيق كامل'}:\n{dst}")
            box.setInformativeText("انسخ الملف وحده." if onefile else "احتفظ بالمجلد كاملاً؛ يحتوي التطبيق وكل ملفاته اللازمة للتشغيل أو التطوير.")
            b_show = box.addButton("إظهار في المجلد", QMessageBox.AcceptRole)
            box.addButton("إغلاق", QMessageBox.RejectRole)
            box.exec()
            if box.clickedButton() is b_show:
                from PySide6.QtCore import QProcess as _QP, QUrl as _QU
                from PySide6.QtGui import QDesktopServices
                if os.name == "nt":
                    _QP.startDetached("explorer", [f"/select,{str(dst).replace('/', chr(92))}"])
                else:
                    QDesktopServices.openUrl(_QU.fromLocalFile(str(dst.parent)))

        def run(i):
            state = {"d": False}

            def done(ok):
                if state["d"]:
                    return
                state["d"] = True
                if ok:
                    finish()
                elif i + 1 < len(attempts):
                    self.output.log("المحاولة الأولى فشلت — أجرّب إعدادات أوسع…", "warn")
                    run(i + 1)
                else:
                    self.output.log(f"✘ فشل البناء — راجع السجل أعلاه. ملفات البناء بقيت هنا للفحص: {work}", "error")
            self._run_chain(attempts[i], work, done)
        run(0)

    def export_android(self):
        icon_src, _ = QFileDialog.getOpenFileName(self, "اختر صورة أيقونة Android (اختياري)", "",
                                                   "Image files (*.png *.jpg *.jpeg *.webp *.bmp *.gif *.tif *.tiff);;All files (*.*)")
        base = QFileDialog.getExistingDirectory(self, "اختر مجلد الإخراج")
        if not base:
            return
        out = Path(base) / (safe_name(self.project.settings["AppTitle"]) + "_android")
        try:
            write_android_project(self.project, out, icon_path=icon_src or None)
        except Exception as exc:
            QMessageBox.critical(self, APP, f"تعذّر تجهيز مشروع Android: {exc}")
            return
        self.output.log(f"✔ مشروع Android كُتب في {out}", "ok")
        have = shutil.which("npm") and shutil.which("java") and (os.environ.get("ANDROID_HOME") or os.environ.get("ANDROID_SDK_ROOT"))
        box = QMessageBox(self)
        box.setWindowTitle("Android APK")
        box.setText("تم إنشاء مشروع Android جاهز.")
        box.setInformativeText(
            "• محلياً: يحتاج Node.js + JDK17 + Android SDK ثم شغّل build_apk.bat.\n"
            "• بدون تثبيت: ارفع المجلد إلى GitHub وشغّل Actions ← Build APK ← حمّل الـ APK.\n\n"
            "التفاصيل في README_APK.md داخل المجلد.")
        b_open = box.addButton("فتح المجلد", QMessageBox.AcceptRole)
        b_build = box.addButton("بناء الآن", QMessageBox.ActionRole) if have else None
        box.addButton("إغلاق", QMessageBox.RejectRole)
        box.exec()
        if box.clickedButton() is b_open:
            from PySide6.QtGui import QDesktopServices
            from PySide6.QtCore import QUrl
            QDesktopServices.openUrl(QUrl.fromLocalFile(str(out)))
        elif b_build is not None and box.clickedButton() is b_build:
            if os.name == "nt":
                cmds = [("cmd", ["/c", "build_apk.bat"])]
            else:
                cmds = [("sh", ["build_apk.sh"])]
            self.output.log("جارٍ بناء APK…", "warn")
            self._run_chain(cmds, out, lambda ok: self.output.log(
                "✔ تم — android/app/build/outputs/apk/debug/app-debug.apk" if ok else "✘ فشل بناء APK", "ok" if ok else "error"))

    def closeEvent(self, e):
        if self._recording:
            self._record_timer.stop()
            shutil.rmtree(self._recording["folder"], ignore_errors=True)
            self._recording = None
            self._record_node = None
        if self._confirm_discard():
            e.accept()
        else:
            e.ignore()
