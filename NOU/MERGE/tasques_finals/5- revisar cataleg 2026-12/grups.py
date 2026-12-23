"""Quins registres del catàleg anterior se separen, es mouen o s'uneixen."""
from fonts import *
key=lambda x:x['src'][:3]+x['id']
ALL={**{key(x):x for x in info.values()},**{key(x):x for x in pyr.values()}}
# separacions: índex -> (fonts que es queden, [grups nous])
SPLIT={482:(['ref7628'],[['pyr694']]),1423:(['pyr539','ref3874'],[['ref7573']]),1441:(['ref6042','pyr1068'],[['ref3459']]),317:(['pyr1391'],[['ref6753']]),
 364:(['pyr1493'],[['ref5266']]),1465:(['pyr517','ref3872'],[['ref8651']]),344:(['pyr1619'],[['ref4900']]),38:(['pyr162'],[]),21:(['ref7416'],[]),193:(['pyr1427'],[]),96:(['ref5524'],[])}
MOVE={667:['ref3741'],19:['pyr1204'],101:['pyr248'],918:['pyr1470'],670:['ref7573'],653:['ref3459'],1242:['ref5266']}
# fonts que en separar-se no fan refugi nou: ja en tenen un altre (vegeu MOVE)
REUNITS={'ref7573','ref3459','ref5266'}
# duplicats: el segon desapareix i passa les fonts al primer
MERGE={1439:1262,403:1204,1493:1059,195:596,1539:885,236:765,276:652,303:678,442:935,525:1231,1288:122,74:846,1341:388,8:746,976:285,1227:110,223:590,143:1444,400:1101,33:38,53:690,21:809,504:544,918:933}
MERGE={v:k for k,v in MERGE.items()}   # {perd: guanya}
GONE=[]   # s'omple després de la revisió
def groups():
    g=[]
    for i,r in enumerate(F):
        k=list(dict.fromkeys(key(x) for x in sources(r)))
        if i in SPLIT: k=list(SPLIT[i][0])
        g.append(dict(idx=i,keys=k+MOVE.get(i,[]),absorbed=[]))
    for lose,win in MERGE.items():
        g[win]['keys']=list(dict.fromkeys(g[win]['keys']+g[lose]['keys'])); g[win]['absorbed'].append(lose)
    out=[x for x in g if x['idx'] not in MERGE]
    n=len(F)
    for i,(_,new) in SPLIT.items():
        for k in new:
            if k[0] not in REUNITS: out.append(dict(idx=n,keys=k,absorbed=[],split_from=i))
            n+=1
    return out
def clean(t):
    t=html.unescape(html.unescape(t or '')).replace('\r','')
    t=re.sub(r"\\'","'",t)
    t=re.sub(r'\[->(\d+)\]',lambda m:'«'+info[m.group(1)]['name']+'»' if m.group(1) in info else '',t)
    t=re.sub(r'\[url=([^\]]+)\](.*?)\[/url\]',lambda m:f"{m.group(2)} ({m.group(1)})",t,flags=re.S)
    t=re.sub(r'\[/?(?:b|i|u|color|url|size|quote|img|s|center|list|\*)(?:=[^\]]*)?\]','',t,flags=re.I)
    t=re.sub(r'\bbr(?=br|[A-Z])','',t)
    return re.sub(r'\s*\n\s*','\n',re.sub(r'[ \t]+',' ',t)).strip()
def dossier(g):
    out=[]
    for k in g['keys']:
        x=ALL[k]; s={'id':k,'nom':clean(x['name']).strip()}; 
        if k[:3]=='ref':
            for f in ('remarque','acces','proprio'):
                if clean(x[f]): s[f]=clean(x[f])
            if x['etat']: s['etat']=x['etat']
            if x['matelas'] not in ('','0'): s['places_sur_matelas']=x['matelas']
            if x['places'] not in ('','0'): s['places']=x['places']
        else:
            if clean(x['descriptif']): s['descriptif (sans accents ni ponctuation)']=clean(x['descriptif'])
            if x['commentaire'] and not x['stale'] and norm(x['commentaire']) not in ('no coment','ras','pas de changement','pas de commentaire'):
                s['commentaire'+(' (SUSPECT: peut appartenir à « %s »)'%x['prev'] if x['suspect'] else '')]=clean(x['commentaire'])
            c=x['comp']; triv={'','oui','non','no','si','?','0','1','eau','bois','neant','negatif','x'}
            for f in ('eau','couchage','cheminee','bois','ideerando'):
                v=str(c.get(f) or '').strip()
                if norm(v) not in triv: s['fiche_'+f]=clean(v)
            e,h=str(x['cap_ete'] or '').strip(),str(x['cap_hiver'] or '').strip()
            if e and h and h not in('0','?') and e!=h: s['capacite_ete'],s['capacite_hiver']=e,h
            elif e and not e.isdigit() and e!='?': s['capacite_ete']=e
        out.append(s)
    return out
