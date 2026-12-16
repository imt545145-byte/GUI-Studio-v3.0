"""لوحات المحرر: Explorer / Properties / Toolbox / Output."""
import html
from PySide6.QtCore import Qt, Signal, QSize
from PySide6.QtGui import QColor, QImageReader
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QTreeWidget, QTreeWidgetItem, QLabel,
                               QLineEdit, QPushButton, QCheckBox, QComboBox, QDoubleSpinBox, QScrollArea,
                               QColorDialog, QFileDialog, QMenu, QToolButton, QGridLayout, QPlainTextEdit,
                               QAbstractItemView, QFrame)
from . import theme
from .model import (FONTS, ACTIONS, DEVICES, MODIFIERS, GUI_OBJECTS, TEXT_CLASSES, IMAGE_CLASSES,
                    CLICKABLE, SCRIPTS)


# ======================= Explorer =======================
class Explorer(QTreeWidget):
    nodeSelected = Signal(object)
    contextAction = Signal(str, object)
    reparented = Signal(object, object, int)

    def __init__(self):
        super().__init__()
        self.setHeaderHidden(True)
        self.setIconSize(QSize(16, 16))
        self.setIndentation(14)
        self.setDragDropMode(QAbstractItemView.InternalMove)
        self.setContextMenuPolicy(Qt.CustomContextMenu)
        self.customContextMenuRequested.connect(self._menu)
        self.itemDoubleClicked.connect(self._double_click)
        self.itemSelectionChanged.connect(self._sel)
        self.project = None
        self._map = {}
        self._block = False

    def load(self, project, keep=None):
        self._block = True
        expanded = {u for u, it in self._map.items() if it.isExpanded()}
        sel = keep or self.current_node()
        self.clear()
        self._map = {}
        self.project = project
        for s in project.screens:
            self._add(self.invisibleRootItem(), s, expanded)
        self._block = False
        if sel and sel.uid in self._map:
            self._map[sel.uid].setSelected(True)
            self.scrollToItem(self._map[sel.uid])

    def _add(self, parent_item, node, expanded):
        shown_name = "Script Host" if node.name == "LocalScript" else node.name
        it = QTreeWidgetItem(parent_item, [shown_name])
        it.setIcon(0, theme.class_icon(node.cls))
        it.setData(0, Qt.UserRole, node)
        it.setToolTip(0, "Script Host" if node.cls == "LocalScript" else node.cls)
        if node.cls in MODIFIERS or node.cls in SCRIPTS:
            it.setForeground(0, QColor(theme.MUTED))
        self._map[node.uid] = it
        for c in node.children:
            self._add(it, c, expanded)
        it.setExpanded(node.uid in expanded or node.cls == "ScreenGui" and not expanded)

    def current_node(self):
        its = self.selectedItems()
        return its[0].data(0, Qt.UserRole) if its else None

    def select_node(self, node):
        self._block = True
        self.clearSelection()
        if node and node.uid in self._map:
            it = self._map[node.uid]
            it.setSelected(True)
            p = it.parent()
            while p:
                p.setExpanded(True)
                p = p.parent()
            self.scrollToItem(it)
        self._block = False

    def _sel(self):
        if not self._block:
            self.nodeSelected.emit(self.current_node())

    def _double_click(self, item, column):
        node = item.data(0, Qt.UserRole)
        if node and node.cls in SCRIPTS:
            self.contextAction.emit("script", node)

    def _menu(self, pos):
        n = self.current_node()
        if not n:
            return
        m = QMenu(self)
        for label, key in (("Rename   F2", "rename"), ("Duplicate   Ctrl+D", "dup"), ("Delete   Del", "del"),
                           (None, None), ("Move Up", "up"), ("Move Down", "down"),
                           (None, None), ("Open Script", "script")):
            if label is None:
                m.addSeparator()
                continue
            if key == "script" and n.cls not in SCRIPTS:
                continue
            m.addAction(label, lambda k=key: self.contextAction.emit(k, n))
        m.exec(self.viewport().mapToGlobal(pos))

    def dropEvent(self, ev):
        src = self.current_node()
        target_item = self.itemAt(ev.position().toPoint())
        if not src or not target_item or src.cls == "ScreenGui":
            ev.ignore()
            return
        tgt = target_item.data(0, Qt.UserRole)
        pos = self.dropIndicatorPosition()
        if pos == QAbstractItemView.OnItem:
            parent, idx = tgt, len(tgt.children)
        elif tgt.parent is not None:
            parent = tgt.parent
            idx = parent.children.index(tgt) + (1 if pos == QAbstractItemView.BelowItem else 0)
        else:
            ev.ignore()
            return
        if not parent.can_contain(src.cls) or parent.is_descendant_of(src):
            ev.ignore()
            return
        ev.ignore()  # نعيد البناء بأنفسنا
        self.reparented.emit(src, parent, idx)


# ======================= Properties =======================
class ColorButton(QPushButton):
    colorChanged = Signal(str)

    def __init__(self, value):
        super().__init__()
        self.setObjectName("colorBtn")
        self.setFixedHeight(24)
        self.set(value)
        self.clicked.connect(self._pick)

    def set(self, value):
        self.value = value
        self.setText("  " + str(value).upper())
        self.setStyleSheet(f"QPushButton#colorBtn{{border-left:18px solid {value};}}")

    def _pick(self):
        c = QColorDialog.getColor(QColor(self.value), self, "Color")
        if c.isValid():
            self.set(c.name().upper())
            self.colorChanged.emit(self.value)


def _spin(val, lo, hi, dec=0, step=1):
    s = QDoubleSpinBox()
    s.setDecimals(dec)
    s.setRange(lo, hi)
    s.setSingleStep(step)
    s.setValue(float(val))
    s.setKeyboardTracking(False)
    return s


from .media import MediaBox, MEDIA_CLASSES, IMAGE_FILTER


class Properties(QScrollArea):
    edited = Signal(object, str)        # (node, key)
    openScript = Signal(object)
    replaceMedia = Signal(object)
    previewMedia = Signal(object)

    def __init__(self):
        super().__init__()
        self.setWidgetResizable(True)
        self.setFrameShape(QFrame.NoFrame)
        self.body = QWidget()
        self.lay = QVBoxLayout(self.body)
        self.lay.setContentsMargins(0, 0, 0, 0)
        self.lay.setSpacing(0)
        self.setWidget(self.body)
        self.node = None
        self.project = None
        self.media_bar = QWidget()
        media_row = QHBoxLayout(self.media_bar)
        media_row.setContentsMargins(8, 6, 8, 6)
        media_row.setSpacing(6)
        self.vf_btn = QPushButton("VF")
        self.vf_btn.setObjectName("primary")
        self.vf_btn.setToolTip("Upload and apply an image to the selected image-capable object")
        self.v4_btn = QPushButton("V4")
        self.v4_btn.setToolTip("Upload and apply a video to the selected VideoFrame")
        media_row.addWidget(self.vf_btn)
        media_row.addWidget(self.v4_btn)
        media_row.addStretch(1)
        self.vf_btn.clicked.connect(self._upload_image)
        self.v4_btn.clicked.connect(self._upload_video)
        self._media_node = None
        self.vf_btn.setText("Background image…")
        self.vf_btn.setToolTip("اختيار صورة كخلفية للزر")
        self.v4_btn.hide()
        self.media_box = MediaBox()
        self.media_box.before.connect(lambda n, k: self.edited.emit(n, k))
        self.media_box.after.connect(lambda n, k: self.edited.emit(n, k if k.startswith("!") else "!" + k))
        self.media_box.replaceRequested.connect(self.replaceMedia.emit)
        self.media_box.previewRequested.connect(self.previewMedia.emit)
        # Smart, aspect-ratio-aware sizing for image elements.
        self.smart_size_bar = QWidget()
        sv = QVBoxLayout(self.smart_size_bar)
        sv.setContentsMargins(8, 4, 8, 8)
        sv.setSpacing(5)
        smart_title = QLabel("SMART IMAGE SIZE")
        smart_title.setObjectName("cat")
        sv.addWidget(smart_title)
        size_row = QHBoxLayout(); size_row.setSpacing(5)
        self.image_width = _spin(150, 1, 10000, 0)
        self.image_height = _spin(150, 1, 10000, 0)
        self.image_width.setToolTip("Image width in pixels")
        self.image_height.setToolTip("Image height in pixels")
        size_row.addWidget(QLabel("W")); size_row.addWidget(self.image_width, 1)
        size_row.addWidget(QLabel("H")); size_row.addWidget(self.image_height, 1)
        sv.addLayout(size_row)
        self.keep_ratio = QCheckBox("Keep aspect ratio")
        self.keep_ratio.setChecked(True)
        sv.addWidget(self.keep_ratio)
        preset_row = QHBoxLayout(); preset_row.setSpacing(5)
        self.size_preset = QComboBox()
        self.size_preset.addItems(["Custom", "150 × 150", "256 × 256", "512 × 512", "16:9 • 320 × 180", "16:9 • 640 × 360", "Original image"])
        preset_row.addWidget(self.size_preset, 1)
        self.apply_size_btn = QPushButton("Apply")
        self.apply_size_btn.setObjectName("primary")
        preset_row.addWidget(self.apply_size_btn)
        sv.addLayout(preset_row)
        self.source_size_label = QLabel("Choose an image to detect its source dimensions")
        self.source_size_label.setObjectName("hint")
        self.source_size_label.setWordWrap(True)
        sv.addWidget(self.source_size_label)
        self._ratio = 1.0
        self._syncing_size = False
        self.image_width.valueChanged.connect(self._width_changed)
        self.image_height.valueChanged.connect(self._height_changed)
        self.size_preset.currentTextChanged.connect(self._choose_size_preset)
        self.apply_size_btn.clicked.connect(self._apply_smart_size)

    def show_node(self, node, project):
        self.node, self.project = node, project
        while self.lay.count():
            w = self.lay.takeAt(0).widget()
            if w and w not in (self.media_bar, self.smart_size_bar, self.media_box):
                w.hide()
                w.setParent(None)
                w.deleteLater()
        self._media_node = node
        self.media_bar.hide(); self.smart_size_bar.hide(); self.media_box.hide()
        if node and (node.cls in MEDIA_CLASSES or node.cls == "AudioPlayer"):
            self.lay.addWidget(self.media_box)
            r = getattr(node, "_rect", None)
            sc = node.screen()
            self.media_box.bind(node, (float(sc.props.get("Width", 1280)), float(sc.props.get("Height", 720))))
            self.media_box.show()
        elif node and node.cls == "TextButton":
            self.lay.addWidget(self.media_bar)
            self.media_bar.show()
            self.vf_btn.setEnabled(True)
        if not node:
            self.lay.addWidget(self._hint("Select an object in the Explorer or on the canvas.\nاختر عنصراً من اللوحة أو من منطقة التصميم."))
            self.lay.addStretch()
            return
        for cat, rows in self._spec(node):
            self.lay.addWidget(self._cat(cat))
            for key, label, kind, opt in rows:
                self.lay.addWidget(self._row(node, key, label, kind, opt))
        self.lay.addStretch()

    def _apply_media(self, prop, file_path):
        node = self._media_node
        if not node or not file_path:
            return
        self.edited.emit(node, prop)
        node.props[prop] = file_path
        if prop == "Image" and file_path:
            self._set_source_ratio(file_path, update_dimensions=True)
            if node.cls == "TextButton":
                node.props["BackgroundTransparency"] = 1.0
                node.props["Text"] = ""
        if prop == "Video":
            node.props["Playing"] = True
        self.edited.emit(node, "!" + prop)
        self.show_node(node, self.project)
    def _read_image_size(self, path):
        if not path:
            return None
        reader = QImageReader(path)
        size = reader.size()
        if size.isValid() and size.width() > 0 and size.height() > 0:
            return size.width(), size.height()
        return None

    def _set_source_ratio(self, path, update_dimensions=False):
        dims = self._read_image_size(path)
        if dims:
            self._ratio = dims[0] / max(1, dims[1])
            self.source_size_label.setText(f"Source image: {dims[0]} × {dims[1]} px • aspect {self._ratio:.3f}:1")
            if update_dimensions:
                self._syncing_size = True
                self.image_width.setValue(dims[0]); self.image_height.setValue(dims[1])
                self._syncing_size = False
        else:
            self.source_size_label.setText("No local image dimensions found. Choose a file with VF or enter a custom size.")

    def _refresh_smart_size(self, node):
        size = node.props.get("Size", [0, 150, 0, 150])
        if getattr(node, "_rect", None) is not None:
            width = int(round(node._rect.width()))
            height = int(round(node._rect.height()))
        else:
            width = int(round(float(size[1]) + float(size[0]) * 1280))
            height = int(round(float(size[3]) + float(size[2]) * 720))
        self._syncing_size = True
        self.image_width.setValue(max(1, width)); self.image_height.setValue(max(1, height))
        self._syncing_size = False
        path = node.props.get("Image", "")
        dims = self._read_image_size(path) if path else None
        if dims:
            self._ratio = dims[0] / max(1, dims[1])
            self.source_size_label.setText(f"Source image: {dims[0]} × {dims[1]} px • aspect {self._ratio:.3f}:1")
        else:
            self._ratio = width / max(1, height)
            self.source_size_label.setText("Choose an image to detect its source dimensions, or use a preset.")

    def _width_changed(self, value):
        if self._syncing_size or not self.keep_ratio.isChecked():
            return
        self._syncing_size = True
        self.image_height.setValue(max(1, round(value / max(0.001, self._ratio))))
        self._syncing_size = False

    def _height_changed(self, value):
        if self._syncing_size or not self.keep_ratio.isChecked():
            return
        self._syncing_size = True
        self.image_width.setValue(max(1, round(value * self._ratio)))
        self._syncing_size = False

    def _choose_size_preset(self, label):
        presets = {"150 × 150": (150, 150), "256 × 256": (256, 256), "512 × 512": (512, 512),
                   "16:9 • 320 × 180": (320, 180), "16:9 • 640 × 360": (640, 360)}
        if label == "Original image":
            path = (self._media_node.props.get("Image", "") if self._media_node else "")
            dims = self._read_image_size(path)
            if dims:
                presets[label] = dims
            else:
                self.source_size_label.setText("Upload a local image first to detect its original size.")
                return
        dims = presets.get(label)
        if dims:
            self._ratio = dims[0] / max(1, dims[1])
            self._syncing_size = True
            self.image_width.setValue(dims[0]); self.image_height.setValue(dims[1])
            self._syncing_size = False

    def _apply_smart_size(self):
        node = self._media_node
        if not node or node.cls not in ("ImageLabel", "ImageButton", "TextButton"):
            return
        self.edited.emit(node, "Size")
        old = list(node.props.get("Size", [0, 150, 0, 150]))
        # Set explicit pixel offsets; parent scale is zero so dimensions remain predictable.
        node.props["Size"] = [0, int(self.image_width.value()), 0, int(self.image_height.value())]
        self.edited.emit(node, "!Size")
        self.source_size_label.setText(f"Applied {int(self.image_width.value())} × {int(self.image_height.value())} px. Ratio lock: {'on' if self.keep_ratio.isChecked() else 'off'}.")

    def _upload_image(self):
        if not self._media_node:
            return
        path, _ = QFileDialog.getOpenFileName(self, "Upload image", "", "Images (*.png *.jpg *.jpeg *.webp *.bmp *.gif *.svg)")
        self._apply_media("Image", path)
    def _upload_video(self):
        if not self._media_node:
            return
        path, _ = QFileDialog.getOpenFileName(self, "Upload video", "", "Videos (*.mp4 *.webm *.ogg *.mov *.m4v)")
        self._apply_media("Video", path)
    def _hint(self, t):
        l = QLabel(t); l.setObjectName("hint"); l.setWordWrap(True); l.setContentsMargins(12, 14, 12, 0)
        return l

    def _cat(self, t):
        l = QLabel("▾ " + t)
        l.setObjectName("cat")
        l.setFixedHeight(24)
        return l

    # ---- مواصفات الخصائص ----
    def _spec(self, n):
        c = n.cls
        data = [("Name", "Name", "name", None), ("ClassName", "ClassName", "ro", None)]
        out = []
        if c == "Folder":
            return [("Data", data)]
        if c == "ScreenGui":
            out.append(("Data", data))
            out.append(("Display", [("DisplaySize", "DisplaySize", "enum", list(DEVICES)),
                                    ("Width", "Width", "int", (100, 4000)), ("Height", "Height", "int", (100, 4000)),
                                    ("BackgroundColor3", "BackgroundColor3", "color", None),
                                    ("DisplayOrder", "DisplayOrder", "int", (-1000, 1000)),
                                    ("Responsive", "Enable Responsive Design", "bool", None),
                                    ("BreakpointPhone", "Phone breakpoint", "int", (240, 1200)),
                                    ("BreakpointTablet", "Tablet breakpoint", "int", (480, 2400)),
                                    ("IgnoreGuiInset", "IgnoreGuiInset", "bool", None),
                                    ("PlayImportedRuntime", "Run original imported page in Play/export", "bool", None),
                                    ("ResetOnSpawn", "ResetOnSpawn", "bool", None),
                                    ("ZIndexBehavior", "ZIndexBehavior", "enum", ["Sibling", "Global"])]))
            return out
        if c in MODIFIERS:
            out.append(("Data", data))
            m = {"UICorner": [("CornerRadius", "CornerRadius", "float", (0, 500))],
                 "UIStroke": [("Color", "Color", "color", None), ("Thickness", "Thickness", "float", (0, 50)),
                              ("Transparency", "Transparency", "float01", None)],
                 "UIGradient": [("Color0", "Color (start)", "color", None), ("Color1", "Color (end)", "color", None),
                                ("Rotation", "Rotation", "float", (-360, 360))],
                 "UIListLayout": [("FillDirection", "FillDirection", "enum", ["Vertical", "Horizontal"]),
                                  ("Padding", "Padding", "float", (0, 500)),
                                  ("Alignment", "Alignment", "enum", ["Start", "Center", "End"])],
                 "UIGridLayout": [(k, k, "float", (0, 2000)) for k in ("CellWidth", "CellHeight", "CellPaddingX", "CellPaddingY")],
                 "UITableLayout": [("FillDirection", "FillDirection", "enum", ["Vertical", "Horizontal"]), ("Padding", "Padding", "float", (0, 500))],
                 "UIPageLayout": [("Animated", "Animated", "bool", None), ("Circular", "Circular", "bool", None), ("TweenTime", "TweenTime", "float", (0, 30))],
                 "UIScale": [("Scale", "Scale", "float", (0.01, 10))],
                 "UIAspectRatioConstraint": [("AspectRatio", "AspectRatio", "float", (0.01, 100)), ("AspectType", "AspectType", "enum", ["FitWithinMaxSize", "ScaleWithParentSize"]), ("DominantAxis", "DominantAxis", "enum", ["Width", "Height"])],
                 "UISizeConstraint": [(k, k, "float", (0, 10000)) for k in ("MinWidth", "MinHeight", "MaxWidth", "MaxHeight")],
                 "UITextSizeConstraint": [(k, k, "int", (1, 500)) for k in ("MinTextSize", "MaxTextSize")],
                 "UIPadding": [(k, "Padding" + k, "float", (0, 500)) for k in ("Left", "Right", "Top", "Bottom")]}
            out.append(("Properties", m[c]))
            return out
        if c in ("ScreenSharing", "RemoteDesktop"):
            out.append(("Data", data))
            rows = [("ConsentRequired", "Require visible user approval", "bool", None),
                    ("ShowIndicator", "Show active sharing indicator", "bool", None)]
            if c == "ScreenSharing":
                rows += [("Source", "Source", "str", None), ("CaptureAudio", "Capture system audio when allowed", "bool", None),
                         ("Sharing", "Sharing active", "bool", None)]
            else:
                rows += [("Target", "Target device", "str", None),
                         ("RemoteMode", "Transport", "enum", ["WebRTC", "RustDesk bridge"]),
                         ("SignalUrl", "WebSocket signaling URL", "str", None),
                         ("RoomId", "Session / room ID", "str", None),
                         ("IceServers", "ICE servers JSON", "str", None),
                         ("SessionState", "Session state", "enum", ["Disconnected", "Requesting", "Connected", "Stopped"]),
                         ("Connected", "Connected", "bool", None), ("ControlMouse", "Allow mouse control", "bool", None),
                         ("ControlKeyboard", "Allow keyboard control", "bool", None)]
            out.append(("Safe session", rows))
            out.append(("Scripting", [("ActionHint", "Use Start / Stop / Request Control in your script", "ro", None)]))
            return out
        if c in SCRIPTS:
            out.append(("Data", data))
            if n.props.get("ImportedSource"):
                out.append(("Source file", [("ImportedSource", "Original path", "ro", None)]))
            out.append(("Execution", [("Enabled", "Run in Play / export", "bool", None)]))
            out.append(("Source", [("Source", "Source", "script", None)]))
            return out
        out.append(("Data", data))
        if c == "AudioPlayer" and not n.props.get("ShowControls"):
            # صوت نظيف: بدون موقع/حجم/ألوان — لأنه غير مرئي أصلاً
            out.append(("Sound  •  غير مرئي في التطبيق", [("Audio", "Audio file / URL", "str", None), ("AutoPlay", "Play when app starts", "bool", None),
                       ("Looped", "Looped", "bool", None), ("Volume", "Volume", "float01", None),
                       ("StartTime", "Start at (sec)", "float", (0, 360000)), ("EndTime", "End at (sec, 0=full)", "float", (0, 360000)),
                       ("ShowControls", "Show player UI (off = invisible)", "bool", None)]))
            return out
        appear = [("BackgroundColor3", "BackgroundColor3", "color", None),
                  ("BackgroundTransparency", "BackgroundTransparency", "float01", None),
                  ("Visible", "Visible", "bool", None), ("ZIndex", "ZIndex", "int", (-100, 1000)),
                  ("ClipsDescendants", "ClipsDescendants", "bool", None), ("Rotation", "Rotation", "float", (-360, 360))]
        if n.parent and n.parent.cls == "ScrollingFrame":
            appear.append(("Sticky", "Sticky inside ScrollingFrame", "bool", None))
        if c == "ProgressBar":
            appear.insert(1, ("FillColor3", "FillColor3", "color", None))
        out.append(("Appearance", appear))
        out.append(("Layout", [("Position", "Position", "udim2", None), ("Size", "Size", "udim2", None),
                               ("AnchorPoint", "AnchorPoint", "vec2", None),
                               ("LayoutOrder", "LayoutOrder", "int", (-1000, 1000))]))
        if c in ("Frame", "ScrollingFrame", "CanvasGroup", "PreviewScreen"):
            out.append(("Auto Layout / Components", [
                ("LayoutMode", "Layout mode", "enum", ["Absolute", "Vertical", "Horizontal", "Grid"]),
                ("ComponentName", "Component name", "str", None),
            ]))
        if c in TEXT_CLASSES:
            t = [("Text", "Text", "str", None), ("TextColor3", "TextColor3", "color", None),
                 ("TextSize", "TextSize", "int", (6, 200)), ("Font", "Font", "enum", FONTS),
                 ("Bold", "Bold", "bool", None), ("TextWrapped", "TextWrapped", "bool", None),
                 ("TextScaled", "TextScaled", "bool", None), ("TextTransparency", "TextTransparency", "float01", None),
                 ("RichText", "RichText", "bool", None),
                 ("TextXAlignment", "TextXAlignment", "enum", ["Left", "Center", "Right"]),
                 ("TextYAlignment", "TextYAlignment", "enum", ["Top", "Center", "Bottom"])]
            if c == "TextBox":
                t.insert(1, ("PlaceholderText", "PlaceholderText", "str", None))
            out.append(("Text", t))
        if c in IMAGE_CLASSES:
            out.append(("Image", [("Image", "Image", "image", None),
                                  ("ScaleType", "ScaleType", "enum", ["Fit", "Crop", "Stretch"]),
                                  ("ImageTransparency", "ImageTransparency", "float01", None)]))
        if c == "TextButton":
            out.append(("Button Image", [("Image", "Upload image", "image", None),
                                          ("ScaleType", "Image fit", "enum", ["Fit", "Crop", "Stretch"]),
                                          ("ImageTransparency", "Image opacity", "float01", None)]))
        if c == "VideoFrame":
            out.append(("Video", [("Video", "Video file / URL", "str", None), ("Playing", "AutoPlay", "bool", None),
                                  ("Looped", "Looped", "bool", None), ("Muted", "🔇 Mute (video only, no sound)", "bool", None),
                                  ("Controls", "Show controls", "bool", None), ("Volume", "Volume", "float01", None),
                                  ("StartTime", "Start at (sec)", "float", (0, 360000)),
                                  ("EndTime", "End at (sec, 0=full)", "float", (0, 360000))]))
        if c == "AudioPlayer":
            out.append(("Audio", [("Audio", "Audio file / URL", "str", None), ("Title", "Title", "str", None),
                                  ("AutoPlay", "Play when app starts", "bool", None), ("Looped", "Looped", "bool", None),
                                  ("Volume", "Volume", "float01", None),
                                  ("StartTime", "Start at (sec)", "float", (0, 360000)),
                                  ("EndTime", "End at (sec, 0=full)", "float", (0, 360000)),
                                  ("ShowControls", "Show player UI (off = invisible)", "bool", None),
                                  ("AccentColor3", "AccentColor3", "color", None), ("TextColor3", "TextColor3", "color", None)]))
        if c == "WebView":
            out.append(("Web", [("Url", "Url", "str", None)]))
        if c == "ScrollingFrame":
            out.append(("Scrolling", [("CanvasHeight", "CanvasHeight (0 = auto)", "int", (0, 100000)),
                                       ("ScrollingEnabled", "Enable scrolling", "bool", None),
                                       ("ScrollBarThickness", "Scroll bar width", "int", (2, 32)),
                                       ("ScrollBarColor", "Scroll bar thumb color", "color", None),
                                       ("ScrollBarTrackColor", "Scroll bar track color", "color", None)]))
            out.append(("Pinned content", [("StickyHint", "Select a child and enable Sticky to keep it visible", "ro", None)]))
        if c == "TextBox":
            out.append(("Input", [("MultiLine", "MultiLine", "bool", None)]))
        if c in ("Slider", "ProgressBar"):
            out.append(("Data", [("Value", "Value (0-100)", "float", (0, 100))]))
        if c == "Toggle":
            out.append(("Data", [("Checked", "Checked", "bool", None)]))
        if c in CLICKABLE:
            out.append(("Behavior", [("Action", "OnClick", "enum", ACTIONS), ("ActionValue", "Value", "str", None)]))
        return out

    # ---- بناء الصفوف ----
    def _row(self, n, key, label, kind, opt):
        w = QWidget()
        w.setFixedHeight(30)
        h = QHBoxLayout(w)
        h.setContentsMargins(10, 2, 8, 2)
        h.setSpacing(4)
        lab = QLabel(label)
        lab.setFixedWidth(128)
        lab.setToolTip(label)
        h.addWidget(lab)
        get = (lambda: n.name) if key == "Name" else (lambda: n.props.get(key))

        def commit(val):
            self.edited.emit(n, key)  # قبل التعديل (للتراجع)
            if key == "Name":
                n.name = self.project.unique_name(val) if val != n.name and self.project.find(val) else val
            else:
                n.props[key] = val
            self.edited.emit(n, "!" + key)

        if kind == "ro":
            shown_cls = "Script Host" if n.cls == "LocalScript" else n.cls
            v = QLabel(shown_cls); v.setObjectName("hint"); h.addWidget(v, 1)
        elif kind in ("str", "name"):
            e = QLineEdit(str(get()))
            e.editingFinished.connect(lambda e=e: e.text() != str(get()) and commit(e.text()))
            h.addWidget(e, 1)
        elif kind in ("int", "float", "float01"):
            lo, hi = (0, 1) if kind == "float01" else opt
            s = _spin(get() if get() is not None else 0, lo, hi, 0 if kind == "int" else 2,
                      0.05 if kind == "float01" else 1)
            s.valueChanged.connect(lambda v, k=kind: commit(int(v) if k == "int" else round(v, 3)))
            h.addWidget(s, 1)
        elif kind == "bool":
            c = QCheckBox()
            c.setChecked(bool(get()))
            c.toggled.connect(commit)
            h.addWidget(c)
            h.addStretch()
        elif kind == "color":
            b = ColorButton(get())
            b.colorChanged.connect(commit)
            h.addWidget(b, 1)
        elif kind == "enum":
            cb = QComboBox()
            cb.addItems(opt)
            cb.setCurrentText(str(get()))
            cb.currentTextChanged.connect(lambda t: commit(t))
            h.addWidget(cb, 1)
        elif kind in ("udim2", "vec2"):
            vals = list(get())
            spins = []
            tips = ["Scale X", "Offset X", "Scale Y", "Offset Y"] if kind == "udim2" else ["X", "Y"]
            for i, v in enumerate(vals):
                is_scale = kind == "vec2" or i in (0, 2)
                s = _spin(v, -10, 10, 2, 0.05) if is_scale else _spin(v, -9999, 9999, 1)
                s.setToolTip(tips[i])
                spins.append(s)
                h.addWidget(s, 1)

            def upd(_=None, spins=spins):
                commit([round(x.value(), 3) for x in spins])
            for s in spins:
                s.valueChanged.connect(upd)
        elif kind == "image":
            e = QLineEdit(str(get() or ""))
            e.editingFinished.connect(lambda e=e: commit(e.text()))
            b = QToolButton(); b.setText("…")

            def pick(e=e):
                p, _ = QFileDialog.getOpenFileName(self, "Image", "", "Images (*.png *.jpg *.jpeg *.webp *.bmp *.gif *.svg)")
                if p:
                    e.setText(p); commit(p)
            b.clicked.connect(pick)
            h.addWidget(e, 1); h.addWidget(b)
        elif kind == "script":
            b = QPushButton("Open Script Editor")
            b.clicked.connect(lambda: self.openScript.emit(n))
            h.addWidget(b, 1)
        return w

    def refresh_values(self):
        """يعيد بناء اللوحة بعد سحب/تغيير حجم من منطقة التصميم."""
        if self.node:
            self.show_node(self.node, self.project)


# ======================= Toolbox =======================
TOOLBOX = [
    ("Containers", ["Frame", "ScrollingFrame", "CanvasGroup", "PreviewScreen", "ScreenSharing", "RemoteDesktop"]),
    ("Text", ["TextLabel", "TextButton", "TextBox"]),
    ("Media & Web", ["ImageLabel", "ImageButton", "VideoFrame", "AudioPlayer", "WebView"]),
    ("Widgets", ["Toggle", "Slider", "ProgressBar", "Dropdown"]),
    ("Modifiers", ["UICorner", "UIStroke", "UIGradient", "UIListLayout", "UIGridLayout", "UITableLayout", "UIPageLayout", "UIPadding", "UIScale", "UIAspectRatioConstraint", "UISizeConstraint", "UITextSizeConstraint"]),
    ("Scripts", ["LocalScript"]),
]


class Toolbox(QWidget):
    insert = Signal(str)

    def __init__(self):
        super().__init__()
        v = QVBoxLayout(self)
        v.setContentsMargins(6, 6, 6, 6)
        self.search = QLineEdit()
        self.search.setPlaceholderText("Search…  ابحث")
        self.search.textChanged.connect(self._filter)
        v.addWidget(self.search)
        sc = QScrollArea(); sc.setWidgetResizable(True); sc.setFrameShape(QFrame.NoFrame)
        sc.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        body = QWidget(); bl = QVBoxLayout(body); bl.setContentsMargins(0, 4, 0, 0); bl.setSpacing(2)
        self.buttons = []
        self.cats = []
        for cat, items in TOOLBOX:
            lab = QLabel(cat); lab.setObjectName("cat")
            bl.addWidget(lab)
            grid_w = QWidget(); g = QGridLayout(grid_w); g.setContentsMargins(0, 2, 0, 6); g.setSpacing(2)
            for i, cls in enumerate(items):
                b = QToolButton()
                b.setIcon(theme.class_icon(cls, 30))
                b.setIconSize(QSize(30, 30))
                display_names = {"ScrollingFrame": "Scrolling", "PreviewScreen": "Screen", "ScreenSharing": "Screen Share", "RemoteDesktop": "Remote Desktop", "ImageButton": "ImgButton", "ProgressBar": "Progress", "UIListLayout": "UIList",
                           "UIGridLayout": "UIGrid", "UIAspectRatioConstraint": "Aspect",
                           "UITextSizeConstraint": "TextSize", "UISizeConstraint": "SizeLimit",
                           "UIGradient": "UIGradient", "LocalScript": "Script Host",
                           "AudioPlayer": "Sound", "VideoFrame": "Video", "WebView": "Web"}
                b.setText(display_names.get(cls, cls))
                b.setToolButtonStyle(Qt.ToolButtonTextUnderIcon)
                b.setFixedSize(80, 62)
                b.setToolTip("Insert Script Host" if cls == "LocalScript" else f"Insert {cls}")
                b.clicked.connect(lambda _=False, c=cls: self.insert.emit(c))
                g.addWidget(b, i // 2, i % 2)
                self.buttons.append((cls, b))
            bl.addWidget(grid_w)
            self.cats.append((lab, grid_w, items))
        bl.addStretch()
        sc.setWidget(body)
        v.addWidget(sc, 1)
        tip = QLabel("انقر لإدراج العنصر داخل العنصر المحدد")
        tip.setObjectName("hint"); tip.setWordWrap(True)
        v.addWidget(tip)

    def _filter(self, q):
        q = q.lower().strip()
        for cls, b in self.buttons:
            shown = "script host" if cls == "LocalScript" else cls.lower()
            b.setVisible(q in shown or q in cls.lower())
        for lab, gw, items in self.cats:
            vis = any(q in (("script host" if c == "LocalScript" else c.lower())) or q in c.lower() for c in items)
            lab.setVisible(vis); gw.setVisible(vis)


# ======================= Output =======================
class Output(QPlainTextEdit):
    def __init__(self):
        super().__init__()
        self.setReadOnly(True)
        self.setMaximumBlockCount(2000)
        self.setStyleSheet("QPlainTextEdit{font-family:Consolas,'DejaVu Sans Mono',monospace;font-size:12px;}")

    def log(self, text, level="info"):
        col = {"info": theme.TEXT, "warn": theme.WARN, "error": theme.BAD, "ok": theme.GOOD, "dim": theme.MUTED}[level]
        self.appendHtml(f'<span style="color:{col}">{html.escape(str(text))}</span>')
        self.verticalScrollBar().setValue(self.verticalScrollBar().maximum())
