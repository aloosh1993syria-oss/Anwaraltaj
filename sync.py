import csv,io,json,re,urllib.request,urllib.parse
ID="12tQHdv3A0-9W66s-xIJZ3VkbjumE2EnzwlG2MsVPqlc"
def get(sheet=None):
    u=f"https://docs.google.com/spreadsheets/d/{ID}/gviz/tq?tqx=out:csv"
    if sheet: u+="&sheet="+urllib.parse.quote(sheet)
    return list(csv.reader(io.StringIO(urllib.request.urlopen(u,timeout=60).read().decode("utf-8"))))
def norm(s):
    s=re.sub(r"[\u200e\u200f\u202a-\u202e\u064b-\u0652\u0640]","",str(s))
    s=s.translate(str.maketrans("أإآىة","ااايه"))
    return re.sub(r"\s+"," ",s).strip().lower()
def n(v):
    try:return int(float(v))
    except:return 0
def price(v):
    v=str(v).translate(str.maketrans("٠١٢٣٤٥٦٧٨٩٫٬","0123456789.,"))
    v=re.sub(r"[^0-9.]","",v.replace(",",""))
    try:return float(v) if v else 0
    except:return 0
# أسماء البنود المقبولة (بأي كتابة للهمزات) -> الاسم الموحّد
KEYS={"نص الشريط":"نص الشريط","نص البانر":"نص الشريط","اظهار الشريط":"إظهار الشريط","اظهار البانر":"إظهار الشريط",
"اظهار الاسعار":"إظهار الأسعار","الدوام":"الدوام","وقت البيع":"وقت البيع","العنوان":"العنوان","الحد الادني":"الحد الأدنى"}
YES={"نعم","ايوه","اي","yes","true","1","on"}
NO={"لا","no","false","0","off"}
raw=get()
header=raw[0] if raw else []
rows=raw[1:]
st={}
err=""
try:
    for k in get("إعدادات"):
        if len(k)>1 and k[0].strip():
            key=KEYS.get(norm(k[0]),k[0].strip())
            val=k[1].strip()
            if key in("إظهار الشريط","إظهار الأسعار"):
                v=norm(val);val="نعم" if v in YES else "لا" if v in NO else val
            st[key]=val
except Exception as e:
    err=str(e);print("settings:",e)
show=st.get("إظهار الأسعار")=="نعم"
items=[];priced_in_sheet=0;first_raw=None
for x in rows:
    x=(x+[""]*10)[:10]
    if not x[0].strip() or not x[1].strip(): continue
    p=price(x[9])
    if p:
        priced_in_sheet+=1
        if first_raw is None:first_raw=x[9]
    it={"code":x[0].strip(),"name":x[1].strip(),"u1":x[2].strip(),"u2":x[3].strip(),"c2":n(x[4]),"u3":x[5].strip(),"c3":n(x[6]),"cat":x[7].strip(),"sale":x[8].strip()}
    if show and p: it["price"]=p   # الأسعار ما بتنكتب بالملف العام إلا إذا الإظهار = نعم
    items.append(it)
if len(items)<10:
    raise SystemExit("الشيت فاضي أو ناقص، ما تم التحديث")
dbg={"sync_version":3,"sheet_columns":len(header),"last_header":header[9] if len(header)>9 else None,
"settings_keys":list(st.keys()),"show_prices":show,"priced_in_sheet":priced_in_sheet,"first_price_raw":first_raw,"settings_error":err}
json.dump({"items":items,"settings":st,"debug":dbg},open("items.json","w"),ensure_ascii=False,separators=(",",":"))
print(len(items),"items | show prices:",show,"| priced in sheet:",priced_in_sheet,"| debug:",dbg)
