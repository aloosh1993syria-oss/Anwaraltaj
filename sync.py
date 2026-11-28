import csv,io,json,urllib.request,urllib.parse
ID="14CZvds4D19tHYL7vy5xwIibjJSRft4KL853RMXN1Pv0"
def get(sheet=None):
    u=f"https://docs.google.com/spreadsheets/d/{ID}/gviz/tq?tqx=out:csv"
    if sheet: u+="&sheet="+urllib.parse.quote(sheet)
    return list(csv.reader(io.StringIO(urllib.request.urlopen(u,timeout=60).read().decode("utf-8"))))
rows=get()[1:]
def n(v):
    try:return int(float(v))
    except:return 0
items=[]
for x in rows:
    x=(x+[""]*9)[:9]
    if not x[0].strip() or not x[1].strip(): continue
    items.append({"code":x[0].strip(),"name":x[1].strip(),"u1":x[2].strip(),"u2":x[3].strip(),"c2":n(x[4]),"u3":x[5].strip(),"c3":n(x[6]),"cat":x[7].strip(),"sale":x[8].strip()})
st={}
try:
    for k in get("إعدادات"):
        if len(k)>1 and k[0].strip(): st[k[0].strip()]=k[1].strip()
except Exception as e: print("settings:",e)
json.dump({"items":items,"settings":st},open("items.json","w"),ensure_ascii=False,separators=(",",":"))
print(len(items))
