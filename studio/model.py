"""نموذج البيانات: شجرة عناصر (Screen > Frame > Button ...)."""
import copy
import itertools
import json
from pathlib import Path

FORMAT = "GUIStudioProject"
VERSION = 3

DEVICES = {
    "Phone": (390, 844),
    "Tablet": (820, 1180),
    "Desktop": (1280, 720),
    "Custom": (800, 600),
}

CONTAINERS = ["Frame", "ScrollingFrame", "CanvasGroup", "PreviewScreen", "ScreenSharing", "RemoteDesktop"]
TEXT_CLASSES = ["TextLabel", "TextButton", "TextBox", "Toggle", "Dropdown"]
IMAGE_CLASSES = ["ImageLabel", "ImageButton"]
CLICKABLE = ["TextButton", "ImageButton"]
WIDGETS = ["Toggle", "Slider", "ProgressBar", "Dropdown"]
GUI_OBJECTS = ["Frame", "ScrollingFrame", "CanvasGroup", "PreviewScreen", "ScreenSharing", "RemoteDesktop", "TextLabel", "TextButton", "TextBox",
               "ImageLabel", "ImageButton", "VideoFrame", "AudioPlayer", "WebView"] + WIDGETS
MODIFIERS = ["UICorner", "UIStroke", "UIGradient", "UIListLayout", "UIGridLayout", "UITableLayout",
             "UIPageLayout", "UIPadding", "UIScale", "UIAspectRatioConstraint", "UISizeConstraint",
             "UITextSizeConstraint"]
SCRIPTS = ["LocalScript"]
ALL_CLASSES = ["ScreenGui", "Folder"] + GUI_OBJECTS + MODIFIERS + SCRIPTS

FONTS = ["Segoe UI", "Arial", "Tahoma", "Verdana", "Georgia", "Consolas", "Courier New"]
ACTIONS = ["None", "Show message", "Change own text", "Open website",
           "Open browser",
           "Go to screen", "Toggle visibility", "Show element", "Hide element",
           "Play sound", "Stop sound", "Toggle sound", "Close app", "Minimize app"]

DEFAULT_SCRIPT = """// Script Host — JavaScript يعمل في Play Here وEXE
// إذا كان Script Host داخل زر: هذا الكود يعمل عند الضغط تلقائياً.
// parent / gui.parent = العنصر الأب، gui.close() = إغلاق التطبيق.
// gui.find("الاسم")  لجلب عنصر     |  gui.goto("اسم الشاشة")  للانتقال
// ScreenSharing: .startSharing() / .stopSharing() (يظهر طلب مشاركة النظام)
// RemoteDesktop: .connectRemote() / .requestControl() / .releaseControl() / .disconnectRemote()
const btn = gui.find("Button1");
if (btn) {
  btn.onClick(() => {
    btn.Text = "تم الضغط!";
    print("Button1 clicked");
  });
}
"""

_BASE = {
    "Position": [0, 40, 0, 40], "Size": [0, 160, 0, 48], "AnchorPoint": [0, 0],
    "Rotation": 0, "BackgroundColor3": "#FFFFFF", "BackgroundTransparency": 0.0,
    "Visible": True, "ZIndex": 1, "ClipsDescendants": False, "LayoutOrder": 0, "Sticky": False,
}
_TEXT = {"Text": "Label", "TextColor3": "#111111", "TextSize": 16, "Font": "Segoe UI",
         "Bold": False, "TextXAlignment": "Center", "TextYAlignment": "Center", "TextWrapped": False,
         "TextScaled": False, "TextTransparency": 0.0, "RichText": False}
_IMG = {"Image": "", "ScaleType": "Fit", "ImageTransparency": 0.0}
_ACT = {"Action": "None", "ActionValue": ""}


def _d(*parts, **over):
    out = {}
    for p in parts:
        out.update(copy.deepcopy(p))
    out.update(over)
    return out


DEFAULTS = {
    "ScreenGui": {"DisplaySize": "Custom", "Width": 1280, "Height": 720,
                  "BackgroundColor3": "#202126", "DisplayOrder": 0, "IgnoreGuiInset": False,
                  "ResetOnSpawn": True, "ZIndexBehavior": "Sibling",
                  "PlayImportedRuntime": False, "ImportedRuntimeUrl": "", "ImportedRuntimePath": "",
                  "Responsive": True, "BreakpointPhone": 480, "BreakpointTablet": 900,
                  "ThemeName": "Default"},
    "Frame": _d(_BASE, Size=[0, 280, 0, 170], BackgroundColor3="#E2E8F0",
                LayoutMode="Absolute", ComponentName=""),
    "ScrollingFrame": _d(_BASE, Size=[0, 280, 0, 200], BackgroundColor3="#E2E8F0", ClipsDescendants=True,
                         CanvasSize=[0, 0, 0, 500], CanvasHeight=500, CanvasPosition=[0, 0], ScrollingEnabled=True,
                         ScrollBarThickness=10, ScrollBarColor="#94A3B8", ScrollBarTrackColor="#334155"),
    "CanvasGroup": _d(_BASE, Size=[0, 280, 0, 170], BackgroundColor3="#E2E8F0", GroupTransparency=0.0),
    "PreviewScreen": _d(_BASE, Size=[0, 390, 0, 844], BackgroundColor3="#111827", ClipsDescendants=True,
                         PreviewDevice="Phone", PreviewHint=True),
    "ScreenSharing": _d(_BASE, Size=[0, 640, 0, 400], BackgroundColor3="#0B1220", ClipsDescendants=True,
                         ConsentRequired=True, ShowIndicator=True, Sharing=False, Source="This device", CaptureAudio=False),
    "RemoteDesktop": _d(_BASE, Size=[0, 640, 0, 400], BackgroundColor3="#0B1220", ClipsDescendants=True,
                         ConsentRequired=True, ShowIndicator=True, Connected=False, ControlMouse=False, ControlKeyboard=False,
                         Target="This device", SessionState="Disconnected", SignalUrl="", RoomId="", IceServers="", RemoteMode="WebRTC"),
    "TextLabel": _d(_BASE, _TEXT, Size=[0, 180, 0, 40], BackgroundTransparency=1.0, Text="TextLabel"),
    "TextButton": _d(_BASE, _TEXT, _IMG, _ACT, BackgroundColor3="#0D99FF", TextColor3="#FFFFFF",
                     Text="Button", Bold=True, Action="None", ActionValue=""),
    "TextBox": _d(_BASE, _TEXT, Size=[0, 220, 0, 44], Text="", PlaceholderText="Enter text...",
                  TextXAlignment="Left"),
    "ImageLabel": _d(_BASE, _IMG, Size=[0, 150, 0, 150], BackgroundTransparency=1.0),
    "ImageButton": _d(_BASE, _IMG, _ACT, Size=[0, 150, 0, 150], BackgroundTransparency=1.0),
    "VideoFrame": _d(_BASE, Size=[0, 280, 0, 160], BackgroundTransparency=1.0, Video="", Looped=False, Playing=False, Volume=1.0),
    "Toggle": _d(_BASE, _TEXT, Size=[0, 200, 0, 36], BackgroundTransparency=1.0, Text="Option",
                 TextXAlignment="Left", Checked=False),
    "Slider": _d(_BASE, Size=[0, 220, 0, 32], BackgroundTransparency=1.0, Value=50,
                 BackgroundColor3="#0D99FF"),
    "ProgressBar": _d(_BASE, Size=[0, 220, 0, 16], BackgroundColor3="#D5DAE3", Value=60,
                      FillColor3="#0D99FF"),
    "Dropdown": _d(_BASE, _TEXT, Size=[0, 220, 0, 44], Text="Option 1, Option 2, Option 3",
                   TextXAlignment="Left"),
    "UICorner": {"CornerRadius": 12},
    "UIStroke": {"Color": "#1F2937", "Thickness": 1, "Transparency": 0.0},
    "UIGradient": {"Color0": "#0D99FF", "Color1": "#7C3AED", "Rotation": 90},
    "UIListLayout": {"FillDirection": "Vertical", "Padding": 8, "Alignment": "Start"},
    "UIGridLayout": {"CellWidth": 100, "CellHeight": 80, "CellPaddingX": 8, "CellPaddingY": 8, "FillDirectionMaxCells": 0},
    "UITableLayout": {"FillDirection": "Horizontal", "Padding": 4},
    "UIPageLayout": {"Animated": True, "Circular": False, "TweenTime": 0.35},
    "UIScale": {"Scale": 1.0},
    "UIAspectRatioConstraint": {"AspectRatio": 1.0, "AspectType": "FitWithinMaxSize", "DominantAxis": "Width"},
    "UISizeConstraint": {"MinWidth": 0, "MinHeight": 0, "MaxWidth": 4000, "MaxHeight": 4000},
    "UITextSizeConstraint": {"MinTextSize": 6, "MaxTextSize": 100},
    "UIPadding": {"Left": 8, "Right": 8, "Top": 8, "Bottom": 8},
    "Folder": {},
    "LocalScript": {"Language": "JavaScript", "Source": DEFAULT_SCRIPT, "Enabled": True},
}


class Node:
    _ids = itertools.count(1)

    def __init__(self, cls, name=None, **props):
        self.cls = cls
        self.uid = next(Node._ids)
        self.props = copy.deepcopy(DEFAULTS[cls])
        self.props.update(props)
        self.name = name or ("Script Host" if cls == "LocalScript" else cls)
        self.children = []
        self.parent = None
        self._rect = None  # يملؤه محرك التخطيط

    # ---- بنية الشجرة ----
    @property
    def is_gui(self):
        return self.cls in GUI_OBJECTS or self.cls == "ScreenGui"

    def add(self, child, index=None):
        if child.parent:
            child.parent.children.remove(child)
        child.parent = self
        if index is None:
            self.children.append(child)
        else:
            self.children.insert(index, child)
        return child

    def detach(self):
        if self.parent:
            self.parent.children.remove(self)
            self.parent = None

    def walk(self):
        yield self
        for c in self.children:
            yield from c.walk()

    def screen(self):
        n = self
        while n.parent:
            n = n.parent
        return n

    def is_descendant_of(self, other):
        n = self
        while n:
            if n is other:
                return True
            n = n.parent
        return False

    def modifier(self, cls):
        for c in self.children:
            if c.cls == cls:
                return c
        return None

    def gui_children(self):
        return [c for c in self.children if c.cls in GUI_OBJECTS]

    def can_contain(self, child_cls):
        if self.cls == "ScreenGui":
            return child_cls in GUI_OBJECTS + SCRIPTS + ["Folder"]
        if self.cls == "Folder":
            return child_cls in SCRIPTS + ["Folder"]
        if self.cls == "UIStroke":
            # A gradient on a stroke is a modifier of the stroke itself,
            # not a background gradient of the parent GUI object.
            return child_cls == "UIGradient"
        if self.cls in GUI_OBJECTS:
            if child_cls in MODIFIERS or child_cls in SCRIPTS:
                return True
            # عناصر الواجهة تُدرج داخل الحاويات فقط — لا تتداخل الصور/الأزرار/النصوص داخل بعضها
            return child_cls in GUI_OBJECTS and self.cls in CONTAINERS
        return False

    # ---- تسلسل ----
    def to_dict(self):
        return {"class": self.cls, "name": self.name, "props": copy.deepcopy(self.props),
                "children": [c.to_dict() for c in self.children]}

    @staticmethod
    def from_dict(d):
        cls = d.get("class", "Frame")
        if cls not in DEFAULTS:
            cls = "Frame"
        n = Node(cls, d.get("name", cls))
        n.props.update(d.get("props", {}))
        for cd in d.get("children", []):
            n.add(Node.from_dict(cd))
        return n

    def clone(self):
        return Node.from_dict(self.to_dict())


class Project:
    def __init__(self):
        self.screens = []
        self.path = None
        self.settings = {"AppTitle": "My App", "PackageId": "com.example.myapp",
                         "Version": "1.0.0", "Orientation": "portrait"}

    def all_nodes(self):
        for s in self.screens:
            yield from s.walk()

    def unique_name(self, base):
        names = {n.name for n in self.all_nodes()}
        if base not in names:
            return base
        i = 1
        while f"{base}{i}" in names:
            i += 1
        return f"{base}{i}"

    def find(self, name):
        for n in self.all_nodes():
            if n.name == name:
                return n
        return None

    def new_node(self, cls, **props):
        base_name = "Script Host" if cls == "LocalScript" else cls
        return Node(cls, self.unique_name(base_name), **props)

    def ensure_unique_subtree(self, node):
        """يضمن أن أسماء الشجرة المنسوخة لا تتكرر."""
        seen = {n.name for n in self.all_nodes() if n not in set(node.walk())}
        for n in node.walk():
            base, i = n.name.rstrip("0123456789") or n.name, 1
            name = n.name
            while name in seen:
                name = f"{base}{i}"
                i += 1
            n.name = name
            seen.add(name)

    def to_dict(self):
        return {"format": FORMAT, "version": VERSION, "settings": self.settings,
                "screens": [s.to_dict() for s in self.screens]}

    @staticmethod
    def from_dict(d):
        if d.get("format") != FORMAT:
            raise ValueError("ليس ملف مشروع GUI Studio")
        p = Project()
        p.settings.update(d.get("settings", {}))
        if "screens" in d:
            p.screens = [Node.from_dict(s) for s in d["screens"]]
        else:  # توافق مع نسخة 0.4 (قائمة عناصر مسطحة)
            p.screens = [_migrate_v04(d)]
        if not p.screens:
            p.screens.append(Node("ScreenGui", "MainScreen"))
        return p

    def save(self, path):
        Path(path).write_text(json.dumps(self.to_dict(), ensure_ascii=False, indent=1), encoding="utf-8")
        self.path = str(path)

    @staticmethod
    def load(path):
        p = Project.from_dict(json.loads(Path(path).read_text(encoding="utf-8")))
        p.path = str(path)
        return p


def _migrate_v04(d):
    """تحويل مشاريع v0.4 (x,y,width,height) إلى الشجرة الجديدة."""
    scr = Node("ScreenGui", "MainScreen")
    c = d.get("canvas", {})
    scr.props.update(DisplaySize="Custom", Width=int(c.get("width", 1000)), Height=int(c.get("height", 720)))
    old = {"Frame": "Frame", "Button": "TextButton", "Label": "TextLabel", "Text Input": "TextBox",
           "Image": "ImageLabel", "Checkbox": "Toggle", "Radio Button": "Toggle", "Dropdown": "Dropdown",
           "Slider": "Slider", "Progress Bar": "ProgressBar", "Script": "LocalScript"}
    for it in d.get("items", []):
        cls = old.get(it.get("type"), "Frame")
        n = Node(cls, it.get("name", cls))
        if cls == "LocalScript":
            n.props["Source"] = "// (كود Python من v0.4)\n/*\n" + str(it.get("script_code", "")) + "\n*/\n"
        else:
            n.props.update(Position=[0, it.get("x", 0), 0, it.get("y", 0)],
                           Size=[0, it.get("width", 100), 0, it.get("height", 40)],
                           BackgroundColor3=it.get("bg", "#FFFFFF"),
                           BackgroundTransparency=1 - it.get("opacity", 100) / 100,
                           Visible=it.get("visible", True))
            if "Text" in n.props:
                n.props.update(Text=it.get("text", ""), TextColor3=it.get("fg", "#111111"),
                               TextSize=it.get("font_size", 14),
                               TextXAlignment=it.get("text_align", "Center"))
            if "Image" in n.props:
                n.props["Image"] = it.get("image", "")
            if cls == "TextButton":
                n.props.update(Action=it.get("action", "None"), ActionValue=it.get("action_value", ""))
            if cls in ("Frame", "TextButton", "TextLabel", "TextBox"):
                r = int(it.get("radius", 0))
                if r:
                    n.add(Node("UICorner", "UICorner", CornerRadius=r))
        scr.add(n)
    return scr


def hex_ok(s):
    return isinstance(s, str) and len(s) == 7 and s.startswith("#")


def build_demo_project():
    """مشروع تجريبي جاهز يظهر فيه شكل الأداة من أول تشغيل."""
    p = Project()
    s = Node("ScreenGui", "MainMenu", BackgroundColor3="#0F172A")
    p.screens.append(s)

    def mk(cls, parent, name, **props):
        n = Node(cls, name, **props)
        parent.add(n)
        return n

    hero = mk("Frame", s, "Header", Position=[0, 0, 0, 0], Size=[1, 0, 0, 250],
              BackgroundColor3="#FFFFFF")
    mk("UIGradient", hero, "UIGradient", Color0="#0D99FF", Color1="#7C3AED", Rotation=135)
    mk("UICorner", hero, "UICorner", CornerRadius=28)
    mk("TextLabel", hero, "Title", Position=[0.5, 0, 0, 96], Size=[0.9, 0, 0, 50], AnchorPoint=[0.5, 0],
       Text="مرحباً بك 👋", TextSize=34, Bold=True, TextColor3="#FFFFFF")
    mk("TextLabel", hero, "Subtitle", Position=[0.5, 0, 0, 150], Size=[0.9, 0, 0, 30], AnchorPoint=[0.5, 0],
       Text="صُمم بواسطة GUI Studio", TextSize=15, TextColor3="#E0E7FF")

    card = mk("Frame", s, "LoginCard", Position=[0.5, 0, 0, 210], Size=[0.88, 0, 0, 330],
              AnchorPoint=[0.5, 0], BackgroundColor3="#1E293B")
    mk("UICorner", card, "UICorner", CornerRadius=20)
    mk("UIStroke", card, "UIStroke", Color="#334155", Thickness=1)
    mk("UIPadding", card, "UIPadding", Left=18, Right=18, Top=18, Bottom=18)
    mk("UIListLayout", card, "UIListLayout", Padding=14)
    for nm, ph in (("UserBox", "اسم المستخدم"), ("PassBox", "كلمة المرور")):
        b = mk("TextBox", card, nm, Size=[1, 0, 0, 50], BackgroundColor3="#0F172A", TextColor3="#F8FAFC",
               PlaceholderText=ph)
        mk("UICorner", b, "UICorner", CornerRadius=12)
        mk("UIStroke", b, "UIStroke", Color="#475569", Thickness=1)
    mk("Toggle", card, "RememberMe", Size=[1, 0, 0, 30], Text="تذكرني", TextColor3="#CBD5E1")
    btn = mk("TextButton", card, "Button1", Size=[1, 0, 0, 52], Text="تسجيل الدخول", TextSize=18,
             Action="Go to screen", ActionValue="Dashboard")
    mk("UICorner", btn, "UICorner", CornerRadius=14)
    mk("UIGradient", btn, "UIGradient", Color0="#0D99FF", Color1="#2563EB", Rotation=90)
    mk("ProgressBar", card, "LoadBar", Size=[1, 0, 0, 10], BackgroundColor3="#334155", Value=65)

    mk("TextLabel", s, "Footer", Position=[0.5, 0, 1, -40], Size=[0.9, 0, 0, 24], AnchorPoint=[0.5, 0.5],
       Text="v1.0 • جميع الحقوق محفوظة", TextSize=13, TextColor3="#64748B")
    mk("LocalScript", s, "LocalScript")

    d = Node("ScreenGui", "Dashboard", BackgroundColor3="#F1F5F9")
    p.screens.append(d)
    top = mk("Frame", d, "TopBar", Size=[1, 0, 0, 110], Position=[0, 0, 0, 0], BackgroundColor3="#0F172A")
    mk("TextLabel", top, "BarTitle", Position=[0, 20, 0, 56], Size=[0.7, 0, 0, 36], Text="لوحة التحكم",
       TextSize=24, Bold=True, TextColor3="#FFFFFF", TextXAlignment="Left")
    lst = mk("ScrollingFrame", d, "CardList", Position=[0, 0, 0, 120], Size=[1, 0, 1, -200],
             BackgroundTransparency=1)
    mk("UIListLayout", lst, "UIListLayout", Padding=12)
    mk("UIPadding", lst, "UIPadding", Left=16, Right=16, Top=8, Bottom=8)
    for i, (t, c) in enumerate((("المبيعات", "#0D99FF"), ("المستخدمون", "#10B981"), ("الإشعارات", "#F59E0B"))):
        cd = mk("Frame", lst, f"Card{i+1}", Size=[1, 0, 0, 96], BackgroundColor3="#FFFFFF")
        mk("UICorner", cd, "UICorner", CornerRadius=18)
        mk("UIStroke", cd, "UIStroke", Color="#E2E8F0", Thickness=1)
        mk("Frame", cd, f"Dot{i+1}", Position=[0, 16, 0.5, 0], Size=[0, 14, 0, 14], AnchorPoint=[0, 0.5],
           BackgroundColor3=c).add(Node("UICorner", "UICorner", CornerRadius=7))
        mk("TextLabel", cd, f"CardText{i+1}", Position=[0, 42, 0, 14], Size=[1, -58, 0, 30], Text=t,
           TextSize=20, Bold=True, TextXAlignment="Left", TextColor3="#0F172A")
        mk("ProgressBar", cd, f"Bar{i+1}", Position=[0, 42, 0, 60], Size=[1, -58, 0, 10],
           Value=40 + i * 25, FillColor3=c)
    back = mk("TextButton", d, "BackButton", Position=[0.5, 0, 1, -44], Size=[0.88, 0, 0, 52],
              AnchorPoint=[0.5, 0.5], Text="رجوع", Action="Go to screen", ActionValue="MainMenu",
              BackgroundColor3="#0F172A")
    mk("UICorner", back, "UICorner", CornerRadius=14)
    return p


def build_blank_project():
    """مشروع نظيف يبدأ بلوحة سطح مكتب فارغة دون محتوى أو قالب هاتف."""
    p = Project()
    p.settings["AppTitle"] = "Untitled GUI"
    p.screens.append(Node("ScreenGui", "MainScreen"))
    return p


# ---- v2.1: صوت + متصفح + خصائص تشغيل الفيديو ----
DEFAULTS["VideoFrame"].update(Muted=False, Controls=True, StartTime=0.0, EndTime=0.0, ScaleType="Fit",
                              NaturalW=0, NaturalH=0, NaturalDuration=0.0, LockAspect=True)
DEFAULTS["AudioPlayer"] = _d(_BASE, Size=[0, 360, 0, 64], BackgroundColor3="#1E293B", BackgroundTransparency=0.0,
                             Audio="", Title="", Volume=1.0, Looped=False, AutoPlay=False, StartTime=0.0, EndTime=0.0,
                             ShowControls=True, AccentColor3="#4F8CFF", TextColor3="#F1F5F9", NaturalDuration=0.0)
DEFAULTS["WebView"] = _d(_BASE, Size=[0, 640, 0, 400], BackgroundColor3="#FFFFFF", BackgroundTransparency=0.0,
                         Url="https://example.com", ClipsDescendants=True)
DEFAULTS["TextBox"]["MultiLine"] = False

for _k in ("ImageLabel", "ImageButton", "VideoFrame"):
    DEFAULTS[_k]["ScaleType"] = "Crop"
    DEFAULTS[_k]["LockAspect"] = False

DEFAULTS["VideoFrame"].update(Playing=True, Looped=True, Controls=False)

DEFAULTS["AudioPlayer"].update(ShowControls=False, Size=[0, 230, 0, 40])

DEFAULTS["VideoFrame"]["HasAudio"] = True
