# Filtre le CSV du RNIC sur un département et écrit paris.json pour l'appli.
# Usage : python build.py fichier.csv paris.json 75
import csv,json,sys,datetime
src,out=sys.argv[1],sys.argv[2];dep=sys.argv[3] if len(sys.argv)>3 else '75'
ST={'Mandat en cours':0,'Pas de mandat en cours':1,'Mandat expiré sans successeur déclaré':2,'Mandat expiré avec successeur déclaré':3}
rows=[];syn={};synl=[]
def coord(v):
  try:return round(float(v),5)
  except ValueError:return None
with open(src,encoding='utf-8',errors='replace',newline='') as f:
  for r in csv.DictReader(f):
    if r['code_officiel_departement']!=dep:continue
    cp=r['code_postal_adresse'].strip()
    if dep=='75':
      ar=int(cp[-2:]) if cp.startswith('750') and cp[-2:].isdigit() else 0
      ville=('Paris '+(f"{ar}{'er' if ar==1 else 'e'}" if 1<=ar<=20 else '')).strip()
    else: ville=r['commune_adresse'].strip()
    s=r['raison_sociale_representant_legal'].strip();k=-1
    if s:
      key=(s,r['siret_representant_legal'].strip())
      if key not in syn: syn[key]=len(synl);synl.append([s,key[1],r['type_syndic'].strip()])
      k=syn[key]
    try:lots=int(r['nombre_total_lots'] or 0)
    except ValueError:lots=0
    rows.append([r['numero_immatriculation'],r['nom_usage_copropriete'].strip(),r['numero_voie_adresse'].strip() or r['adresse_reference'].strip(),cp,ville,r['date_fin_dernier_mandat'][:10],lots,k,ST.get(r['mandat_en_cours'],0),coord(r['latitude']),coord(r['longitude'])])
if len(rows)<1000: sys.exit(f'Trop peu de lignes ({len(rows)}) : fichier suspect, on ne publie pas.')
json.dump({'maj':datetime.date.today().isoformat(),'syndics':synl,'copros':rows},open(out,'w'),ensure_ascii=False,separators=(',',':'))
print(len(rows),'copropriétés,',len(synl),'syndics')
