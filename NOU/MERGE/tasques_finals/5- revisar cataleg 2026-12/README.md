# 5. Revisió del catàleg (desembre de 2026)

Refà el catàleg a partir de les fonts originals: una sola descripció per refugi, sense repeticions i sense perdre res del que deien les dues webs, traduïda als vuit idiomes de l'app.

```bash
PYTHONUTF8=1 python construeix.py     # escriu ../../../../final_data_refuges.json i canvis_2026_12.json
```

Només fa servir la biblioteca estàndard de Python i no es connecta enlloc.

## Fitxers

| Fitxer | Què hi ha |
|---|---|
| `final_data_refuges_anterior.json` | El catàleg d'abans (1.542 refugis), que és el punt de partida. |
| `fonts.py` | Llegeix l'XML de refuges.info i els JSON de pyrenees-refuges, i neteja els textos originals. |
| `grups.py` | Quins registres s'havien fusionat per error i se separen, i quins eren el mateix refugi i s'uneixen. |
| `textos.json` | Per a cada refugi (la clau és la posició al catàleg anterior): el text en `fr`, `ca`, `es`, `en`, `eu`, `gl`, `oc` (aranès) i `pt`, els camps corregits (`corr`) i el que s'ha deixat fora a consciència amb el motiu (`omis`). |
| `municipis.json` | Municipi de cada punt, d'OpenStreetMap (Nominatim), © els col·laboradors d'OpenStreetMap, ODbL. |
| `desapareguts.json` | Refugis que surten perquè les fonts diuen que ja no existeixen, amb la raó. |
| `construeix.py` | Ho ajunta tot i escriu el catàleg. |
| `canvis_2026_12.json` | Resultat: què surt i quins enllaços canvien de refugi. El fa servir la migració del backend. |

## Refugis d'emergència
Tenen el tipus `emergence` els refugis amb un enllaç de la FEEC (`feec.cat`) i dos de la UEC: el Mataró (Jardí Mataró) i el de Baborte (Cinquantenari). Són 7 en total. La regla és a `construeix.py`.

## Com s'han fet els textos
Els han escrit, traduït i revisat agents de Claude (Anthropic) amb les fonts al davant; els casos dubtosos s'han decidit un per un.
1. Per a cada refugi es recullen tots els textos originals de les seves fonts (no la descripció anterior, que ja havia perdut dades).
2. S'extreuen els fets de cada font, es comparen i s'escriuen en un sol text francès, la llengua de gairebé totes les fonts. Si es contradiuen, hi surten les dues versions amb la data.
3. Es tradueix al català, al castellà i a l'anglès. Els noms de lloc no es tradueixen. El basc s'hi va afegir després, també des del francès: s'han comprovat amb un programa les xifres, els paràgrafs i les paraules clau de tots els textos, però no hi ha hagut la segona revisió completa del punt 4. L'aranès, el gallec i el portuguès (26/12/2026) s'han fet igual, també des del francès, amb els diccionaris d'Apertium per comprovar les paraules; tampoc no els ha revisat cap parlant.
4. Una segona revisió, feta per qui no havia escrit els textos, els torna a comparar fet per fet amb les fonts i repassa les traduccions.

Només s'han omès salutacions, signatures, noms de particulars, bromes, notes per als administradors de les webs i enllaços a fotos soltes.

L'API de pyrenees-refuges repeteix el comentari de la fitxa anterior quan una cabana no en té cap: aquests comentaris s'han descartat (`stale` a `fonts.py`), i els que podien venir d'una fitxa que no és al llistat (`suspect`) s'han mirat un per un.
