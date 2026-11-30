# Découpe le CSV du RNIC par département : <sortie>/data/<dep>.json + <sortie>/data/index.json
# Usage : python build_all.py rnic.csv _site
import csv,json,sys,os,datetime,collections
src,outdir=sys.argv[1],sys.argv[2]
os.makedirs(os.path.join(outdir,'data'),exist_ok=True)
ST={'Mandat en cours':0,'Pas de mandat en cours':1,'Mandat expiré sans successeur déclaré':2,'Mandat expiré avec successeur déclaré':3}
def coord(v):
  try:return round(float(v),5)
  except ValueError:return None
deps=collections.defaultdict(lambda:{'rows':[],'syn':{},'synl':[]});noms={}
with open(src,encoding='utf-8',errors='replace',newline='') as f:
  for r in csv.DictReader(f):
    dep=r['code_officiel_departement'].strip()
    if not dep or not dep.replace('A','').replace('B','').isalnum():continue
    noms[dep]=r['nom_officiel_departement'].strip()
    D=deps[dep];cp=r['code_postal_adresse'].strip()
    if dep=='75':
      ar=int(cp[-2:]) if cp.startswith('750') and cp[-2:].isdigit() else 0
      ville=('Paris '+(f"{ar}{'er' if ar==1 else 'e'}" if 1<=ar<=20 else '')).strip()
    else:
      ville=r['commune_adresse'].strip()
      if ville.isupper(): ville=ville.title()
    s=r['raison_sociale_representant_legal'].strip();k=-1
    if s and r['type_syndic'].strip()!='professionnel': k=-2  # syndic bénévole : nom masqué (donnée personnelle)
    elif s:
      key=(s,r['siret_representant_legal'].strip())
      if key not in D['syn']: D['syn'][key]=len(D['synl']);D['synl'].append([s,key[1],r['type_syndic'].strip()])
      k=D['syn'][key]
    try:lots=int(r['nombre_total_lots'] or 0)
    except ValueError:lots=0
    D['rows'].append([r['numero_immatriculation'],r['nom_usage_copropriete'].strip(),r['numero_voie_adresse'].strip() or r['adresse_reference'].strip(),cp,ville,r['date_fin_dernier_mandat'][:10],lots,k,ST.get(r['mandat_en_cours'],0),coord(r['latitude']),coord(r['longitude'])])
total=sum(len(D['rows']) for D in deps.values())
if total<100000: sys.exit(f'Trop peu de lignes ({total}) : fichier suspect, on ne publie pas.')
maj=datetime.date.today().isoformat();idx=[]
for dep,D in sorted(deps.items()):
  json.dump({'maj':maj,'dep':dep,'nom':noms[dep],'syndics':D['synl'],'copros':D['rows']},open(os.path.join(outdir,'data',dep+'.json'),'w'),ensure_ascii=False,separators=(',',':'))
  idx.append([dep,noms[dep],len(D['rows'])])
json.dump({'maj':maj,'deps':idx},open(os.path.join(outdir,'data','index.json'),'w'),ensure_ascii=False,separators=(',',':'))
print(total,'copropriétés,',len(idx),'départements')
