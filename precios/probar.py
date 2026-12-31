# Comprueba si las tiendas responden desde aquí (solo 3 búsquedas en cada una).
import sys,json,time
sys.argv=['x'];sys.path.insert(0,'.')
from fetch import wp,vt
r={}
for n,f in (('wallapop',wp),('vinted',vt)):
    r[n]=[]
    for q in ('Mario Kart 64 N64','Banjo-Tooie N64','Hexen N64'):
        try: r[n].append(len(f(q)))
        except Exception as e: r[n].append(str(e)[:120])
        time.sleep(2)
json.dump(r,open('prueba.json','w'));print(r)
