"""Les fonts: el catàleg anterior i les dades originals de refuges.info i pyrenees-refuges."""
import json,glob,re,html,math,collections,unicodedata,sys
import xml.etree.ElementTree as ET
import os
AQUI = os.path.dirname(os.path.abspath(__file__)).replace(os.sep, '/') + '/'
ARREL = os.path.abspath(AQUI + '../../../..').replace(os.sep, '/') + '/'
def L(p): return json.load(open(glob.glob(ARREL+p)[0],encoding='utf-8'))
norm=lambda t: re.sub(r'\W+',' ',unicodedata.normalize('NFKD',t or '').encode('ascii','ignore').decode().lower()).strip()
def dist(a,b):
    r=math.radians; x=math.sin(r(b[0]-a[0])/2)**2+math.cos(r(a[0]))*math.cos(r(b[0]))*math.sin(r(b[1]-a[1])/2)**2
    return 12742000*math.asin(math.sqrt(x))
F=json.load(open(AQUI+'final_data_refuges_anterior.json',encoding='utf-8')); 
info={}
for n in ET.fromstring(re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f]','',re.sub(r'&(?!(?:amp|lt|gt|quot|apos|#\d+|#x[0-9a-fA-F]+);)','&amp;',re.sub(r'<(?!/?[a-z_]+/?>)','&lt;',open(glob.glob(ARREL+'NOU/refusInfo/xml_to_json/*.xml')[0],encoding='utf-8').read())))).iter('node'):
    g=lambda p:(n.findtext(p) or '').strip()
    info[g('id')]=dict(src='refuges.info',id=g('id'),name=g('nom'),lat=float(g('coord/lat')),long=float(g('coord/long')),alt=g('coord/alt'),type=g('type/valeur'),etat=g('etat/valeur'),etat_id=g('etat/id'),
      places=g('places/valeur'),matelas=g('info_comp/places_matelas/nb'),modif=g('date/derniere_modif')[:10],remarque=g('remarque/valeur'),acces=g('acces/valeur'),proprio=g('proprio/valeur'),desc=g('description/valeur'),site=g('info_comp/site_officiel/url'),
      eq={k:g(f'info_comp/{k}/valeur') for k in ('manque_un_mur','cheminee','poele','couvertures','latrines','bois','eau')},prec=g('coord/precision/nom'))
comp={str(c['id']):c for c in L('NOU/refusPyrenees/Completa*/refusPyrineesCompleta.json')}
pyr={}
for f in L('NOU/refusPyrenees/Normal/refusPyrinees.geojson')['features']:
    p=f.get('properties',f); g=f.get('geometry') or f; i=re.search(r'numenr=(\d+)',p['url']).group(1)
    pyr[i]=dict(src='pyrenees-refuges',id=i,name=p['name'],lat=float(g['coordinates'][1]),long=float(g['coordinates'][0]),alt=p.get('altitude'),type=p.get('type_hebergement'),region=p.get('region'),
      cap_ete=p.get('cap_ete'),cap_hiver=p.get('cap_hiver'),descriptif=(p.get('descriptif') or '').strip(),commentaire=(p.get('commentaire') or '').strip(),comp=comp.get(i,{}))
def sources(r):
    out=[]
    for u in r['links']:
        m=re.search(r'refuges\.info/point/(\d+)',u)
        if m and m.group(1) in info: out.append(info[m.group(1)])
        m=re.search(r'numenr=(\d+)',u)
        if m: out.append(pyr.get(m.group(1)) or dict(src='pyrenees-refuges',id=m.group(1),missing=True,name=(comp.get(m.group(1))or{}).get('name'),comp=comp.get(m.group(1),{})))
    return out
# L'API de pyrenees-refuges repeteix el comentari de la fitxa anterior quan la cabana no en té cap ('stale').
# 'suspect': la fitxa anterior del llistat complet (refugis guardats...) no és al feed, o sigui que en podria venir.
_o=[str(c['id']) for c in L('NOU/refusPyrenees/Completa*/refusPyrineesCompleta.json')]
_prev=None; _pf=None
_f=list(pyr)
_generic={'no coment','pas de changement'}
for k,i in enumerate(_f):
    x=pyr[i]; t=norm(x['commentaire']); x['stale']=bool(k and t and t not in _generic and t==norm(pyr[_f[k-1]]['commentaire'])); x['suspect']=False
_pos={i:k for k,i in enumerate(_o)}
for k,i in enumerate(_f):
    if i in _pos and _pos[i]>0 and _o[_pos[i]-1] not in pyr and not pyr[i]['stale']: pyr[i]['suspect']=True; pyr[i]['prev']=comp[_o[_pos[i]-1]]['name']+' ('+str(comp[_o[_pos[i]-1]].get('type'))+')'
