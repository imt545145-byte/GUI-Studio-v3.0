"""قارئات ثابتة (بدون تشغيل الكود): تقرأ ملفات الواجهة بلغات مختلفة وتنتج IR موحّد.
Qt Designer (.ui) • C# WinForms (.Designer.cs) • Java Swing • Python (Tkinter/PyQt/PySide) • Android XML • XAML • JavaFX FXML"""
import ast
import re
import xml.etree.ElementTree as ET
from pathlib import Path

from .uibuild import ir


def _read(p):
    return Path(p).read_text(encoding="utf-8", errors="replace")


def _loc(tag):
    return tag.split("}")[-1]


def _attrs(el):
    return {_loc(k): v for k, v in el.attrib.items()}


def _color(c):
    """يحوّل صيغ الألوان الشائعة إلى #RRGGBB."""
    if not c:
        return None
    c = str(c).strip().strip("'\"")
    m = re.match(r"^#([0-9a-fA-F]{8})$", c)
    if m:                       # AARRGGBB (Android/XAML)
        return "#" + m.group(1)[2:].upper()
    if re.match(r"^#[0-9a-fA-F]{6}$", c):
        return c.upper()
    if re.match(r"^#[0-9a-fA-F]{3}$", c):
        return "#" + "".join(ch * 2 for ch in c[1:]).upper()
    m = re.match(r"rgba?\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)", c)
    if m:
        return "#%02X%02X%02X" % tuple(int(x) for x in m.groups())
    NAMES = {"red": "#FF0000", "green": "#008000", "blue": "#0000FF", "white": "#FFFFFF", "black": "#000000", "gray": "#808080", "grey": "#808080",
             "yellow": "#FFFF00", "orange": "#FFA500", "purple": "#800080", "pink": "#FFC0CB", "cyan": "#00FFFF", "lightgray": "#D3D3D3",
             "lightgrey": "#D3D3D3", "darkgray": "#A9A9A9", "darkblue": "#00008B", "lightblue": "#ADD8E6", "lightgreen": "#90EE90", "transparent": None,
             "crimson": "#DC143C", "teal": "#008080", "navy": "#000080", "gold": "#FFD700", "silver": "#C0C0C0", "dodgerblue": "#1E90FF", "tomato": "#FF6347",
             "steelblue": "#4682B4", "whitesmoke": "#F5F5F5", "lightyellow": "#FFFFE0", "salmon": "#FA8072", "coral": "#FF7F50", "violet": "#EE82EE"}
    return NAMES.get(c.lower().split(".")[-1].replace("lightgoldenrodyellow", "lightyellow"))


def _num(v, default=None):
    try:
        return float(re.match(r"-?[\d.]+", str(v).strip()).group(0))
    except Exception:
        return default


# ====================== Qt Designer .ui ======================
QT_KIND = {"QPushButton": "button", "QToolButton": "button", "QCommandLinkButton": "button", "QLabel": "label", "QLineEdit": "input",
           "QTextEdit": "textarea", "QPlainTextEdit": "textarea", "QTextBrowser": "textarea", "QCheckBox": "toggle", "QRadioButton": "toggle",
           "QComboBox": "dropdown", "QFontComboBox": "dropdown", "QSlider": "slider", "QDial": "slider", "QProgressBar": "progress",
           "QSpinBox": "input", "QDoubleSpinBox": "input", "QDateEdit": "input", "QTimeEdit": "input", "QDateTimeEdit": "input", "QGroupBox": "group",
           "QListWidget": "list", "QListView": "list", "QTableWidget": "list", "QTableView": "list", "QTreeWidget": "list", "QTreeView": "list",
           "QTabWidget": "tab", "QScrollArea": "scroll", "QFrame": "frame", "QWidget": "frame", "QStackedWidget": "frame", "QSplitter": "frame",
           "QLCDNumber": "label", "QCalendarWidget": "frame", "Line": "divider", "QDialogButtonBox": "frame"}


def _qt_prop(w, name):
    for p in w.findall("property"):
        if p.get("name") == name:
            return p
    return None


def parse_qt_ui(path):
    root = ET.fromstring(_read(path))
    top = root.find("widget")
    if top is None:
        return []

    def geom(w):
        p = _qt_prop(w, "geometry")
        if p is None:
            return None
        r = p.find("rect")
        g = {t: int(r.findtext(t) or 0) for t in ("x", "y", "width", "height")}
        return g

    def text_of(w):
        for n in ("text", "title", "windowTitle", "placeholderText"):
            p = _qt_prop(w, n)
            if p is not None and p.find("string") is not None:
                return p.findtext("string") or ""
        return ""

    def style(w):
        p = _qt_prop(w, "styleSheet")
        s = p.findtext("string") if p is not None else ""
        bg = re.search(r"background(?:-color)?\s*:\s*([^;]+)", s or "")
        fg = re.search(r"(?<![-\w])color\s*:\s*([^;]+)", s or "")
        return _color(bg.group(1)) if bg else None, _color(fg.group(1)) if fg else None

    def conv_widget(w, rect=None):
        cls = w.get("class", "QWidget")
        if cls in ("QMenuBar", "QStatusBar", "QToolBar", "QMenu"):
            return None
        kind = QT_KIND.get(cls, "frame")
        bg, fg = style(w)
        g = geom(w)
        node = ir(kind, name=w.get("name"), text=text_of(w), bg=bg, fg=fg)
        if g and rect is not False:
            node.update(x=g["x"], y=g["y"], w=g["width"], h=g["height"])
        if kind == "dropdown":
            node["items"] = [it.findtext("property/string") for it in w.findall("item") if it.findtext("property/string")]
        if cls == "QLCDNumber":
            node["text"] = "0"; node["fs"] = 28
        # أبناء مباشرون
        for ch in w.findall("widget"):
            c = conv_widget(ch)
            if c:
                node["children"].append(c)
        lay = w.find("layout")
        if lay is not None:
            node["layout"], items = conv_layout(lay)
            node["children"] += items
        # tab widget: أخذ صفحاتها كأبناء
        return node

    def conv_layout(lay):
        cls = lay.get("class", "QVBoxLayout")
        kind = "h" if "HBox" in cls else "grid" if "Grid" in cls else "v"
        items = []
        for it in lay.findall("item"):
            r, c = int(it.get("row", 0)), int(it.get("column", 0))
            sp = int(it.get("colspan", 1))
            w = it.find("widget")
            if w is not None:
                cn = conv_widget(w)
                if cn:
                    cn.update(x=None, y=None, row=r, col=c, colspan=sp)
                    if kind == "v" and cn["kind"] in ("input", "textarea", "dropdown", "slider", "progress", "toggle", "button", "group", "list", "tab", "scroll"):
                        cn["w"] = -1
                    if kind == "h":
                        cn["weight"] = 1
                    items.append(cn)
                continue
            sub = it.find("layout")
            if sub is not None:
                lk, sub_items = conv_layout(sub)
                fr = ir("frame", layout=lk, children=sub_items, row=r, col=c, colspan=sp, w=-1 if kind == "v" else None)
                items.append(fr)
        return kind, items

    main = conv_widget(top)
    # QMainWindow: ارفع محتوى centralwidget
    kids = []
    for ch in main["children"]:
        if ch["name"] and "central" in ch["name"].lower():
            kids += ch["children"]
            main["layout"] = main["layout"] or ch["layout"]
        else:
            kids.append(ch)
    g = geom(top) or {"width": 800, "height": 600}
    for k in kids:           # الأبناء المطلقون أصلاً بإحداثيات centralwidget — نفس الإحداثيات تقريباً
        pass
    return [{"title": main.get("text") or top.get("name") or Path(path).stem, "w": g["width"], "h": g["height"], "bg": main.get("bg"),
             "children": kids, "layout": main["layout"]}]


# ====================== Android XML ======================
AND_KIND = {"TextView": "label", "Button": "button", "ImageButton": "button", "MaterialButton": "button", "AppCompatButton": "button", "EditText": "input",
            "TextInputEditText": "input", "AutoCompleteTextView": "input", "ImageView": "image", "ShapeableImageView": "image", "CheckBox": "toggle",
            "Switch": "toggle", "SwitchMaterial": "toggle", "RadioButton": "toggle", "ToggleButton": "toggle", "ProgressBar": "progress", "SeekBar": "slider",
            "Spinner": "dropdown", "ScrollView": "scroll", "NestedScrollView": "scroll", "RecyclerView": "scroll", "ListView": "scroll",
            "HorizontalScrollView": "scroll", "View": "divider"}
AND_FRAME = {"LinearLayout", "LinearLayoutCompat", "FrameLayout", "RelativeLayout", "ConstraintLayout", "CardView", "MaterialCardView", "CoordinatorLayout",
             "GridLayout", "TableLayout", "TableRow", "Toolbar", "MaterialToolbar", "AppBarLayout", "TextInputLayout", "SwipeRefreshLayout", "ViewGroup"}


class _Res:
    def __init__(self, layout_path):
        p = Path(layout_path).resolve()
        res = next((a for a in [p.parent.parent] + list(p.parents) if a.name == "res"), p.parent.parent)
        self.vals = {}
        for f in list(res.glob("values*/*.xml"))[:20]:
            try:
                for el in ET.fromstring(_read(f)):
                    n = el.get("name")
                    if n and el.text:
                        self.vals[(_loc(el.tag), n)] = el.text.strip()
            except Exception:
                pass

    def get(self, v):
        if not v:
            return v
        m = re.match(r"@(?:\+id/)?(string|color|dimen)/(\w+)", v)
        if m:
            return self.vals.get((m.group(1), m.group(2)), v)
        return v


def _dp(v):
    v = (v or "").strip()
    if v in ("match_parent", "fill_parent"):
        return -1
    if v == "wrap_content" or not v:
        return None
    return _num(v)


def parse_android(path):
    res = _Res(path)
    root = ET.fromstring(_read(path))

    def conv(el):
        tag, a = _loc(el.tag), _attrs(el)
        if tag in ("include", "merge", "layout", "data", "ViewStub") and tag != "merge":
            return None
        if tag == "merge":
            return ir("frame", layout="v", children=[c for c in (conv(x) for x in el) if c])
        kind = AND_KIND.get(tag.split(".")[-1], "frame" if (tag.split(".")[-1] in AND_FRAME or len(el)) else "label")
        node = ir(kind, name=(a.get("id") or "").replace("@+id/", "").replace("@id/", ""))
        node["w"], node["h"] = _dp(a.get("layout_width")), _dp(a.get("layout_height"))
        node["weight"] = _num(a.get("layout_weight"), 0) or 0
        txt = res.get(a.get("text") or a.get("title") or "")
        node["text"] = txt or ""
        node["hint"] = res.get(a.get("hint") or "")
        node["bg"] = _color(res.get(a.get("background") or "")) if a.get("background", "").startswith(("#", "@color")) else None
        node["fg"] = _color(res.get(a.get("textColor") or ""))
        node["fs"] = int(_num(a.get("textSize"), 14) or 14)
        node["bold"] = "bold" in (a.get("textStyle") or "")
        node["pad"] = int(_num(a.get("padding"), 8) or 8)
        if a.get("src") or a.get("srcCompat"):
            node["src"] = (a.get("src") or a.get("srcCompat")).split("/")[-1]
        if "center" in (a.get("gravity") or "") and kind == "label":
            node["align"] = "Center"
        if kind == "toggle":
            node["checked"] = a.get("checked") == "true"
        if kind == "input" and "textMultiLine" in (a.get("inputType") or ""):
            node["multi"] = True
        if kind in ("frame", "scroll"):
            o = a.get("orientation")
            node["layout"] = "h" if (tag.endswith("LinearLayout") or tag.endswith("LinearLayoutCompat")) and o == "horizontal" else (
                "h" if tag == "TableRow" else "grid" if tag == "GridLayout" else "v")
            node["children"] = [c for c in (conv(x) for x in el) if c]
        return node
    top = conv(root)
    if not top:
        return []
    kids = top["children"] if top["kind"] in ("frame", "scroll") else [top]
    return [{"title": Path(path).stem, "w": 390, "h": 844, "bg": "#FFFFFF", "children": kids, "layout": top.get("layout") or "v"}]


# ====================== XAML (WPF/MAUI/Avalonia) ======================
XAML_KIND = {"Button": "button", "TextBlock": "label", "Label": "label", "TextBox": "input", "PasswordBox": "input", "CheckBox": "toggle", "RadioButton": "toggle",
             "ComboBox": "dropdown", "Slider": "slider", "ProgressBar": "progress", "Image": "image", "ListBox": "list", "ListView": "list", "DataGrid": "list",
             "TreeView": "list", "ScrollViewer": "scroll", "GroupBox": "group", "TabControl": "tab", "Expander": "group", "Border": "frame", "Rectangle": "frame",
             "Ellipse": "frame", "Separator": "divider", "ToggleButton": "toggle", "Entry": "input", "Editor": "textarea", "Switch": "toggle"}
XAML_CONT = {"Grid", "StackPanel", "Canvas", "DockPanel", "WrapPanel", "UniformGrid", "Border", "VerticalStackLayout", "HorizontalStackLayout", "ContentView", "Frame",
             "ScrollViewer", "GroupBox", "TabControl", "TabItem", "Expander", "ContentControl", "Page", "Window", "UserControl", "ContentPage", "Viewbox"}


def parse_xaml(path):
    root = ET.fromstring(_read(path))
    if _loc(root.tag) not in {"Window", "Page", "UserControl", "ContentPage", "Application", "ResourceDictionary"} and "presentation" not in root.tag and "microsoft.com/dotnet" not in root.tag:
        pass

    def stars(defs, tag):
        out = []
        for d in defs:
            v = (_attrs(d).get("Height" if tag == "Row" else "Width") or "*").strip()
            out.append("auto" if v.lower() == "auto" else float(v) if re.match(r"^[\d.]+$", v) else v)
        return out

    def conv(el):
        tag, a = _loc(el.tag), _attrs(el)
        if "." in tag or tag in ("Grid.RowDefinitions", "Grid.ColumnDefinitions"):
            return None
        kind = XAML_KIND.get(tag, "frame")
        node = ir(kind)
        node["name"] = a.get("Name") or a.get("x:Name") or ""
        node["text"] = a.get("Content") or a.get("Text") or a.get("Header") or a.get("Title") or ""
        if tag == "Window":
            node["text"] = a.get("Title", "")
        node["w"] = _num(a.get("Width"))
        node["h"] = _num(a.get("Height"))
        if a.get("HorizontalAlignment") == "Stretch" and node["w"] is None:
            node["w"] = -1
        node["bg"] = _color(a.get("Background") or a.get("Fill") or a.get("BackgroundColor"))
        node["fg"] = _color(a.get("Foreground") or a.get("TextColor"))
        node["fs"] = int(_num(a.get("FontSize"), 14) or 14)
        node["bold"] = "Bold" in (a.get("FontWeight") or a.get("FontAttributes") or "")
        node["hint"] = a.get("PlaceholderText") or a.get("Placeholder") or ""
        node["checked"] = (a.get("IsChecked") or a.get("IsToggled")) == "True"
        node["value"] = _num(a.get("Value"), 50)
        if tag == "Ellipse" and node["w"]:
            node["bg"] = node["bg"] or "#CBD5E1"
        if "Canvas.Left" in a or "Canvas.Top" in a:
            node["x"], node["y"] = _num(a.get("Canvas.Left"), 0), _num(a.get("Canvas.Top"), 0)
        if "Grid.Row" in a or "Grid.Column" in a:
            node["row"], node["col"] = int(_num(a.get("Grid.Row"), 0)), int(_num(a.get("Grid.Column"), 0))
            node["colspan"] = int(_num(a.get("Grid.ColumnSpan"), 1))
        if kind == "dropdown":
            node["items"] = [(_attrs(i).get("Content") or i.text or "").strip() for i in el if _loc(i.tag) in ("ComboBoxItem", "x:String")]
        if kind == "image":
            node["src"] = (a.get("Source") or "").split("/")[-1].replace("pack://", "")
        # أبناء + نوع التخطيط
        if kind in ("frame", "group", "tab", "scroll") or tag in XAML_CONT:
            lay = {"StackPanel": "h" if a.get("Orientation") == "Horizontal" else "v", "VerticalStackLayout": "v", "HorizontalStackLayout": "h",
                   "Grid": "grid", "UniformGrid": "grid", "Canvas": None, "DockPanel": "v", "WrapPanel": "h"}.get(tag, "v")
            node["layout"] = lay
            if tag == "Grid":
                rd, cd = el.find("{*}Grid.RowDefinitions"), el.find("{*}Grid.ColumnDefinitions")
                node["rowdefs"] = stars(list(rd), "Row") if rd is not None else None
                node["coldefs"] = stars(list(cd), "Col") if cd is not None else None
            for ch in el:
                c = conv(ch)
                if c:
                    node["children"].append(c)
                    if tag == "Canvas" and c["x"] is None:
                        c["x"], c["y"] = 0, 0
        if tag in ("TabControl",):
            node["children"] = [c for c in node["children"] if c]
        return node
    top = conv(root)
    if not top:
        return []
    kids = top["children"] if top["kind"] == "frame" or top["children"] else [top]
    if len(kids) == 1 and kids[0]["kind"] == "frame":
        kids[0]["w"] = kids[0]["w"] if kids[0]["w"] not in (None,) else -1
        kids[0]["h"] = kids[0]["h"] if kids[0]["h"] not in (None,) else -1
    return [{"title": top.get("text") or Path(path).stem, "w": int(top.get("w") or 800), "h": int(top.get("h") or 500), "bg": top.get("bg") or "#FFFFFF",
             "children": kids, "layout": top.get("layout") or "v"}]


# ====================== JavaFX FXML ======================
FX_KIND = {"Button": "button", "Label": "label", "Text": "label", "TextField": "input", "PasswordField": "input", "TextArea": "textarea", "CheckBox": "toggle",
           "RadioButton": "toggle", "ToggleButton": "toggle", "ComboBox": "dropdown", "ChoiceBox": "dropdown", "Slider": "slider", "ProgressBar": "progress",
           "ProgressIndicator": "progress", "ImageView": "image", "ListView": "list", "TableView": "list", "TreeView": "list", "TabPane": "tab", "Tab": "frame",
           "ScrollPane": "scroll", "TitledPane": "group", "Separator": "divider", "Hyperlink": "button", "DatePicker": "input", "ColorPicker": "button"}


def parse_fxml(path):
    txt = re.sub(r"<\?import[^>]*\?>", "", _read(path))
    root = ET.fromstring(txt)

    def style(a):
        s = a.get("style") or ""
        bg = re.search(r"-fx-background-color\s*:\s*([^;]+)", s)
        fg = re.search(r"-fx-text-fill\s*:\s*([^;]+)", s)
        return (_color(bg.group(1).split()[0]) if bg else None), (_color(fg.group(1)) if fg else None)

    def conv(el):
        tag, a = _loc(el.tag), _attrs(el)
        if tag in ("children", "items", "content", "padding", "Insets", "columnConstraints", "rowConstraints", "font", "Font"):
            return None
        kind = FX_KIND.get(tag, "frame")
        bg, fg = style(a)
        node = ir(kind, name=a.get("id", ""), text=a.get("text") or a.get("title") or "", hint=a.get("promptText", ""), bg=bg, fg=fg)
        node["w"], node["h"] = _num(a.get("prefWidth")), _num(a.get("prefHeight"))
        if "layoutX" in a or "layoutY" in a:
            node["x"], node["y"] = _num(a.get("layoutX"), 0), _num(a.get("layoutY"), 0)
        if "GridPane.rowIndex" in a or "GridPane.columnIndex" in a:
            node["row"], node["col"] = int(_num(a.get("GridPane.rowIndex"), 0)), int(_num(a.get("GridPane.columnIndex"), 0))
        node["checked"] = a.get("selected") == "true"
        if kind == "dropdown":
            node["items"] = [(_attrs(i).get("fx:value") or i.text or "").strip() for i in el.iter() if _loc(i.tag) == "String"]
        if kind in ("frame", "group", "tab", "scroll", "list"):
            node["layout"] = {"VBox": "v", "HBox": "h", "FlowPane": "h", "GridPane": "grid", "AnchorPane": None, "Pane": None, "StackPane": "v", "BorderPane": "v"}.get(tag, None if tag in ("AnchorPane", "Pane") else "v")
            for ch in el:
                if _loc(ch.tag) in ("children", "content", "center", "top", "bottom", "left", "right", "tabs"):
                    for g in ch:
                        c = conv(g)
                        if c:
                            node["children"].append(c)
                else:
                    c = conv(ch)
                    if c:
                        node["children"].append(c)
        return node
    top = conv(root)
    if not top:
        return []
    return [{"title": Path(path).stem, "w": int(top.get("w") or 640), "h": int(top.get("h") or 480), "bg": top.get("bg") or "#FFFFFF",
             "children": top["children"] or [top], "layout": top.get("layout")}]


# ====================== C# WinForms ======================
WF_KIND = {"Button": "button", "Label": "label", "LinkLabel": "label", "TextBox": "input", "RichTextBox": "textarea", "MaskedTextBox": "input", "CheckBox": "toggle",
           "RadioButton": "toggle", "ComboBox": "dropdown", "ListBox": "list", "ListView": "list", "TreeView": "list", "DataGridView": "list", "CheckedListBox": "list",
           "Panel": "frame", "FlowLayoutPanel": "frame", "TableLayoutPanel": "frame", "GroupBox": "group", "TabControl": "tab", "TabPage": "frame", "SplitContainer": "frame",
           "PictureBox": "image", "ProgressBar": "progress", "TrackBar": "slider", "NumericUpDown": "input", "DateTimePicker": "input", "MonthCalendar": "frame"}


def parse_winforms(path):
    src = _read(path)
    types = dict(re.findall(r"this\.(\w+)\s*=\s*new\s+(?:System\.Windows\.Forms\.)?(\w+)\s*\(", src))
    decl = dict(re.findall(r"private\s+(?:System\.Windows\.Forms\.)?(\w+)\s+(\w+)\s*;", src))
    decl = {v: k for k, v in decl.items()}
    for k, v in decl.items():
        types.setdefault(k, v)
    types = {k: v for k, v in types.items() if v in WF_KIND}
    props = {}
    for m in re.finditer(r"this\.(\w+)\.(Location|Size|Text|BackColor|ForeColor|ClientSize|Font|Dock|Checked|Value|Maximum)\s*=\s*(.+?);\s*$", src, re.M):
        props.setdefault(m.group(1), {})[m.group(2)] = m.group(3).strip()
    props_form = {}
    for m in re.finditer(r"this\.(Text|ClientSize|BackColor|Size)\s*=\s*(.+?);\s*$", src, re.M):
        props_form[m.group(1)] = m.group(2).strip()

    def point(v):
        m = re.search(r"\(\s*(-?\d+)\s*,\s*(-?\d+)\s*\)", v or "")
        return (int(m.group(1)), int(m.group(2))) if m else (None, None)

    def string(v):
        m = re.match(r'@?"(.*)"$', v or "", re.S)
        return m.group(1).replace('\\"', '"') if m else ""

    def col(v):
        m = re.search(r"FromArgb\(\s*(?:\d+\s*,\s*)?(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*\)", v or "")
        if m:
            return "#%02X%02X%02X" % tuple(int(x) for x in m.groups())
        return _color((v or "").split(".")[-1]) if v and "SystemColors" not in v else None
    # الأب لكل عنصر
    parent = {}
    for m in re.finditer(r"this\.(?:(\w+)\.)?Controls\.Add\(\s*this\.(\w+)\s*\)", src):
        parent[m.group(2)] = m.group(1) or "__form__"
    for m in re.finditer(r"this\.(\w+)\.Controls\.AddRange\(\s*new\s+System\.Windows\.Forms\.Control\[\]\s*\{([^}]*)\}\)", src):
        for ch in re.findall(r"this\.(\w+)", m.group(2)):
            parent[ch] = m.group(1)
    nodes = {}
    for name, typ in types.items():
        p = props.get(name, {})
        x, y = point(p.get("Location"))
        w, h = point(p.get("Size"))
        kind = WF_KIND[typ]
        font = p.get("Font", "")
        fs = re.search(r",\s*([\d.]+)F", font)
        node = ir(kind, name=name, text=string(p.get("Text")), x=x, y=y, w=w, h=h, bg=col(p.get("BackColor")), fg=col(p.get("ForeColor")),
                  fs=int(float(fs.group(1)) * 1.33) if fs else 13, bold="Bold" in font, checked=p.get("Checked") == "true")
        if kind == "dropdown":
            items = re.findall(r'this\.%s\.Items\.AddRange\([^{]*\{([^}]*)\}' % name, src)
            node["items"] = re.findall(r'"([^"]*)"', items[0]) if items else []
        nodes[name] = node
    top = []
    for name, node in nodes.items():
        par = parent.get(name, "__form__")
        if par in nodes:
            nodes[par]["children"].append(node)
        else:
            top.append(node)
    cs = point(props_form.get("ClientSize") or props_form.get("Size"))
    return [{"title": string(props_form.get("Text")) or Path(path).stem.replace(".Designer", ""), "w": cs[0] or 800, "h": cs[1] or 450,
             "bg": col(props_form.get("BackColor")) or "#F0F0F0", "children": top, "layout": "v"}] if nodes else []


# ====================== Java Swing ======================
SW_KIND = {"JButton": "button", "JToggleButton": "toggle", "JLabel": "label", "JTextField": "input", "JPasswordField": "input", "JFormattedTextField": "input", "JTextArea": "textarea",
           "JTextPane": "textarea", "JEditorPane": "textarea", "JCheckBox": "toggle", "JRadioButton": "toggle", "JComboBox": "dropdown", "JSlider": "slider",
           "JProgressBar": "progress", "JSpinner": "input", "JList": "list", "JTable": "list", "JTree": "list", "JPanel": "frame", "JScrollPane": "scroll",
           "JTabbedPane": "tab", "JSeparator": "divider", "JSplitPane": "frame", "Panel": "frame", "Button": "button", "Label": "label", "TextField": "input", "TextArea": "textarea"}


def parse_swing(path):
    src = _read(path)
    var = {}
    for m in re.finditer(r"(?:(?:final\s+)?(\w+)\s+)?(\w+)\s*=\s*new\s+(J\w+|Panel|Button|Label|TextField|TextArea)\s*\(([^;]*?)\)\s*;", src):
        v, typ, args = m.group(2), m.group(3), m.group(4)
        if typ in SW_KIND:
            t = re.match(r'\s*"((?:[^"\\]|\\.)*)"', args)
            var[v] = {"type": typ, "text": t.group(1) if t else ""}
    for m in re.finditer(r"private\s+(J\w+)\s+(\w+)\s*;", src):
        if m.group(1) in SW_KIND:
            var.setdefault(m.group(2), {"type": m.group(1), "text": ""})
    if not var:
        return []
    geo, parent = {}, {}
    for m in re.finditer(r"(\w+)\.setBounds\(\s*(-?\d+)\s*,\s*(-?\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*\)", src):
        geo[m.group(1)] = tuple(int(g) for g in m.groups()[1:])
    for m in re.finditer(r"(\w+)\.setText\(\s*\"((?:[^\"\\]|\\.)*)\"", src):
        if m.group(1) in var:
            var[m.group(1)]["text"] = m.group(2)
    for m in re.finditer(r"(\w+)\.setPreferredSize\(\s*new\s+Dimension\(\s*(\d+)\s*,\s*(\d+)\s*\)", src):
        if m.group(1) not in geo:
            geo[m.group(1)] = (None, None, int(m.group(2)), int(m.group(3)))
    colors = {}
    for m in re.finditer(r"(\w+)\.set(Background|Foreground)\(\s*(?:new\s+Color\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)[^)]*\)|Color\.(\w+))\s*\)", src):
        c = ("#%02X%02X%02X" % (int(m.group(3)), int(m.group(4)), int(m.group(5)))) if m.group(3) else _color(m.group(6))
        colors.setdefault(m.group(1), {})[m.group(2)] = c
    for m in re.finditer(r"(?:(\w+)\.|getContentPane\(\)\.|contentPane\.)add\(\s*(\w+)", src):
        parent[m.group(2)] = m.group(1) or "__form__"
    nodes = {}
    for v, d in var.items():
        g = geo.get(v)
        kind = SW_KIND[d["type"]]
        nodes[v] = ir(kind, name=v, text=d["text"], x=g[0] if g else None, y=g[1] if g else None, w=g[2] if g else None, h=g[3] if g else None,
                      bg=colors.get(v, {}).get("Background"), fg=colors.get(v, {}).get("Foreground"))
    top = []
    for v, n in nodes.items():
        p = parent.get(v, "__form__")
        (nodes[p]["children"] if p in nodes else top).append(n)
    ft = re.search(r'setTitle\(\s*"([^"]*)"', src) or re.search(r'super\(\s*"([^"]*)"', src) or re.search(r'new\s+JFrame\(\s*"([^"]*)"', src)
    sz = re.search(r"setSize\(\s*(\d+)\s*,\s*(\d+)\s*\)", src)
    fb = re.search(r"setBounds\(\s*\d+\s*,\s*\d+\s*,\s*(\d+)\s*,\s*(\d+)\s*\)", src[: src.find("getContentPane") if "getContentPane" in src else len(src)])
    W, H = (int(sz.group(1)), int(sz.group(2))) if sz else (int(fb.group(1)), int(fb.group(2))) if fb else (640, 480)
    return [{"title": ft.group(1) if ft else Path(path).stem, "w": W, "h": H, "bg": "#F2F2F2", "children": top, "layout": "v"}]


# ====================== Python: Tkinter / PyQt / PySide ======================
TK = {"Button": "button", "Label": "label", "Entry": "input", "Text": "textarea", "Checkbutton": "toggle", "Radiobutton": "toggle", "Frame": "frame",
      "LabelFrame": "group", "Canvas": "frame", "Listbox": "list", "Combobox": "dropdown", "Scale": "slider", "Progressbar": "progress", "Spinbox": "input",
      "Notebook": "tab", "Labelframe": "group", "Message": "label", "CTkButton": "button", "CTkLabel": "label", "CTkEntry": "input", "CTkFrame": "frame",
      "CTkCheckBox": "toggle", "CTkComboBox": "dropdown", "CTkSlider": "slider", "CTkProgressBar": "progress", "CTkTextbox": "textarea", "CTkSwitch": "toggle"}
QT_PY = {"QPushButton": "button", "QToolButton": "button", "QLabel": "label", "QLineEdit": "input", "QTextEdit": "textarea", "QPlainTextEdit": "textarea",
         "QCheckBox": "toggle", "QRadioButton": "toggle", "QComboBox": "dropdown", "QSlider": "slider", "QProgressBar": "progress", "QSpinBox": "input",
         "QGroupBox": "group", "QListWidget": "list", "QTableWidget": "list", "QTabWidget": "tab", "QFrame": "frame", "QWidget": "frame", "QScrollArea": "scroll"}


def parse_python_gui(path):
    try:
        tree = ast.parse(_read(path))
    except SyntaxError:
        return []

    def lit(n):
        try:
            return ast.literal_eval(n)
        except Exception:
            return None

    def tname(f):
        return f.attr if isinstance(f, ast.Attribute) else f.id if isinstance(f, ast.Name) else None

    def key(t):
        if isinstance(t, ast.Name):
            return t.id
        if isinstance(t, ast.Attribute):
            return t.attr if isinstance(t.value, ast.Name) and t.value.id == "self" else None
        return None

    def ref(n):
        if isinstance(n, ast.Name):
            return n.id
        if isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name) and n.value.id == "self":
            return n.attr
        return None
    widgets, root = {}, {"title": Path(path).stem, "w": 800, "h": 600, "bg": None}
    chain = []

    def make_widget(call, name):
        tn = tname(call.func)
        if tn in TK or tn in QT_PY:
            kind = TK.get(tn) or QT_PY.get(tn)
            kw = {k.arg: lit(k.value) for k in call.keywords if k.arg}
            par = None
            if call.args:
                par = ref(call.args[0]) if not isinstance(call.args[0], ast.Constant) else None
            par = ref(call.keywords[[k.arg for k in call.keywords].index("master")].value) if "master" in [k.arg for k in call.keywords] else par
            txt = kw.get("text") or kw.get("placeholderText") or ""
            if not txt and tn in QT_PY and call.args and isinstance(call.args[0], ast.Constant) and isinstance(call.args[0].value, str):
                txt = call.args[0].value
            n = ir(kind, name=name or tn, text=str(txt or ""), w=None, h=None, bg=_color(kw.get("bg") or kw.get("fg_color") or kw.get("background")),
                   fg=_color(kw.get("fg") or kw.get("foreground") or kw.get("text_color")), parent=par)
            f = kw.get("font")
            if isinstance(f, (tuple, list)) and len(f) > 1 and isinstance(f[1], (int, float)):
                n["fs"] = int(f[1] * 1.3); n["bold"] = "bold" in [str(x) for x in f]
            if kw.get("width") and tn in TK and kind in ("frame", "group", "list", "slider", "progress"):
                n["w"] = int(kw["width"])
            if kw.get("values") and isinstance(kw["values"], (list, tuple)):
                n["items"] = [str(v) for v in kw["values"]]
            if kind == "toggle":
                n["checked"] = bool(kw.get("checked"))
            return n
        return None
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign) and isinstance(node.value, ast.Call):
            for t in node.targets:
                k = key(t)
                if k:
                    w = make_widget(node.value, k)
                    if w:
                        widgets[k] = w
                    elif tname(node.value.func) in ("Tk", "Toplevel", "CTk", "QMainWindow", "QWidget", "QDialog", "QApplication", "Window"):
                        root["_var"] = k
        elif isinstance(node, ast.Expr) and isinstance(node.value, ast.Call):
            c = node.value
            if isinstance(c.func, ast.Attribute) and isinstance(c.func.value, ast.Call):     # Button(...).pack()
                w = make_widget(c.func.value, None)
                if w:
                    nm = f"_anon{len(widgets)}"
                    widgets[nm] = w
                    chain.append((nm, c))
                    continue
            if isinstance(c.func, ast.Attribute):
                owner, meth = ref(c.func.value), c.func.attr
                chain.append((owner, c))
    cur_layout = {}
    for owner, c in chain:
        meth = c.func.attr
        kw = {k.arg: lit(k.value) for k in c.keywords if k.arg}
        args = [lit(a) for a in c.args]
        w = widgets.get(owner)
        if meth == "geometry" and isinstance(args[0] if args else None, str):
            m = re.match(r"(\d+)x(\d+)", args[0])
            if m:
                root["w"], root["h"] = int(m.group(1)), int(m.group(2))
        elif meth in ("title", "setWindowTitle") and args and isinstance(args[0], str) and w is None:
            root["title"] = args[0]
        elif meth in ("configure", "config") and w is None and (kw.get("bg") or kw.get("background")):
            root["bg"] = _color(kw.get("bg") or kw.get("background"))
        elif w is not None:
            if meth == "place":
                w.update(x=kw.get("x") or 0, y=kw.get("y") or 0)
                if kw.get("width"): w["w"] = int(kw["width"])
                if kw.get("height"): w["h"] = int(kw["height"])
            elif meth == "grid":
                w.update(row=int(kw.get("row", 0) or 0), col=int(kw.get("column", 0) or 0), colspan=int(kw.get("columnspan", 1) or 1))
                cur_layout[w.get("parent")] = "grid"
            elif meth == "pack":
                if kw.get("fill") in ("x", "both", "X", "BOTH"):
                    w["w"] = -1
                cur_layout.setdefault(w.get("parent"), "h" if kw.get("side") in ("left", "right", "LEFT", "RIGHT") else "v")
            elif meth in ("setGeometry",) and len(args) == 4 and all(isinstance(a, (int, float)) for a in args):
                w.update(x=args[0], y=args[1], w=args[2], h=args[3])
            elif meth == "move" and len(args) == 2 and all(isinstance(a, (int, float)) for a in args):
                w.update(x=args[0], y=args[1])
            elif meth in ("resize", "setFixedSize") and len(args) == 2 and all(isinstance(a, (int, float)) for a in args):
                w.update(w=args[0], h=args[1])
            elif meth in ("setText", "setPlaceholderText") and args and isinstance(args[0], str):
                w["text" if meth == "setText" else "hint"] = args[0]
            elif meth == "addItems" and args and isinstance(args[0], list):
                w["items"] = [str(x) for x in args[0]]
        elif meth == "setGeometry" and w is None and len(args) == 4 and owner in (None, "self", root.get("_var")):
            root["w"], root["h"] = int(args[2]), int(args[3])
        elif meth == "resize" and w is None and len(args) == 2 and all(isinstance(a, (int, float)) for a in args):
            root["w"], root["h"] = int(args[0]), int(args[1])
    if not widgets:
        return []
    top = []
    for k, w in widgets.items():
        p = w.get("parent")
        if p in widgets and widgets[p]["kind"] in ("frame", "group", "tab", "list", "scroll"):
            widgets[p]["children"].append(w)
            widgets[p]["layout"] = cur_layout.get(p)
        else:
            top.append(w)
    return [{"title": root["title"], "w": root["w"], "h": root["h"], "bg": root["bg"] or "#F0F0F0", "children": top, "layout": cur_layout.get(None) or cur_layout.get("root") or cur_layout.get("self") or "v"}]


# ====================== اختيار القارئ المناسب ======================
def detect_and_parse(path):
    """يرجع (نوع_الملف, [screens]) أو (None, [])."""
    p = Path(path)
    name = p.name.lower()
    try:
        if name.endswith(".ui"):
            return "Qt Designer (.ui)", parse_qt_ui(p)
        if name.endswith(".designer.cs"):
            return "C# WinForms", parse_winforms(p)
        if name.endswith(".xaml"):
            return "XAML (WPF/MAUI)", parse_xaml(p)
        if name.endswith(".fxml"):
            return "JavaFX FXML", parse_fxml(p)
        if name.endswith(".xml"):
            head = _read(p)[:4000]
            if "schemas.android.com/apk/res/android" in head and "/layout" in str(p.parent).replace("\\", "/").lower() + "/":
                return "Android layout", parse_android(p)
        if name.endswith(".java"):
            s = _read(p)
            if "javax.swing" in s or "java.awt" in s:
                return "Java Swing", parse_swing(p)
        if name.endswith(".py"):
            s = _read(p)
            if re.search(r"tkinter|customtkinter|PyQt\d?|PySide\d?", s):
                return "Python GUI", parse_python_gui(p)
    except Exception as e:
        return f"{name} (فشل القراءة: {e})", []
    return None, []
