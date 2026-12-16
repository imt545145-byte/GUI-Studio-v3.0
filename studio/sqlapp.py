"""من ملف SQL (CREATE TABLE …) يبني تطبيق إدارة بيانات كامل يعمل: قائمة، بحث، إضافة، تعديل، حذف، قوائم للعلاقات (FK)، تصدير CSV.
البيانات تُحفظ داخل التطبيق (localStorage) وتبدأ من بيانات INSERT الموجودة في الملف."""
import json
import re
from pathlib import Path

from .model import Node
from .starter_projects import Ctx, PAL


def _strip(sql):
    sql = re.sub(r"/\*.*?\*/", " ", sql, flags=re.S)
    return re.sub(r"--[^\n]*|#[^\n]*", " ", sql)


def _ident(s):
    return re.sub(r'^[`"\[\']|[`"\]\']$', "", (s or "").strip().split(".")[-1].strip("`\"[]'"))


def _split_top(body):
    parts, depth, cur, q = [], 0, "", None
    for ch in body:
        if q:
            cur += ch
            if ch == q:
                q = None
            continue
        if ch in "'\"`":
            q = ch; cur += ch; continue
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
        if ch == "," and depth == 0:
            parts.append(cur.strip()); cur = ""
        else:
            cur += ch
    if cur.strip():
        parts.append(cur.strip())
    return parts


def _kind(typ):
    t = typ.lower()
    if re.search(r"enum|set\(", t):
        return "enum"
    if re.search(r"bool|bit|tinyint\(1\)", t):
        return "bool"
    if re.search(r"int|serial|decimal|numeric|float|double|real|money|number", t):
        return "number"
    if re.search(r"date|time", t):
        return "date"
    if re.search(r"text|json|blob|clob", t):
        return "long"
    return "text"


def parse_sql(text):
    sql = _strip(text)
    tables = []
    for m in re.finditer(r"CREATE\s+(?:TEMP(?:ORARY)?\s+)?TABLE\s+(?:IF\s+NOT\s+EXISTS\s+)?([\w`\"\[\]\.]+)\s*\(", sql, re.I):
        name = _ident(m.group(1))
        i, depth = m.end(), 1
        while i < len(sql) and depth:
            depth += {"(": 1, ")": -1}.get(sql[i], 0)
            i += 1
        body = sql[m.end(): i - 1]
        cols, pks, fks = [], [], {}
        for part in _split_top(body):
            if re.match(r"(PRIMARY\s+KEY|FOREIGN\s+KEY|UNIQUE|CONSTRAINT|CHECK|INDEX|KEY|FULLTEXT)\b", part, re.I):
                pk = re.search(r"PRIMARY\s+KEY\s*\(([^)]*)\)", part, re.I)
                if pk:
                    pks += [_ident(x) for x in pk.group(1).split(",")]
                fk = re.search(r"FOREIGN\s+KEY\s*\(([^)]*)\)\s*REFERENCES\s+([\w`\"\[\]\.]+)\s*\(([^)]*)\)", part, re.I)
                if fk:
                    fks[_ident(fk.group(1))] = (_ident(fk.group(2)), _ident(fk.group(3)))
                continue
            cm = re.match(r"([`\"\[]?[\w ]+?[`\"\]]?)\s+([A-Za-z_]+(?:\s*\([^)]*\))?(?:\s+(?:UNSIGNED|VARYING|PRECISION))?)(.*)$", part, re.S)
            if not cm:
                continue
            cname, typ, rest = _ident(cm.group(1)), cm.group(2).strip(), cm.group(3) or ""
            col = {"n": cname, "type": typ, "kind": _kind(typ), "pk": bool(re.search(r"PRIMARY\s+KEY", rest, re.I)),
                   "nn": bool(re.search(r"NOT\s+NULL", rest, re.I)), "auto": bool(re.search(r"AUTO_?INCREMENT|SERIAL|IDENTITY|GENERATED", rest + typ, re.I)), "opts": [], "fk": None}
            if col["kind"] == "enum":
                col["opts"] = re.findall(r"'([^']*)'", typ)
            rf = re.search(r"REFERENCES\s+([\w`\"\[\]\.]+)\s*\(([^)]*)\)", rest, re.I)
            if rf:
                col["fk"] = [_ident(rf.group(1)), _ident(rf.group(2))]
            cols.append(col)
        for c in cols:
            if c["n"] in pks:
                c["pk"] = True
            if c["n"] in fks:
                c["fk"] = list(fks[c["n"]])
        if cols:
            tables.append({"name": name, "cols": cols, "seed": []})
    byname = {t["name"].lower(): t for t in tables}
    for m in re.finditer(r"INSERT\s+(?:INTO|OR\s+\w+\s+INTO)\s+([\w`\"\[\]\.]+)\s*(\(([^)]*)\))?\s*VALUES\s*(.+?);", sql, re.I | re.S):
        t = byname.get(_ident(m.group(1)).lower())
        if not t:
            continue
        names = [_ident(x) for x in m.group(3).split(",")] if m.group(3) else [c["n"] for c in t["cols"]]
        for tup in re.findall(r"\(((?:[^()']|'(?:[^']|'')*')*)\)", m.group(4)):
            vals = []
            for v in _split_top(tup):
                v = v.strip()
                if v.upper() == "NULL":
                    vals.append("")
                elif v.startswith("'") and v.endswith("'"):
                    vals.append(v[1:-1].replace("''", "'"))
                else:
                    vals.append(v)
            if len(t["seed"]) < 300:
                t["seed"].append(dict(zip(names, vals)))
    return tables


JS = r"""
const T = __SCHEMA__;
const P = T.prefix, KEY = "sqlapp:" + T.name;
let rows = gui.load(KEY, null);
if (rows === null) { rows = T.seed.map(r => Object.assign({}, r)); gui.save(KEY, rows); }
let sel = -1, clones = [];
const tpl = gui.find(P + "_Row"); tpl.hide();
const search = gui.find(P + "_Search");
const F = {}; T.cols.forEach(c => { F[c.n] = gui.find(P + "_F_" + c.n); });
function fkOptions(c) { if (!c.fk) return c.opts; const other = gui.load("sqlapp:" + c.fk[0], []); return other.map(r => String(r[c.fk[1]])).filter(v => v !== ""); }
function fillSelects() { T.cols.forEach(c => { if (F[c.n] && (c.kind === "enum" || c.fk)) { const o = fkOptions(c); const cur = F[c.n].Text; if (o.length) { F[c.n].setOptions(o); if (cur && o.includes(cur)) F[c.n].Text = cur; } } }); }
fillSelects(); setTimeout(fillSelects, 150);
function val(c) { const f = F[c.n]; return c.kind === "bool" ? f.Checked : f.Text; }
function setVal(c, v) { const f = F[c.n]; if (c.kind === "bool") f.Checked = (v === true || v === "1" || v === 1 || String(v).toLowerCase() === "true"); else f.Text = v === undefined || v === null ? "" : String(v); }
function match(r, q) { return !q || Object.values(r).some(v => String(v).toLowerCase().includes(q)); }
function render() {
  clones.forEach(c => c.remove()); clones = [];
  const q = search.Text.trim().toLowerCase(); let n = 0;
  rows.forEach((r, i) => {
    if (!match(r, q)) return; n++;
    const row = gui.clone(P + "_Row"); clones.push(row);
    T.show.forEach(cn => { const cell = row.find(P + "_C_" + cn); if (cell) cell.Text = r[cn] === undefined ? "" : String(r[cn]); });
    row.onClick(() => select(i));
    if (i === sel) row.el.style.outline = "2px solid __ACC__";
  });
  gui.find(P + "_Count").Text = rows.length + " records" + (q ? "  •  " + n + " shown" : "");
}
function select(i) { fillSelects(); sel = i; T.cols.forEach(c => setVal(c, rows[i][c.n])); gui.find(P + "_Status").Text = "Editing record #" + (i + 1); render(); }
function clearForm() { fillSelects(); sel = -1; T.cols.forEach(c => { const f = F[c.n]; if (c.kind === "bool") f.Checked = false; else f.Text = ""; }); gui.find(P + "_Status").Text = "New record"; render(); }
function save() {
  const rec = {}; const msgs = [];
  T.cols.forEach(c => { let v = val(c);
    if (c.pk && c.auto && (v === "" || v === undefined) && sel < 0) { v = String(rows.reduce((m, r) => Math.max(m, parseInt(r[c.n]) || 0), 0) + 1); }
    if (c.nn && !c.auto && (v === "" || v === undefined) && c.kind !== "bool") msgs.push(c.n + " is required");
    if (c.kind === "number" && v !== "" && isNaN(Number(v))) msgs.push(c.n + " must be a number");
    rec[c.n] = c.kind === "bool" ? !!v : v; });
  if (msgs.length) { gui.alert(msgs.join("\n")); return; }
  const pk = T.cols.find(c => c.pk);
  if (pk && rows.some((r, i) => i !== sel && String(r[pk.n]) === String(rec[pk.n]))) { gui.alert(pk.n + " already exists"); return; }
  if (sel >= 0) rows[sel] = rec; else { rows.push(rec); sel = rows.length - 1; }
  gui.save(KEY, rows); gui.find(P + "_Status").Text = "Saved ✔"; render();
}
function del() { if (sel < 0) return gui.alert("Select a record first"); rows.splice(sel, 1); gui.save(KEY, rows); clearForm(); }
function csv() { const h = T.cols.map(c => c.n).join(","); const b = rows.map(r => T.cols.map(c => '"' + String(r[c.n] === undefined ? "" : r[c.n]).replace(/"/g, '""') + '"').join(",")).join("\n"); gui.copy(h + "\n" + b); gui.alert("CSV copied to clipboard (" + rows.length + " rows)"); }
gui.find(P + "_Save").onClick(save); gui.find(P + "_Delete").onClick(del); gui.find(P + "_New").onClick(clearForm);
gui.find(P + "_Csv").onClick(csv); search.onInput(render);
render();
"""


def build_sql_screens(project, tables, pal="slate"):
    pal = PAL[pal]
    tables = tables[:12]
    screens = []
    home = Node("ScreenGui", project.unique_name("DatabaseHome"), DisplaySize="Custom", Width=1280, Height=720, BackgroundColor3=pal["bg"])
    project.screens.append(home); screens.append(home)
    c = Ctx(project, home, pal)
    c.text(home, 60, 50, 800, 50, "Database Manager", 38, bold=True, name="HomeTitle")
    c.text(home, 60, 104, 900, 28, f"{len(tables)} tables imported from SQL — every table has a working manager (add, edit, delete, search, CSV).", 15, pal["muted"], name="HomeSub")
    for i, t in enumerate(tables):
        x, y = 60 + (i % 4) * 300, 170 + (i // 4) * 190
        cd = c.card(home, x, y, 280, 170, f"TableCard{i+1}", 18)
        c.thumb(cd, 18, 18, 46, 46, "▦", "TableIcon", 12)
        c.text(cd, 76, 20, 190, 26, t["name"], 18, bold=True, name="TableName")
        c.text(cd, 76, 46, 190, 20, f"{len(t['cols'])} columns • {len(t['seed'])} sample rows", 12, pal["muted"], name="TableInfo")
        c.text(cd, 18, 80, 244, 36, ", ".join(x["n"] for x in t["cols"][:6]) + ("…" if len(t["cols"]) > 6 else ""), 12, pal["muted"], name="TableCols")
        c.button(cd, 18, 122, 244, 36, "Open", r=10, action="Go to screen", value=f"{_safe(t['name'])}Manager", name=f"OpenTable{i+1}")
    for ti, t in enumerate(tables):
        P = _safe(t["name"])
        s = Node("ScreenGui", project.unique_name(P + "Manager"), DisplaySize="Custom", Width=1280, Height=720, BackgroundColor3=pal["bg"])
        project.screens.append(s); screens.append(s)
        cx = Ctx(project, s, pal)
        sb = cx.box(s, 0, 0, 220, 720, pal["panel"], name="Sidebar")
        cx.button(sb, 12, 14, 196, 36, "⌂  Home", pal["card"], pal["fg"], 10, "Go to screen", home.name, "HomeBtn", size=13)
        for j, o in enumerate(tables):
            cx.button(sb, 12, 62 + j * 44, 196, 38, "▦  " + o["name"], pal["accent"] if j == ti else pal["panel"], "#FFFFFF" if j == ti else pal["muted"], 10,
                      "Go to screen", f"{_safe(o['name'])}Manager", f"Nav{j+1}", size=13, alpha=0 if j == ti else 1)
        cx.text(s, 244, 20, 500, 40, t["name"], 28, bold=True, name=f"{P}_Title")
        cx.text(s, 244, 62, 400, 20, "0 records", 13, pal["muted"], name=f"{P}_Count")
        cx.inp(s, 244, 92, 400, 40, "Search…", f"{P}_Search", 20)
        cx.button(s, 656, 92, 100, 40, "＋ New", r=20, action="None", value="", name=f"{P}_New", size=13)
        cx.button(s, 768, 92, 100, 40, "CSV", pal["card"], pal["fg"], 20, "None", "", f"{P}_Csv", size=13, stroke=pal["line"])
        show = [c["n"] for c in t["cols"][:6]]
        cw = 624 / max(1, len(show))
        hdr = cx.box(s, 244, 146, 624, 34, pal["panel"], 8, "ListHeader")
        for k, cn in enumerate(show):
            cx.text(hdr, 10 + k * cw, 0, cw - 8, 34, cn.upper(), 11, pal["muted"], True, "Left", "ColHeader")
        lst = cx.add(s, "ScrollingFrame", f"{P}_List", 244, 186, 624, 510, BackgroundTransparency=1)
        lst.add(Node("UIListLayout", "UIListLayout", Padding=4))
        row = cx.box(lst, 0, 0, 624, 40, pal["card"], 8, f"{P}_Row", stroke=pal["line"]); row.props["Size"] = [1, 0, 0, 40]
        for k, cn in enumerate(show):
            cx.text(row, 10 + k * cw, 0, cw - 12, 40, cn, 13, name=f"{P}_C_{cn}")
        form = cx.card(s, 892, 20, 368, 676, f"{P}_FormCard", 16)
        cx.text(form, 18, 14, 330, 26, "Record", 17, bold=True, name="FormTitle")
        cx.text(form, 18, 40, 330, 18, "New record", 12, pal["accent"], name=f"{P}_Status")
        fy = 70
        for col in t["cols"][:10]:
            cx.text(form, 18, fy, 330, 16, col["n"] + ("  *" if col["nn"] else "") + ("  🔑" if col["pk"] else "") + ("  → " + col["fk"][0] if col["fk"] else ""), 11, pal["muted"], name="FieldLabel")
            nm = f"{P}_F_{col['n']}"
            if col["kind"] == "bool":
                cx.toggle(form, 18, fy + 18, 330, 30, "Yes / No", False, nm)
                fy += 56
            elif col["kind"] == "enum" or col["fk"]:
                d = cx.add(form, "Dropdown", nm, 18, fy + 18, 330, 34, Text=", ".join(col["opts"]) or "—", TextColor3=pal["fg"], BackgroundColor3=pal["bg"], BackgroundTransparency=0, TextXAlignment="Left")
                d.add(Node("UICorner", "UICorner", CornerRadius=8)); d.add(Node("UIStroke", "UIStroke", Color=pal["line"], Thickness=1))
                fy += 58
            elif col["kind"] == "long":
                cx.inp(form, 18, fy + 18, 330, 70, col["type"], nm, 8).props["MultiLine"] = True
                fy += 96
            else:
                cx.inp(form, 18, fy + 18, 330, 34, col["type"], nm, 8)
                fy += 58
        cx.button(form, 18, 620, 106, 40, "Save", r=10, action="None", value="", name=f"{P}_Save", size=14)
        cx.button(form, 132, 620, 106, 40, "Delete", "#B91C1C", "#FFFFFF", 10, "None", "", f"{P}_Delete", size=14)
        cx.button(form, 246, 620, 104, 40, "Clear", pal["bg"], pal["fg"], 10, "None", "", f"{P}_ClearBtn", size=14, stroke=pal["line"])
        schema = {"name": t["name"], "prefix": P, "show": show, "cols": [{k: c[k] for k in ("n", "kind", "pk", "nn", "auto", "opts", "fk")} for c in t["cols"][:10]],
                  "seed": [{c["n"]: r.get(c["n"], "") for c in t["cols"][:10]} for r in t["seed"]]}
        src = JS.replace("__SCHEMA__", json.dumps(schema, ensure_ascii=False)).replace("__ACC__", pal["accent"])
        cx.add(s, "LocalScript", P + "Logic", 0, 0, 10, 10, Source=src.strip() + "\n")
    return screens


def _safe(n):
    return re.sub(r"\W+", "", n.title().replace("_", ""))[:24] or "Table"
