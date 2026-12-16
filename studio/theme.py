"""ثيم داكن احترافي لمحرر GUI Studio."""
from PySide6.QtCore import Qt, QRectF
from pathlib import Path
from PySide6.QtGui import QIcon, QPixmap, QPainter, QColor, QFont

BG = "#11151D"        # مساحة عمل داكنة مريحة
PANEL = "#181E29"
TITLE = "#202938"
BORDER = "#2E394A"
INPUT = "#222C3B"
TEXT = "#E7EDF6"
MUTED = "#9AA8BB"
ACCENT = "#53A7FF"
SEL = "#174A7E"
HOVER = "#2A3749"
GOOD = "#4ADE80"
WARN = "#FBBF24"
BAD = "#F87171"

ICON_COLORS = {
    "ScreenGui": "#7DD3FC", "Frame": "#60A5FA", "ScrollingFrame": "#818CF8", "TextLabel": "#A5B4FC",
    "TextButton": "#34D399", "TextBox": "#FBBF24", "ImageLabel": "#F472B6", "ImageButton": "#FB7185",
    "Toggle": "#2DD4BF", "Slider": "#38BDF8", "ProgressBar": "#4ADE80", "Dropdown": "#C084FC",
    "UICorner": "#FDBA74", "UIStroke": "#FDBA74", "UIGradient": "#FDBA74", "UIListLayout": "#FDBA74",
    "UIPadding": "#FDBA74", "LocalScript": "#86EFAC",
}
GLYPHS = {
    "ScreenGui": "▭", "Frame": "▢", "ScrollingFrame": "☰", "TextLabel": "T", "TextButton": "▣",
    "TextBox": "I", "ImageLabel": "▨", "ImageButton": "◪", "Toggle": "☑", "Slider": "⊶",
    "ProgressBar": "▰", "Dropdown": "▾", "UICorner": "◜", "UIStroke": "◻", "UIGradient": "◐",
    "UIListLayout": "≣", "UIPadding": "⬚", "LocalScript": "≫", "Folder": "▱",
}
_cache = {}


ASSET_ICONS = {
    "frame_tool": "tools/frame-tool.png", "button_tool": "tools/button-tool.png",
    "image_tool": "tools/image-upload-tool.png", "play_tool": "tools/play-tool.png",
}

CLASS_ICON = {"ScreenGui": "screen", "Frame": "frame", "ScrollingFrame": "scroll", "CanvasGroup": "canvasgroup", "PreviewScreen": "previewscreen", "ScreenSharing": "screensharing", "RemoteDesktop": "remotedesktop",
              "TextLabel": "text", "TextButton": "button", "TextBox": "textbox", "ImageLabel": "image",
              "ImageButton": "imagebutton", "VideoFrame": "video", "AudioPlayer": "audio", "WebView": "browser", "Toggle": "toggle", "Slider": "slider",
              "ProgressBar": "progress", "Dropdown": "dropdown", "UICorner": "corner", "UIStroke": "stroke",
              "UIGradient": "gradient", "UIListLayout": "list", "UIPadding": "padding", "LocalScript": "script"}


def glyph_icon(glyph, color="#E4E4E7", size=28, bg=None):
    from . import icons
    if icons.has(glyph):
        return icons.icon(glyph, size)
    key = (glyph, color, size, bg)
    if key in _cache:
        return _cache[key]
    asset = ASSET_ICONS.get(glyph)
    if asset:
        path = Path(__file__).resolve().parent.parent / "assets" / asset
        if path.is_file():
            icon = QIcon(str(path))
            _cache[key] = icon
            return icon
    pm = QPixmap(size * 2, size * 2)
    pm.fill(Qt.transparent)
    p = QPainter(pm)
    p.setRenderHint(QPainter.Antialiasing)
    p.setRenderHint(QPainter.TextAntialiasing)
    if bg:
        p.setBrush(QColor(bg)); p.setPen(Qt.NoPen)
        p.drawRoundedRect(QRectF(0, 0, size * 2, size * 2), size * .35, size * .35)
    p.setPen(QColor(color))
    f = QFont("Segoe UI Symbol")
    f.setPixelSize(int(size * 1.35))
    p.setFont(f)
    p.drawText(QRectF(0, 0, size * 2, size * 2), Qt.AlignCenter, glyph)
    p.end()
    pm.setDevicePixelRatio(2)
    ic = QIcon(pm)
    _cache[key] = ic
    return ic


def class_icon(cls, size=16):
    from . import icons
    name = CLASS_ICON.get(cls)
    if name and icons.has(name):
        return icons.icon(name, size)
    return glyph_icon(GLYPHS.get(cls, "▢"), ICON_COLORS.get(cls, TEXT), size)


QSS = f"""
* {{ font-family: 'Segoe UI', 'Noto Sans', Arial; font-size: 12px; color: {TEXT}; }}
QMainWindow, QDialog {{ background: {BG}; }}
QWidget#ribbonBody {{ background: {TITLE}; border-bottom: 1px solid {BORDER}; }}
QMenuBar {{ background: {PANEL}; }}
QToolTip {{ background: #111113; color: {TEXT}; border: 1px solid {BORDER}; padding: 4px; }}

QTabBar#ribbonTabs {{ background: {PANEL}; }}
QTabBar#ribbonTabs::tab {{ background: transparent; padding: 7px 16px; margin: 0; border: 0;
    color: {MUTED}; font-size: 12px; }}
QTabBar#ribbonTabs::tab:selected {{ color: white; border-bottom: 2px solid {ACCENT}; background: {TITLE}; }}
QTabBar#ribbonTabs::tab:hover:!selected {{ color: {TEXT}; background: {HOVER}; }}

QFrame#group {{ border: 0; border-right: 1px solid {BORDER}; }}
QLabel#groupLabel {{ color: {MUTED}; font-size: 10px; padding: 0 0 2px 0; }}
QToolButton {{ background: transparent; border: 1px solid transparent; border-radius: 4px; padding: 3px 6px;
    color: {TEXT}; font-size: 11px; }}
QToolButton:hover {{ background: {HOVER}; border-color: {BORDER}; }}
QToolButton:pressed, QToolButton:checked {{ background: {SEL}; border-color: {ACCENT}; }}
QToolButton:disabled {{ color: #666; }}
QToolButton#playBtn {{ color: {GOOD}; font-weight: 600; }}

QDockWidget {{ titlebar-close-icon: none; color: {TEXT}; font-weight: 600; }}
QDockWidget::title {{ background: {TITLE}; padding: 6px 10px; border-bottom: 1px solid {BORDER}; text-align: left; }}
QDockWidget > QWidget {{ background: {PANEL}; }}
QMainWindow::separator {{ background: {BG}; width: 3px; height: 3px; }}
QMainWindow::separator:hover {{ background: {ACCENT}; }}

QTreeWidget, QListWidget, QPlainTextEdit, QTextEdit {{ background: {PANEL}; border: 0; outline: 0;
    selection-background-color: {SEL}; selection-color: white; }}
QTreeWidget::item {{ padding: 2px 0; }}
QTreeWidget::item:hover {{ background: {HOVER}; }}
QTreeWidget::item:selected {{ background: {SEL}; color: white; }}
QTreeWidget::branch {{ background: transparent; }}

QLineEdit, QSpinBox, QDoubleSpinBox, QComboBox {{ background: {INPUT}; border: 1px solid {BORDER};
    border-radius: 3px; padding: 3px 5px; min-height: 18px; selection-background-color: {ACCENT}; }}
QLineEdit:focus, QSpinBox:focus, QDoubleSpinBox:focus, QComboBox:focus {{ border: 1px solid {ACCENT}; }}
QSpinBox::up-button, QSpinBox::down-button, QDoubleSpinBox::up-button, QDoubleSpinBox::down-button {{ width: 0; }}
QComboBox::drop-down {{ border: 0; width: 18px; }}
QComboBox QAbstractItemView {{ background: {INPUT}; border: 1px solid {BORDER}; selection-background-color: {SEL}; }}
QCheckBox::indicator {{ width: 14px; height: 14px; border: 1px solid {BORDER}; border-radius: 3px; background: {INPUT}; }}
QCheckBox::indicator:checked {{ background: {ACCENT}; border-color: {ACCENT}; }}

QPushButton {{ background: {INPUT}; border: 1px solid {BORDER}; border-radius: 4px; padding: 5px 12px; }}
QPushButton:hover {{ background: {HOVER}; }}
QPushButton#primary {{ background: {ACCENT}; border: 0; color: white; font-weight: 600; }}
QPushButton#colorBtn {{ text-align: left; padding: 3px 6px; }}

QTabWidget::pane {{ border: 0; background: {BG}; }}
QTabWidget#docs > QTabBar::tab {{ background: {PANEL}; padding: 7px 14px; border-right: 1px solid {BORDER};
    color: {MUTED}; }}
QTabWidget#docs > QTabBar::tab:selected {{ background: {BG}; color: white; border-top: 2px solid {ACCENT}; }}
QTabBar::close-button {{ subcontrol-position: right; }}

QScrollBar:vertical {{ background: transparent; width: 10px; margin: 0; }}
QScrollBar::handle:vertical {{ background: #4A4A52; border-radius: 4px; min-height: 24px; }}
QScrollBar::handle:vertical:hover {{ background: #5C5C66; }}
QScrollBar:horizontal {{ background: transparent; height: 10px; }}
QScrollBar::handle:horizontal {{ background: #4A4A52; border-radius: 4px; min-width: 24px; }}
QScrollBar::add-line, QScrollBar::sub-line {{ width: 0; height: 0; }}

QStatusBar {{ background: {PANEL}; color: {MUTED}; border-top: 1px solid {BORDER}; }}
QStatusBar QLabel {{ color: {MUTED}; padding: 0 8px; }}
QMenu {{ background: {PANEL}; border: 1px solid {BORDER}; padding: 4px; }}
QMenu::item {{ padding: 5px 24px; border-radius: 3px; }}
QMenu::item:selected {{ background: {SEL}; }}
QMenu::separator {{ height: 1px; background: {BORDER}; margin: 4px 6px; }}
QLabel#cat {{ background: {TITLE}; color: {TEXT}; font-weight: 600; padding: 4px 8px; }}
QLabel#hint {{ color: {MUTED}; }}
QScrollArea {{ background: {PANEL}; border: 0; }}
QScrollArea > QWidget > QWidget {{ background: {PANEL}; }}
QSplitter::handle {{ background: {BG}; }}
"""
