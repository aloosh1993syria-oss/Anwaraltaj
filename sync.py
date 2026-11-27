import csv, io, json, os, re, sys, urllib.request

SHEET_ID = "14CZvds4D19tHYL7vy5xwIibjJSRft4KL853RMXN1Pv0"
URL = f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/export?format=csv&gid=0"

# أسماء الأعمدة المقبولة بالشيت (أي واحد منها)
COLS = {
    "id":    ["الرمز", "الكود", "كود", "رمز المادة", "م", "#"],
    "name":  ["الصنف", "اسم المادة", "المادة", "الاسم"],
    "unit":  ["الوحدة"],
    "cat":   ["التصنيف", "المجموعة"],
    "price": ["السعر", "سعر المبيع", "الإفرادي", "الافرادي"],
    "out":   ["نفد", "نافد", "غير متوفر"],
}
CLEAN = re.compile(r"مناديل|محارم|ليبرس|حفاضات|فوط|منظف|جلي|صابون|مسحوق|كلور|معقم")
OUT_WORDS = {"نعم", "نفد", "نافد", "1", "yes", "y", "x", "true"}


def load_csv():
    path = os.environ.get("CSV_FILE")
    if path:
        return open(path, encoding="utf-8-sig", newline="").read()
    req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0"})
    return urllib.request.urlopen(req, timeout=60).read().decode("utf-8-sig")


def main():
    rows = list(csv.reader(io.StringIO(load_csv())))
    if not rows:
        sys.exit("empty sheet, items.json not changed")
    header = [c.strip() for c in rows[0]]
    idx = {}
    for key, names in COLS.items():
        for n in names:
            if n in header:
                idx[key] = header.index(n)
                break
    if "name" not in idx:
        sys.exit("column 'الصنف' not found, items.json not changed")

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
        if get(r, "out").lower() in OUT_WORDS:
            item.append(1)
        items.append(item)

    if len(items) < 5:
        sys.exit("too few rows read, items.json not changed")

    new = json.dumps(items, ensure_ascii=False, separators=(",", ":"))
    old = open("items.json", encoding="utf-8").read() if os.path.exists("items.json") else ""
    if new != old:
        open("items.json", "w", encoding="utf-8").write(new)
        print("items.json updated:", len(items), "items")
    else:
        print("no changes")


main()
