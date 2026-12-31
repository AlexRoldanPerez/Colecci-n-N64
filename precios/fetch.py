import os,subprocess,datetime,json,urllib.request,urllib.parse,re,time,sys,gzip,html,threading
UA={"User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131 Safari/537.36","Accept-Language":"es-ES,es","Accept-Encoding":"gzip"}
G=json.load(open('groups.json'))
def get(u,h={}):
    r=urllib.request.urlopen(urllib.request.Request(u,headers={**UA,**h}),timeout=40);b=r.read()
    return (gzip.decompress(b) if r.headers.get('Content-Encoding')=='gzip' else b).decode('utf8','replace')
def wp(q):
    d=json.loads(get("https://api.wallapop.com/api/v3/search?"+urllib.parse.urlencode({"source":"search_box","keywords":q,"order_by":"most_relevance","latitude":40.4168,"longitude":-3.7038}),{"X-DeviceOS":"0","Accept":"application/json"}))
    return [{"id":i["id"],"p":i["price"]["amount"],"t":i["title"],"d":i.get("description","")[:1200],"r":bool(i.get("reserved",{}).get("flag"))} for i in d["data"]["section"]["payload"]["items"]]
def vt(q):
    t=get("https://www.vinted.es/catalog?search_text="+urllib.parse.quote_plus(q));o=[]
    for x in dict.fromkeys(re.findall(r'title="([^"]{10,300}?€[^"]*)"',t)):
        x=html.unescape(x);m=re.match(r'(.*?), (?:marca:.*?, )?estado: .*?, ([\d.,]+) €',x)
        if m:
            n=m[2];n=n.replace(',','') if '.' in n else n.replace(',','.')
            o.append({"p":float(n),"t":m[1]})
    return o

def simple(a): return re.sub(r'\(.*?\)','',a).strip()
def first(gid,v): return [simple((v['k'].get('E') or v['k'].get('U') or v['k'].get('J'))[3:].split(' / ')[0])+" N64"]
def second(gid,v):
    base=first(gid,v)[0][:-4];q=[base+" Nintendo 64"]
    for a in v['al']:
        for p in a.split(' / '):
            p=simple(p)
            if p and p.lower()!=base.lower(): q.append(p+" N64")
    return list(dict.fromkeys(q))[:3]
def run(name,fn,pause,todo,queries,res):
    try: out=json.load(open(name+'.json'))
    except Exception: out={}
    bad=0
    for n,gid in enumerate(todo):
        if gid in out: continue
        acc=[]
        try:
            for q in queries(gid,G[gid]): acc+=fn(q);time.sleep(pause)
            out[gid]=acc;bad=0
        except Exception as e:
            print(name,gid,e,flush=True);bad+=1
            if '403' in str(e) or '429' in str(e) or bad>4: res[name]='PARADO';break
        if n%20==0: json.dump(out,open(name+'.json','w'));print(name,n,'de',len(todo),flush=True)
    json.dump(out,open(name+'.json','w'));res.setdefault(name,'ok');print(name,'FIN',len(out),res[name],flush=True)
def both(suf,todo,queries):
    res={};ts=[threading.Thread(target=run,args=(a+suf,fn,p,todo,queries,res)) for a,fn,p in (('wp',wp,.8),('vt',vt,1.2))]
    [t.start() for t in ts];[t.join() for t in ts];return res
def calc():
    subprocess.run([sys.executable,'-I','calc.py'],check=True);return json.load(open('market.json'))
def good(e): return any(e.get(t,[0,0])[1]>1 for t in 'cs')
if __name__=='__main__':
    # uso: python3 -I fetch.py AAAA-MM-DD   (se puede relanzar: sigue donde se quedo)
    hoy=datetime.date.fromisoformat(sys.argv[1]);r1=both('',list(G),first)
    m=calc()
    # los que no tienen precio en alguna region se buscan otra vez con otros nombres
    falta=[g for g,v in G.items() if not any(good(m.get(k,{})) for k in v['k'].values()) or ('E' in v['k'] and not good(m.get(v['k']['E'],{})))]
    print('segunda busqueda:',len(falta),flush=True);r2=both('2',falta,second);n1=len(m);m=calc();n2=len(m)
    prev=json.load(open('prev.json')) if os.path.exists('prev.json') else {'c':{}}
    keep=0
    for k,e in prev['c'].items():
        d=e.get('d') or prev.get('date')
        if k not in m and d and (hoy-datetime.date.fromisoformat(d)).days<=60: m[k]={**e,'d':d};keep+=1
    json.dump({'date':str(hoy),'c':m},open('market-doc.json','w'),ensure_ascii=False,separators=(',',':'))
    antes=sum('d' not in e for e in prev['c'].values())
    ok='PARADO' not in list(r1.values())+list(r2.values()) and n2>=.7*antes
    print('RESULTADO','OK' if ok else 'NO_GUARDAR','| con precio nuevo',n2,'(primera busqueda',n1,') | conservados de antes',keep,'| semana anterior',antes,'|',r1,r2)
