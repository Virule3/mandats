# Trouve sur data.gouv.fr le dernier CSV du RNIC et le télécharge sous rnic.csv
# Réessaie plusieurs fois si data.gouv.fr répond mal (erreurs 5xx passagères).
import json,time,urllib.request,urllib.parse
def retry(fn,essais=5):
  for i in range(essais):
    try: return fn()
    except Exception as e:
      if i==essais-1: raise
      print(f'Échec ({e}), nouvel essai dans {30*(i+1)} s'); time.sleep(30*(i+1))
q=urllib.parse.quote('registre national immatriculation coproprietes')
def recherche():
  try: return json.load(urllib.request.urlopen(f'https://www.data.gouv.fr/api/1/datasets/?q={q}&page_size=10',timeout=60))
  except Exception:
    ds=json.load(urllib.request.urlopen('https://www.data.gouv.fr/api/1/datasets/registre-national-dimmatriculation-des-coproprietes/',timeout=60))
    return {'data':[ds]}
d=retry(recherche)
best=None
for ds in d['data']:
  for r in ds['resources']:
    t=(r.get('title') or '')+' '+(r.get('url') or '')
    if 'rnc-data-gouv-with-qpv' in t and t.strip().endswith('.csv'):
      if not best or (r.get('last_modified') or '')>(best.get('last_modified') or ''): best=r
if not best: raise SystemExit('Fichier RNIC introuvable sur data.gouv.fr')
print('Téléchargement :',best['url'])
retry(lambda: urllib.request.urlretrieve(best['url'],'rnic.csv'))
