import json,re,unicodedata,statistics as S,sys
G=json.load(open('groups.json'));W=json.load(open('wp.json'));V=json.load(open('vt.json'))
import os
for _n,_d in (('wp2.json',W),('vt2.json',V)):
    if os.path.exists(_n):
        for _k,_v in json.load(open(_n)).items(): _d['2|'+_k]=_v
ROM={'ii':'2','iii':'3','iv':'4'}
STOP=set('the of and a an s 64 n64 nintendo de y no to el la nintendo64 featuring starring in vs with'.split())
def nm(s): return unicodedata.normalize('NFD',s.lower()).encode('ascii','ignore').decode()
def tk(s):
    s=re.sub(r"[’'`´]s\b",'s',nm(s));s=re.sub(r"[’'.]",'',s);s=re.sub(r'(?<=[a-z])-(?=[a-z]\b)',' ',s)
    s=re.sub(r'\b(golden)\s+(eye)\b','goldeneye',s);s=re.sub(r'\bstarfox\b','star fox',s);s=re.sub(r'\bstarwars\b','star wars',s);s=re.sub(r'\bjet force\b','jetforce',s)
    s=re.sub(r'\bsmash brothers\b','smash bros',s);s=re.sub(r'\bv-?rally\b','vrally',s);s=re.sub(r'\b(19)(9\d)\b',r'\2',s);s=re.sub(r'\bf-?1\b','f1',s);s=re.sub(r'\bf zero\b|\bf-zero\b','fzero',s)
    return {ROM.get(t,t) for t in re.findall(r'[a-z0-9]+',s)}-STOP
EX={'FIFA: Road to World Cup 98':['fifa 98'],'The Legend of Zelda: Ocarina of Time':['zelda ocarina'],"The Legend of Zelda: Majora's Mask":['zelda majora','zelda majoras'],'GoldenEye 007':['goldeneye'],'Turok 2: Seeds of Evil':['turok 2'],'Turok: Dinosaur Hunter':['turok'],'Turok 3: Shadow of Oblivion':['turok 3'],'Super Smash Bros.':['smash bros'],'Star Wars Episode I: Racer':['star wars racer','episode 1 racer'],'Star Wars: Rogue Squadron':['rogue squadron'],'Star Wars: Shadows of the Empire':['shadows empire'],'Rayman 2: The Great Escape':['rayman 2'],'Kirby 64: The Crystal Shards':['kirby 64','kirby'],'1080° Snowboarding':['1080'],"Conker's Bad Fur Day":['conker','conkers'],"Mystical Ninja 2 / Goemon's Great Adventure":['mystical ninja 2','goemon 2'],'Mystical Ninja Starring Goemon':['mystical ninja','goemon'],'International Superstar Soccer 64':['iss 64','iss'],"International Superstar Soccer '98":['iss 98'],'International Superstar Soccer 2000':['iss 2000'],'Xena: Talisman of Fate':['xena'],'Castlevania: Legacy of Darkness':['castlevania legacy'],"Tony Hawk's Pro Skater":['tony hawks','tony hawk'],"Tony Hawk's Pro Skater 2":['tony hawks 2','tony hawk 2'],'Mission: Impossible':['mission impossible'],"Kobe Bryant's NBA Courtside":['nba courtside','kobe bryant'],'Star Fox 64 / Lylat Wars':['lylat wars','star fox'],'Jet Force Gemini':['jet force'],'V-Rally Edition 99':['v-rally','v-rally 99'],'F-1 World Grand Prix':['f1 world grand prix'],'F-1 World Grand Prix II':['f1 world grand prix 2'],"South Park: Chef's Luv Shack":['south park chefs','chefs luv shack'],'Armorines: Project S.W.A.R.M.':['armorines'],"Bomberman 64":['bomberman 64','bomberman'],'Shadow Man':['shadowman'],'Quake 64':['quake'],'Carmageddon 64':['carmageddon']}
AL=[]
miss=[k for k in EX if k not in G]
for g,v in G.items():
    for a in v['al']:
        for p in a.split(' / '):
            for q in [p]+re.findall(r'\((.*?)\)',p):
                t=tk(re.sub(r'\(.*?\)','',q) if q is p else q)
                if t: AL.append((frozenset(t),g))
    for a in EX.get(g,[]): AL.append((frozenset(tk(a)),g))
AL=list(set(AL))
def match(title):
    t=tk(title);h=[(a,g) for a,g in AL if a<=t]
    if not h: return None
    mx=[(a,g) for a,g in h if not any(a<b for b,_ in h)]
    gs={g for _,g in mx}
    if len(gs)!=1: return None
    a=max((a for a,_ in mx),key=len);r=t-a
    full=set().union(*[x for x,g in AL if g in gs])
    if (r-full)&{'2','3'}: return None
    if t&{'fifa','nba','nhl','nfl','madden','iss','soccer','football','wwf','f1','tennis','hockey','pes','nascar'} and r&{'97','98','99','2000','2001'}: return None
    return gs.pop()
BAD=re.compile(r"r[e€]p[r]?[o0€]|\brepr|reposici|custom|fan ?made|hech[oa] por|hecha a mano|artesan|pegatina|sticker|\blabel\b|etiqueta (de )?reempl|revista|rivista|magazin|guias?\b|\bguide\b|soundtrack|\bost\b|poster|\bfigura|llavero|camiseta|\blot[eo]?s?\b|\blotto\b|\bpack\b|\bbundle\b|\bconsola\b|\bconsole\b|\bvarios\b|\bjuegos\b|\bjeux\b|\bgiochi\b|\bspiele\b|evercade|switch|\bwii|\bps ?[1-5]\b|\bpsx\b|playstation|gamecube|game cube|\bxbox|\b3?ds\b|game ?boy|\bgb[ac]?\b|dreamcast|saturn|\bsnes\b|super nintendo|mega ?drive|flash ?cart|everdrive|\bcarta\b|cromo|\bvhs\b|\bdvd\b|\bcd\b|soporte|\bstand\b|cover art|caratula|\bcase\b|protector|precintad|sealed|\bvga\b|\bwata\b|graded|grading|\bmando\b|\bcables?\b|\b3d\b|limitada|limited|coleccionista|collector|cuadro|\btaza\b|empty|vaci[ao]|\bvide\b|vuota|\bleer\b.*box|averiad|no funciona|para piezas|\bcaja r\b|replica|\bdemo\b|not for resale",re.I)
PART=re.compile(r"^\W*(solo |only )?(caja|box|boite|scatola|insert|inserto|manual|manuel|notice|instrucciones|instruction|libretto|anleitung|booklet|inlay|cale)\b|\bsolo (la )?(caja|manual)|\b(manual|notice|caja|box|libretto|anleitung)( de instrucciones)?( original)? (de|del|for|pour|di|only|sola?)\b",re.I)
JAP=re.compile(r"\bjap|\bjpn?\b|\bjp\b|ntsc[- ]?j|giappon|日本|import(ado)? de japon",re.I)
USA=re.compile(r"\busa\b|\bus\b|ntsc[- ]?u|\bntsc\b|americ[ao]n[oa]?\b|american",re.I)
PAL=re.compile(r"\bpal\b|\beur\b|\besp\b|espan|\bukv\b",re.I)
CMP=re.compile(r"complet|\bcib\b|\bcaja\b|\bboite\b|\bboxed\b|\bbox\b|\bscatola\b|\bovp\b|en boite|con scatola",re.I)
NOB=re.compile(r"sin (la )?caja|no (tiene|incluye|trae|viene con|dispone de) (la )?caja|sans boite|senza scatola|ohne ovp|no box|solo (el )?(cartucho|juego)|cartucho suelto|juego suelto|\bloose\b|cartouche seule|solo cartuccia|caja (de )?(plastico|acrilic|protec|univer|no orig|r)|caja (no )?(es )?(no )?original no|caja (es )?(una )?(copia|impres|nueva)|funda",re.I)
CART=re.compile(r"cartucho|cartouche|cartuccia|cartridge|\bmodul\b|\bsuelto\b|\bloose\b|\bsin caja\b|solo (el )?juego|\bcart\b",re.I)
def reg(t,g):
    k=G[g]['k']
    if JAP.search(t): r='J'
    elif PAL.search(t): r='E'
    elif USA.search(t): r='U'
    elif 'E' in k: r='E'
    elif len(k)==1: r=next(iter(k))
    else: return None
    return k.get(r)
rows={};seen=set()
def add(src,title,desc,p,uid):
    if uid in seen or p<3 or p in (9999,): return
    T=nm(title);D=nm(desc)
    if not re.search(r'n ?64|nintendo ?64',T+' '+D[:300]): return
    if BAD.search(T) or PART.search(T): return
    if re.search(r'r[e€]pr[o0€]|repro\b|reproducc|hecha? por fans|flash|sin probar',D) or ('€' in desc and re.search(r'r€p',desc.lower())): return
    if re.search(r'\bpack\b|\blote\b|varios juegos|tres videojuegos|dos (video)?juegos|precio por (cada )?|cada uno|c/u',D[:300]): return
    g=match(title)
    if not g: return
    k=reg(T+' '+D[:500],g)
    if not k: return
    A=T+' . '+D
    if NOB.search(A): kind='s' if CART.search(A) or re.search('sin (la )?caja|solo',A) else None
    elif CMP.search(A): kind='c'
    elif CART.search(A): kind='s'
    else: kind=None
    if not kind: return
    seen.add(uid);rows.setdefault(k,{'c':[],'s':[]})[kind].append((p,src,title))
for l in W.values():
    for i in l:
        if not i['r']: add('W',i['t'],i['d'],i['p'],i['id'])
for l in V.values():
    for i in l: add('V',i['t'],'',i['p'],('v',i['t'],i['p']))
def clean(l):
    if len(l)<3: return l
    m=S.median(x[0] for x in l);return [x for x in l if m/3<=x[0]<=m*3]
out={}
for k,v in rows.items():
    e={}
    for t in 'cs':
        l=clean(v[t]);
        if l: ps=sorted(x[0] for x in l);e[t]=[round(S.median(ps)),len(ps),round(ps[0]),round(ps[-1])]
    # suelto mas caro que completo: dato poco fiable
    if 'c' in e and 's' in e and e['c'][0]<e['s'][0]:
        w='c' if e['c'][1]<=e['s'][1] else 's';del e[w]
    if e: out[k]=e
json.dump(out,open('market.json','w'),ensure_ascii=False)
if __name__=='__main__':
    print('sin grupo',miss)
    for r in 'EUJ':
        ks=[k for k in out if k[1]==r];tot=sum(r in v['k'] for v in G.values())
        print(r,'con dato',len(ks),'de',tot,'| completo≥2',sum(out[k].get('c',[0,0])[1]>1 for k in ks),'| suelto≥2',sum(out[k].get('s',[0,0])[1]>1 for k in ks))
    for a in sys.argv[1:]:
        k=a;print('\n',k,out.get(k));[print('   ',t,sorted(rows.get(k,{}).get(t,[]))) for t in 'cs']
