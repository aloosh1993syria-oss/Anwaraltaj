import csv,io,json,re,urllib.request,urllib.parse
ID="12tQHdv3A0-9W66s-xIJZ3VkbjumE2EnzwlG2MsVPqlc"
def get(sheet=None):
    u=f"https://docs.google.com/spreadsheets/d/{ID}/gviz/tq?tqx=out:csv"
    if sheet: u+="&sheet="+urllib.parse.quote(sheet)
    return list(csv.reader(io.StringIO(urllib.request.urlopen(u,timeout=60).read().decode("utf-8"))))
rows=get()[1:]
def n(v):
    try:return int(float(v))
    except:return 0
def price(v):
    v=str(v).translate(str.maketrans("٠١٢٣٤٥٦٧٨٩٫٬","0123456789.,"))
    v=re.sub(r"[^0-9.]","",v.replace(",",""))
    try:return float(v) if v else 0
    except:return 0
st={}
try:
    for k in get("إعدادات"):
        if len(k)>1 and k[0].strip(): st[k[0].strip()]=k[1].strip()
except Exception as e: print("settings:",e)
show=st.get("إظهار الأسعار","").strip()=="نعم"
items=[]
for x in rows:
    x=(x+[""]*10)[:10]
    if not x[0].strip() or not x[1].strip(): continue
    it={"code":x[0].strip(),"name":x[1].strip(),"u1":x[2].strip(),"u2":x[3].strip(),"c2":n(x[4]),"u3":x[5].strip(),"c3":n(x[6]),"cat":x[7].strip(),"sale":x[8].strip()}
    p=price(x[9])
    if show and p: it["price"]=p   # الأسعار ما بتنكتب بالملف العام إلا إذا الإظهار = نعم
    items.append(it)
if len(items)<10:
    raise SystemExit("الشيت فاضي أو ناقص، ما تم التحديث")
json.dump({"items":items,"settings":st},open("items.json","w"),ensure_ascii=False,separators=(",",":"))
print(len(items),"items | show prices:",show,"| items with price:",sum(1 for i in items if i.get("price")))
