# Trouve sur data.gouv.fr le dernier CSV du RNIC et le télécharge sous rnic.csv
import json,urllib.request,urllib.parse
q=urllib.parse.quote('registre national immatriculation coproprietes')
d=json.load(urllib.request.urlopen(f'https://www.data.gouv.fr/api/1/datasets/?q={q}&page_size=10'))
best=None
for ds in d['data']:
  for r in ds['resources']:
    t=(r.get('title') or '')+' '+(r.get('url') or '')
    if 'rnc-data-gouv-with-qpv' in t and t.strip().endswith('.csv'):
      if not best or (r.get('last_modified') or '')>(best.get('last_modified') or ''): best=r
if not best: raise SystemExit('Fichier RNIC introuvable sur data.gouv.fr')
print('Téléchargement :',best['url'])
urllib.request.urlretrieve(best['url'],'rnic.csv')
