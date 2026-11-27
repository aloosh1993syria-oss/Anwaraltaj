import csv, io, json, os, re, sys, urllib.parse, urllib.request

SHEET_ID = "14CZvds4D19tHYL7vy5xwIibjJSRft4KL853RMXN1Pv0"
ITEMS_URL = f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/export?format=csv&gid=0"
SETTINGS_SHEET = "إعدادات"
SETTINGS_URL = (f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/gviz/tq?tqx=out:csv&sheet="
                + urllib.parse.quote(SETTINGS_SHEET))

COLS = {
    "id":    ["الرمز", "الكود", "كود", "رمز المادة", "م", "#"],
    "name":  ["الصنف", "اسم المادة", "المادة", "الاسم"],
    "unit":  ["الوحدة"],
    "cat":   ["التصنيف", "المجموعة"],
    "price": ["السعر", "سعر المبيع", "الإفرادي", "الافرادي"],
    "out":   ["نفد", "نافد", "غير متوفر"],
}
CLEAN = re.compile(r"مناديل|محارم|ليبرس|حفاضات|فوط|منظف|جلي|صابون|مسحوق|كلور|معقم")
YES = {"نعم", "نفد", "نافد", "1", "yes", "y", "x", "true", "ظاهر", "اظهار", "إظهار"}


def fetch(url, env_name):
    path = os.environ.get(env_name)
    if path:
        return open(path, encoding="utf-8-sig", newline="").read()
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    return urllib.request.urlopen(req, timeout=60).read().decode("utf-8-sig")


def parse_items(text):
    rows = list(csv.reader(io.StringIO(text)))
    if not rows:
        return None
    header = [c.strip() for c in rows[0]]
    idx = {}
    for key, names in COLS.items():
        for n in names:
            if n in header:
                idx[key] = header.index(n)
                break
    if "name" not in idx:
        print("warning: column 'الصنف' not found")
        return None

    def get(r, key):
        i = idx.get(key)
        return r[i].strip() if i is not None and i < len(r) else ""

    items, seen = [], set()
    for n, r in enumerate(rows[1:], start=1):
        name = get(r, "name")
        if not name:
            continue
        raw_id = get(r, "id") or str(n)
        item_id = int(raw_id) if raw_id.isdigit() else raw_id
        if item_id in seen:
            continue
        seen.add(item_id)
        digits = re.sub(r"[^\d]", "", get(r, "price").split(".")[0])
        price = int(digits) if digits else 0
        cat = get(r, "cat") or ("منظفات" if CLEAN.search(name) else "مواد غذائية")
        item = [item_id, name, get(r, "unit") or "قطعة", price, cat]
        if get(r, "out").lower() in YES:
            item.append(1)
        items.append(item)
    if len(items) < 5:
        print("warning: too few items read")
        return None
    return items


def norm(s):
    s = re.sub(r"\(.*?\)|（.*?）", "", s)
    s = re.sub(r"[\u064B-\u0652\u0640]", "", s)
    for a, b in (("أ", "ا"), ("إ", "ا"), ("آ", "ا"), ("ى", "ي"), ("ة", "ه")):
        s = s.replace(a, b)
    s = re.sub(r"[^\w\s]|_", " ", s)
    return " ".join(s.split())


def key_for(label):
    n = norm(label)
    if "بانر" in n:
        return "banner_on" if any(w in n for w in ("اظهار", "عرض", "تشغيل", "تفعيل")) else "banner_text"
    if "اسعار" in n or "السعر" in n:
        return "prices"
    if "وقت البيع" in n:
        return "sale_hours"
    if "الدوام" in n:
        return "hours"
    if "العنوان" in n:
        return "address"
    if "الحد الادني" in n or "الحد الادنى" in n:
        return "min_order"
    return None


def parse_settings(text):
    vals = {}
    for r in csv.reader(io.StringIO(text)):
        if not r:
            continue
        k = key_for(r[0])
        if k:
            vals[k] = r[1].strip() if len(r) > 1 else ""
    if not vals:
        print("warning: no known rows in settings sheet")
        return None
    yes = lambda v: v.strip().lower() in YES
    return {
        "showPrices": yes(vals.get("prices", "")),
        "banner": {"text": vals.get("banner_text", ""), "active": yes(vals.get("banner_on", ""))},
        "hours": vals.get("hours", ""),
        "saleHours": vals.get("sale_hours", ""),
        "address": vals.get("address", ""),
        "minOrder": vals.get("min_order", ""),
    }


def main():
    old_text, old_items, old_settings = "", None, None
    if os.path.exists("items.json"):
        old_text = open("items.json", encoding="utf-8").read()
        try:
            o = json.loads(old_text)
            old_items = o if isinstance(o, list) else o.get("items")
            old_settings = None if isinstance(o, list) else o.get("settings")
        except Exception:
            pass

    items = settings = None
    try:
        items = parse_items(fetch(ITEMS_URL, "CSV_FILE"))
    except Exception as e:
        print("warning: items fetch failed:", e)
    try:
        settings = parse_settings(fetch(SETTINGS_URL, "SETTINGS_FILE"))
    except Exception as e:
        print("warning: settings fetch failed:", e)

    items = items or old_items
    settings = settings or old_settings
    if not items:
        print("nothing to write")
        return
    new = json.dumps({"items": items, "settings": settings or {}}, ensure_ascii=False, separators=(",", ":"))
    if new != old_text:
        open("items.json", "w", encoding="utf-8").write(new)
        print("items.json updated:", len(items), "items")
    else:
        print("no changes")


main()
