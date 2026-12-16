"""محرر السكربتات (JavaScript) مع ترقيم الأسطر وتلوين الكود."""
import re
from PySide6.QtCore import Qt, QRect, QSize, Signal
from PySide6.QtGui import (QColor, QPainter, QSyntaxHighlighter, QTextCharFormat, QFont, QTextFormat)
from PySide6.QtWidgets import (QPlainTextEdit, QWidget, QTextEdit, QComboBox, QHBoxLayout,
                               QVBoxLayout, QLabel, QDialog, QGridLayout, QPushButton, QScrollArea)
from . import theme

LANGUAGES = ["JavaScript"]
SOURCE_LANGUAGES = ["JavaScript", "TypeScript", "Python", "Lua", "HTML", "CSS", "JSON", "Java",
             "C#", "C", "C++", "Go", "Rust", "PHP", "Ruby", "Kotlin", "Swift", "SQL", "Shell", "Dart", "PowerShell", "Objective-C", "R", "MATLAB", "XML", "YAML", "Markdown", "GraphQL", "Dockerfile"]
LANGUAGE_KEYWORDS = {
    "JavaScript": "const let var function return if else for while break continue new this true false null undefined async await try catch throw switch case default class typeof of in",
    "TypeScript": "const let var function return if else for while break continue new this true false null undefined async await try catch throw switch case default class interface type enum public private readonly",
    "Python": "def class return if elif else for while break continue import from as with try except finally raise pass lambda True False None async await yield self",
    "Lua": "local function return if then else elseif end for while repeat until break true false nil and or not in do",
    "HTML": "doctype html head body div span button input img video script style class id",
    "CSS": "color background display position flex grid width height margin padding border font transform hover focus",
    "JSON": "true false null",
    "Java": "public private protected class static void int double boolean new return if else for while import package this null true false",
    "C#": "public private protected class static void int string bool new return if else for while using namespace this null true false async await",
    "C": "int char float double void return if else for while do break continue struct typedef include define const static",
    "C++": "int char float double void return if else for while do break continue class struct public private virtual template namespace using",
    "Go": "func package import return if else for range break continue var const type struct interface go defer map chan true false nil",
    "Rust": "fn let mut pub use mod struct enum impl trait match if else loop while for return self Self true false async await",
    "PHP": "function class public private protected static return if else foreach while echo new namespace use true false null",
    "Ruby": "def class module end return if else elsif unless while do for in puts self true false nil require",
    "Kotlin": "fun val var class object interface return if else when for while break continue suspend null true false package import",
    "Swift": "func let var class struct enum protocol return if else guard switch case for while break self Self nil true false import",
    "SQL": "select from where insert into update set delete create table join left right inner on as group by order having limit null",
    "Shell": "if then else fi for while do done function case esac echo export local return source",
    "Dart": "abstract as assert async await break case catch class const continue default do else enum extends false final finally for if implements import in is late new null return static super switch this throw true try var void while with yield",
    "PowerShell": "function param begin process end if else elseif foreach for while do until switch return throw try catch finally class enum using true false null",
    "Objective-C": "interface implementation protocol property synthesize nonatomic strong weak readonly copy class self super nil YES NO if else return void int BOOL NSString",
    "R": "function if else repeat while for in next break TRUE FALSE NULL NA library require return print data.frame",
    "MATLAB": "function end if elseif else for parfor while switch case otherwise try catch return classdef properties methods",
    "XML": "xml version encoding xmlns",
    "YAML": "true false null yes no",
    "Markdown": "TODO NOTE WARNING",
    "GraphQL": "query mutation subscription type input enum interface union scalar schema fragment on true false null",
    "Dockerfile": "FROM RUN CMD LABEL EXPOSE ENV ADD COPY ENTRYPOINT VOLUME USER WORKDIR ARG ONBUILD STOPSIGNAL HEALTHCHECK SHELL"
}


LANGUAGE_BADGES = {
    "JavaScript": ("JS", "#F7DF1E", "#202020"), "TypeScript": ("TS", "#3178C6", "#FFFFFF"),
    "Python": ("PY", "#3776AB", "#FFFFFF"), "Lua": ("LUA", "#2C2D72", "#FFFFFF"),
    "HTML": ("5", "#E34F26", "#FFFFFF"), "CSS": ("CSS", "#1572B6", "#FFFFFF"),
    "JSON": ("{}", "#555555", "#FFFFFF"), "Java": ("J", "#E76F00", "#FFFFFF"),
    "C#": ("C#", "#68217A", "#FFFFFF"), "C": ("C", "#555555", "#FFFFFF"),
    "C++": ("C++", "#00599C", "#FFFFFF"), "Go": ("GO", "#00ADD8", "#10202A"),
    "Rust": ("RS", "#CE422B", "#FFFFFF"), "PHP": ("PHP", "#777BB4", "#FFFFFF"),
    "Ruby": ("RB", "#CC342D", "#FFFFFF"), "Kotlin": ("KT", "#7F52FF", "#FFFFFF"),
    "Swift": ("SW", "#F05138", "#FFFFFF"), "SQL": ("SQL", "#4479A1", "#FFFFFF"),
    "Shell": ("$", "#4EAA25", "#FFFFFF"), "Dart": ("D", "#0175C2", "#FFFFFF"),
    "PowerShell": ("PS", "#012456", "#FFFFFF"), "Objective-C": ("OC", "#438EFF", "#FFFFFF"),
    "R": ("R", "#276DC3", "#FFFFFF"), "MATLAB": ("M", "#0076A8", "#FFFFFF"),
    "XML": ("XML", "#E37933", "#FFFFFF"), "YAML": ("YML", "#CB171E", "#FFFFFF"),
    "Markdown": ("MD", "#083FA1", "#FFFFFF"), "GraphQL": ("GQL", "#E10098", "#FFFFFF"),
    "Dockerfile": ("DOCK", "#2496ED", "#FFFFFF"),
}

class LanguagePicker(QDialog):
    """Visual language chooser with a compact logo-style badge per language."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Choose Script Language")
        self.setMinimumSize(610, 480)
        self.selected_language = None
        outer = QVBoxLayout(self)
        title = QLabel("Choose a language for Script Host")
        title.setStyleSheet("font-size:18px;font-weight:700;padding:8px;")
        outer.addWidget(title)
        note = QLabel("JavaScript runs in Play Here/export. A Script Host inside a button runs on click; use parent or gui.parent, gui.close(), and gui.minimize(). Other imported languages remain readable only.")
        note.setWordWrap(True); note.setStyleSheet("color:#9AA8BB;padding:0 8px 8px;")
        outer.addWidget(note)
        scroll = QScrollArea(); scroll.setWidgetResizable(True)
        body = QWidget(); grid = QGridLayout(body); grid.setSpacing(8)
        for i, lang in enumerate(LANGUAGES):
            badge, bg, fg = LANGUAGE_BADGES.get(lang, (lang[:3].upper(), "#526174", "#FFFFFF"))
            card = QPushButton(f"{badge}   {lang}")
            card.setMinimumHeight(54)
            card.setStyleSheet(f"QPushButton{{text-align:left;padding:10px;border:1px solid #354255;border-radius:8px;background:#1A2230;color:#E7EDF6;font-weight:600;}} QPushButton:hover{{background:#24364C;border-color:#53A7FF;}} QPushButton::before{{}}")
            card.setToolTip(f"Create a Script Host using {lang}")
            card.clicked.connect(lambda checked=False, name=lang: self._choose(name))
            # Badge-like icon drawn as the button icon, using a tiny colored pixmap.
            from PySide6.QtGui import QPixmap, QPainter
            from PySide6.QtCore import Qt
            from PySide6.QtGui import QColor, QFont
            pm = QPixmap(36, 36); pm.fill(Qt.transparent)
            painter = QPainter(pm); painter.setRenderHint(QPainter.Antialiasing)
            painter.setPen(Qt.NoPen); painter.setBrush(QColor(bg)); painter.drawRoundedRect(0,0,36,36,7,7)
            painter.setPen(QColor(fg)); font = QFont("Segoe UI", 8); font.setBold(True); painter.setFont(font)
            painter.drawText(pm.rect(), Qt.AlignCenter, badge); painter.end()
            from PySide6.QtGui import QIcon
            card.setIcon(QIcon(pm)); card.setIconSize(QSize(36,36))
            grid.addWidget(card, i // 3, i % 3)
        scroll.setWidget(body); outer.addWidget(scroll, 1)
        cancel = QPushButton("Cancel"); cancel.clicked.connect(self.reject)
        outer.addWidget(cancel)
    def _choose(self, language):
        self.selected_language = language
        self.accept()


class JsHighlighter(QSyntaxHighlighter):
    def __init__(self, doc, language="JavaScript"):
        super().__init__(doc)

        def fmt(color, bold=False, italic=False):
            f = QTextCharFormat(); f.setForeground(QColor(color)); f.setFontItalic(italic)
            if bold: f.setFontWeight(QFont.Bold)
            return f
        self._fmt = fmt
        self.set_language(language)

    def set_language(self, language):
        words = LANGUAGE_KEYWORDS.get(language, LANGUAGE_KEYWORDS["JavaScript"]).split()
        comment = r"#[^\n]*" if language in ("Python", "Ruby", "Shell", "Lua") else (
            r"--[^\n]*" if language == "SQL" else r"//[^\n]*")
        self.rules = [
            (re.compile(r"\b\d+(\.\d+)?\b"), self._fmt("#F2A36B")),
            (re.compile(r"\b(" + "|".join(map(re.escape, words)) + r")\b"), self._fmt("#C792EA", True)),
            (re.compile(r"\b(gui|print|console|document|window)\b"), self._fmt("#7DD3FC")),
            (re.compile(r"\.(\w+)\s*(?=\()"), self._fmt("#82AAFF")),
            (re.compile(r"(\"[^\"\\]*(\\.[^\"\\]*)*\"|'[^'\\]*(\\.[^'\\]*)*'|`[^`]*`)"), self._fmt("#C3E88D")),
            (re.compile(comment), self._fmt("#6B7280", italic=True)),
        ]
        self.rehighlight()

    def highlightBlock(self, text):
        for rx, f in self.rules:
            for m in rx.finditer(text):
                self.setFormat(m.start(), m.end() - m.start(), f)


class _Gutter(QWidget):
    def __init__(self, ed):
        super().__init__(ed)
        self.ed = ed

    def sizeHint(self):
        return QSize(self.ed.gutter_width(), 0)

    def paintEvent(self, e):
        self.ed.paint_gutter(e)


class CodeEditor(QPlainTextEdit):
    def __init__(self, node):
        super().__init__()
        self.node = node
        f = QFont("Consolas"); f.setStyleHint(QFont.Monospace); f.setPixelSize(14)
        self.setFont(f)
        self.setTabStopDistance(self.fontMetrics().horizontalAdvance(" ") * 2)
        self.setLineWrapMode(QPlainTextEdit.NoWrap)
        self.setStyleSheet(f"QPlainTextEdit{{background:#1E1E22;color:#E4E4E7;border:0;}}")
        self.gutter = _Gutter(self)
        self.blockCountChanged.connect(lambda _: self.setViewportMargins(self.gutter_width(), 0, 0, 0))
        self.updateRequest.connect(self._upd)
        self.cursorPositionChanged.connect(self._hl)
        self.setViewportMargins(self.gutter_width(), 0, 0, 0)
        self.setPlainText(node.props.get("Source", ""))
        self.hl = JsHighlighter(self.document(), node.props.get("Language", "JavaScript"))
        self._hl()

    def set_language(self, language):
        self.hl.set_language(language)

    def gutter_width(self):
        return 14 + self.fontMetrics().horizontalAdvance("9") * max(2, len(str(self.blockCount())))

    def _upd(self, rect, dy):
        if dy:
            self.gutter.scroll(0, dy)
        else:
            self.gutter.update(0, rect.y(), self.gutter.width(), rect.height())

    def resizeEvent(self, e):
        super().resizeEvent(e)
        cr = self.contentsRect()
        self.gutter.setGeometry(QRect(cr.left(), cr.top(), self.gutter_width(), cr.height()))

    def paint_gutter(self, ev):
        p = QPainter(self.gutter)
        p.fillRect(ev.rect(), QColor("#232326"))
        b = self.firstVisibleBlock()
        top = round(self.blockBoundingGeometry(b).translated(self.contentOffset()).top())
        cur = self.textCursor().blockNumber()
        while b.isValid() and top <= ev.rect().bottom():
            bottom = top + round(self.blockBoundingRect(b).height())
            if b.isVisible() and bottom >= ev.rect().top():
                p.setPen(QColor("#E4E4E7" if b.blockNumber() == cur else "#6B7280"))
                p.drawText(0, top, self.gutter.width() - 8, self.fontMetrics().height(), Qt.AlignRight,
                           str(b.blockNumber() + 1))
            b = b.next(); top = bottom

    def _hl(self):
        sel = QTextEdit.ExtraSelection()
        sel.format.setBackground(QColor(255, 255, 255, 14))
        sel.format.setProperty(QTextFormat.FullWidthSelection, True)
        sel.cursor = self.textCursor(); sel.cursor.clearSelection()
        self.setExtraSelections([sel])


class ScriptDocument(QWidget):
    """تبويب سكربت مع محدد لغة؛ الكود يبقى محفوظاً ضمن المشروع."""
    languageChanged = Signal(str)

    def __init__(self, node):
        super().__init__()
        self.node = node
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        top = QHBoxLayout()
        top.setContentsMargins(10, 6, 10, 6)
        top.addWidget(QLabel("Language"))
        self.language = QComboBox()
        self.language.addItems(SOURCE_LANGUAGES)
        current = node.props.get("Language", "JavaScript")
        self.language.setCurrentText(current if current in LANGUAGES else "JavaScript")
        top.addWidget(self.language)
        top.addWidget(QLabel("Source is stored in the project. JavaScript runs in Play/export; Script Host inside a button runs on click."))
        top.addStretch(1)
        layout.addLayout(top)
        self.code = CodeEditor(node)
        layout.addWidget(self.code, 1)
        self.language.currentTextChanged.connect(self.languageChanged.emit)
    def set_language(self, name):
        self.code.set_language(name)
