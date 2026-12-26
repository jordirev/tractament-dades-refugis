"""Munta final_data_refuges.json: catàleg anterior + grups + correccions + textos.json."""
import sys
from grups import *
RI={re.search(r'point/(\d+)',x['links'][0]).group(1):x for x in L('NOU/refusInfo/refusInfo_normalized_types_services.json')['nodes']}
PY={re.search(r'numenr=(\d+)',x['links'][0]).group(1):x for x in L('NOU/refusPyrenees/refusPyrenees_definitiu.json')}
GEO=json.load(open(AQUI+'municipis.json',encoding='utf-8'))
DEP={'Haute-Pyrénées':'Hautes-Pyrénées','Pyrénées-Atlantique':'Pyrénées-Atlantiques','Catalonia':'Catalunya','Aragon':'Aragón','Andorre':'Andorra','Navarre':'Navarra','':None,'undefined':None}
FRDEP={'09':'Ariège','11':'Aude','31':'Haute-Garonne','64':'Pyrénées-Atlantiques','65':'Hautes-Pyrénées','66':'Pyrénées-Orientales'}
ESDEP={'ES-AR':'Aragón','ES-CT':'Catalunya','ES-NC':'Navarra','ES-PV':'Euskadi'}
KEYS=['manque_un_mur','cheminee','poele','couvertures','latrines','bois','eau','matelas','couchage','bas_flancs','lits','mezzanine_etage']
# correccions comprovades a mà amb les fonts i el model d'elevacions
FIX={535:dict(poele=1,cheminee=0),867:dict(cheminee=0),1138:dict(poele=1,cheminee=0),1162:dict(poele=1,cheminee=0),1389:dict(poele=1,cheminee=0)}
NAME={53:('Cabane de Boutas','Orri de Boutas'),1431:('Cabane de la Jasse de Bretounels','Orri de Bretounels'),1049:('Refuge Bordes de Licierte','Cabaña de Bordas de Lisiert'),1352:("Cabane de l'Orri (Soussouéou)",'Cabane des Québots')}; COORD={53:'ref7294'}; TYPE={53:'non gardé',1431:'non gardé',1470:'non gardé',33:'cabane ouverte mais ocupee par le berger l ete',96:'orri'}
# Refugis d'emergència: tots els que tenen fitxa a la FEEC (feec.cat) i aquests dos de la UEC (decisió del PO, 25/12/2026).
EMERGENCIA={'https://www.refuges.info/point/4929/cabane-non-gardee/refuge-Mataro/','https://www.refuges.info/point/5345/cabane-non-gardee/refuge-de-Baborte-del-Cinquantenari/'}
POS={343:(42.813181,-0.283667),824:(42.6791,0.35644),1049:(42.653608,0.341314)}
REGIO={918:('Jujols','Pyrénées-Orientales')}   # els duplicats que absorbeix estaven mal situats
ALT={699:2123,1134:1160,1207:1845,1540:350}
GONE_IDX=json.load(open(AQUI+'desapareguts.json',encoding='utf-8')) if os.path.exists(AQUI+'desapareguts.json') else {}
def link_of(k): return (ALL[k].get('link') or (RI[k[3:]]['links'][0] if k[:3]=='ref' else f'http://www.pyrenees-refuges.com/fr/affiche.php?numenr={k[3:]}'))
def place(k):
    v=GEO.get(k)
    if not v or 'address' not in v: return None,None
    a,nd=v['address'],v.get('namedetails') or {}; cc=a.get('country_code')
    if v.get('addresstype')=='city_block' and cc=='fr': return v['display_name'].split(',')[0],FRDEP.get(a.get('ISO3166-2-lvl6','')[-2:])
    if v.get('addresstype') not in ('village','town','city','municipality','city_district'): return None,None
    if cc=='fr': return nd.get('name:fr') or nd.get('name'),FRDEP.get(a.get('ISO3166-2-lvl6','')[-2:])
    if cc=='es': return (nd.get('name') if a.get('ISO3166-2-lvl4')=='ES-CT' else (nd.get('name') or '').split(' / ')[0]),ESDEP.get(a.get('ISO3166-2-lvl4'))
    if cc=='ad': return nd.get('name:ca') or nd.get('name'),'Andorra'
    return None,None
def norm_links(ls):
    out=[]
    for u in ls:
        u=html.unescape(u.strip())
        u=re.sub(r'^https://(www\.pyrenees-refuges\.com/fr/affiche\.php\?numenr=\d+)$',r'http://\1',u)
        if u.startswith('http://www.google.fr') or u in out: continue
        out.append(u)
    return out
def texts():
    t=json.load(open(AQUI+'textos.json',encoding='utf-8'))
    return t,t
def absorbed(i):
    o=json.loads(json.dumps(F[i]))
    if i in SPLIT:
        x=PY[SPLIT[i][0][0][3:]]; o.update(places=x.get('places') or None,info_comp=x['info_comp'],links=[link_of(k) for k in SPLIT[i][0]])
    return o
def build():
    fr,tr=texts(); out=[]; log=[]; pend=[]; moved=[]; gone=[]
    for lose,win in MERGE.items(): gone.append(dict(nom=F[lose]['name'].strip(),motiu='duplicat',de=NAME.get(win,(F[win]['name'],))[0].strip(),links=norm_links(absorbed(lose)['links'])))
    for g in groups():
        n=g['idx']; ks=g['keys']; split=n in SPLIT or n>=len(F) or n in (667,19,101)
        if n<len(F): r=json.loads(json.dumps(F[n]))
        else:
            k=ks[0]; b=(RI if k[:3]=='ref' else PY)[k[3:]]; base=F[g['split_from']]
            r=dict(coord=dict(b['coord']),altitude=b['altitude'],name=b['name'],surname=None,links=[link_of(k)],type=b['type'],description='',places=b.get('places') or None,info_comp=dict(b['info_comp']),modified_at=b.get('modified_at'),region=None,departement=None)
        if n in SPLIT:                       # torna als valors de les fonts que es queden
            b=[(RI if k[:3]=='ref' else PY).get(k[3:]) for k in ks]; b=[x for x in b if x]
            if b:
                best=min(b,key=lambda x:dist((x['coord']['lat'],x['coord']['long']),(r['coord']['lat'],r['coord']['long'])))
                r['coord']=dict(best['coord']); r['altitude']=best['altitude']; r['type']=best['type'] if len(b)==1 else r['type']
                r['places']=max((x.get('places') or 0) for x in b) or None
                ic={}
                for x in b:
                    for a,v in x['info_comp'].items(): a=a.replace('mezzanine/etage','mezzanine_etage'); ic[a]=max(ic.get(a,0),v or 0)
                r['info_comp']=ic; r['modified_at']=max((x.get('modified_at') or '' for x in b)) or None; r['name']=best['name']; r['surname']=next((x['name'] for x in b if x is not best),None); r['region']=None
                for a in ('info_couchage','info_eau'): r.pop(a,None)
                for x in b:
                    for a in ('info_couchage','info_eau'):
                        if x.get(a): r[a]=x[a]
            good={link_of(k) for k in ks}
            r['links']=[u for u in r['links'] if not re.search(r'refuges\.info/point|numenr=',u) or any(re.search(p,u) for p in [rf'point/{k[3:]}/' if k[:3]=='ref' else rf'numenr={k[3:]}$' for k in ks])]
        for lose in g['absorbed']:
            o=absorbed(lose); r['links']+=o['links']
            for a,v in o['info_comp'].items():
                a=a.replace('mezzanine/etage','mezzanine_etage')
                if v and not r['info_comp'].get(a): r['info_comp'][a]=1; log.append((n,a,'del duplicat'))
            r['places']=r['places'] or o['places']; r['modified_at']=max(r.get('modified_at') or '',o.get('modified_at') or '') or None
            if norm(o['name'])!=norm(r['name']) and (not (r.get('surname') or '').strip() or norm(r['surname'])==norm(r['name'])): r['surname']=o['name']
        for k in MOVE.get(n,[]): r['links'].append(link_of(k)); moved.append(link_of(k))
        if n>=len(F): moved+=r['links']
        for lose in g['absorbed']: moved+=norm_links(absorbed(lose)['links'])
        r['links']=norm_links(r['links'])
        ic={a:int(bool(r['info_comp'].get(a) or (a=='mezzanine_etage' and r['info_comp'].get('mezzanine/etage')))) for a in KEYS}
        ic.update(FIX.get(n,{}))
        if n in ALT: r['altitude']=ALT[n]
        if n in NAME: r['name'],r['surname']=NAME[n]
        if n in COORD: r['coord']=dict(long=ALL[COORD[n]]['long'],lat=ALL[COORD[n]]['lat'])
        if n in POS: r['coord']=dict(lat=POS[n][0],long=POS[n][1])   # la posició que dona el comentari de la fitxa
        if n==667: r['places']=8
        e=fr.get(str(n))
        if e:
            for a,v in (e.get('corr') or {}).items():
                old=ic.get(a) if a in KEYS else r.get(a)
                if a in KEYS: ic[a]=int(v)
                else: r[a]=v
                if old!=v: log.append((n,a,old,v))
            r['description']=e['fr'].strip()
        elif any(set(x)-{'id','nom','places','places_sur_matelas'} for x in dossier(g)): pend.append(n)
        else: r['description']=''
        t=tr.get(str(n)) or {}
        r['type']=TYPE.get(n,r['type'])
        r['type']={'cabane ouverte':'non gardé'}.get(r['type'],r['type'])
        r['description_translations']={a:t[a].strip() for a in ('ca','es','en','eu', 'gl', 'oc', 'pt') if (t.get(a) or '').strip()}
        r['info_comp']=ic; r['name']=html.unescape(re.sub(r'\s+',' ',r['name'])).strip()
        s=html.unescape(re.sub(r'\s+',' ',r.get('surname') or '')).strip(); r['surname']=s if s and norm(s)!=norm(r['name']) else None
        reg,dep=next((p for p in (place(k) for k in ks) if p[0]),(None,None))
        reg,dep=REGIO.get(n,(reg,dep))
        dep0=DEP.get(r.get('departement'),r.get('departement')); reg0=(r.get('region') or '').strip() or None
        foreign=dep0 in ('Aragón','Catalunya','Andorra','Navarra',None)
        r['departement']=dep or dep0; r['region']=(reg or reg0) if (foreign or not reg0 or split) else reg0
        o={}
        if any('feec.cat/' in l or l in EMERGENCIA for l in r['links']): r['type']='emergence'
        for a in ('name','surname','coord','altitude','places','type','description','description_translations','info_comp','info_couchage','info_eau','links','modified_at','region','departement'):
            if a in ('info_couchage','info_eau') and not r.get(a): continue
            o[a]=r.get(a)
        if str(n) in GONE_IDX: gone.append(dict(nom=o['name'],motiu='desaparegut',explicacio=GONE_IDX[str(n)],coord=o['coord'],description=o['description'],links=o['links'])); continue
        o['_n']=n; out.append(o)
    return out,dict(surten=gone,enllacos_moguts=sorted(set(moved))),log,pend
def escriu():
    out,ch,log,pend=build()
    json.dump([{k:v for k,v in r.items() if k!='_n'} for r in out],open(ARREL+'final_data_refuges.json','w',encoding='utf-8',newline='\n'),ensure_ascii=False,indent=2)
    json.dump(ch,open(AQUI+'canvis_2026_12.json','w',encoding='utf-8',newline='\n'),ensure_ascii=False,indent=2)
    return out,ch
if __name__=='__main__':
    escriu(); out,ch,log,pend=build(); import collections
    print('refugis',len(out),'surten',len(ch['surten']),'moguts',len(ch['enllacos_moguts']),'pendents de text',len(pend),'correccions',len(log))
    al=[u for r in out for u in r['links']]; print('enllaços',len(al),'repetits',[u for u,c in collections.Counter(al).items() if c>1],'sense',[r['name'] for r in out if not r['links']])
    print('sense municipi',sum(not r['region'] for r in out),'sense depart',sum(not r['departement'] for r in out),collections.Counter(r['departement'] for r in out))
