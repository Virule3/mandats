# Calcule les alertes des immeubles suivis de chaque utilisateur et envoie les notifications push.
# Usage : python push.py _site
import json,os,sys,datetime,urllib.request,urllib.error,urllib.parse
from pywebpush import webpush,WebPushException
ACC=os.environ['CLOUDFLARE_ACCOUNT_ID'];TOK=os.environ['CLOUDFLARE_API_TOKEN'];NS=os.environ['KV_NAMESPACE_ID']
BASE=f'https://api.cloudflare.com/client/v4/accounts/{ACC}/storage/kv/namespaces/{NS}'
SITE=sys.argv[1]
def call(method,url,data=None):
  req=urllib.request.Request(url,data=data,method=method,headers={'Authorization':'Bearer '+TOK,'Content-Type':'text/plain'})
  with urllib.request.urlopen(req,timeout=60) as r: return r.read()
val=lambda k: json.loads(call('GET',f'{BASE}/values/{urllib.parse.quote(k,safe="")}'))
vapid=json.load(open('vapid.json'))
keys=[k['name'] for k in json.loads(call('GET',f'{BASE}/keys?prefix=user:&limit=1000'))['result']]
today=datetime.date.today();deps={}
def copro(dep,id):
  if dep not in deps:
    try:
      j=json.load(open(os.path.join(SITE,'data',dep+'.json')));deps[dep]=({r[0]:r for r in j['copros']},j['syndics'])
    except Exception: deps[dep]=({},[])
  rows,syn=deps[dep];r=rows.get(id)
  if not r: return None
  k=r[7];s=syn[k][0] if k is not None and k>=0 else ('bénévole' if k==-2 else '')
  return {'nom':r[1] or r[2],'end':r[5],'st':r[8],'syn':s}
fr=lambda s: datetime.date.fromisoformat(s).strftime('%d/%m/%Y') if s else '?'
ST=['mandat en cours','pas de mandat en cours','mandat expiré sans successeur','mandat expiré, successeur déclaré']
envoyes=0
for key in keys:
  u=val(key);u.setdefault('snap',{});u.setdefault('sent',[]);u.setdefault('subs',[]);new=[]
  for f in u.get('follows',[]):
    c=copro(f.get('dep',''),f['id'])
    if not c: continue
    old=u['snap'].get(f['id']);al=[]
    if old:
      if old['syn']!=c['syn']: al.append(('syn',f"Changement de syndic : {old['syn'] or 'aucun'} → {c['syn'] or 'aucun'}"))
      if old['end']!=c['end']: al.append(('end',f"Date de fin modifiée : {fr(old['end'])} → {fr(c['end'])}"))
      if old['st']!=c['st']: al.append(('st',f"Situation : {ST[c['st']] if 0<=c['st']<4 else '?'}"))
    if c['end']:
      d=(datetime.date.fromisoformat(c['end'])-today).days
      if 0<=d<=7: al.append(('j7',f"Fin de mandat dans {d} jour{'s' if d>1 else ''} ({fr(c['end'])})"))
      elif 7<d<=30: al.append(('j30',f"Fin de mandat dans moins d'un mois ({fr(c['end'])})"))
      elif 30<d<=90: al.append(('j90',f"Fin de mandat dans moins de 3 mois ({fr(c['end'])})"))
      elif -30<=d<0: al.append(('exp',f"Mandat expiré le {fr(c['end'])}"))
    for t,txt in al:
      k=f"{f['id']}|{t}|{txt if t in ('syn','end','st') else c['end']}"
      if k not in u['sent']: u['sent'].append(k);new.append((c['nom'],txt))
    u['snap'][f['id']]={'end':c['end'],'st':c['st'],'syn':c['syn']}
  u['sent']=u['sent'][-1000:]
  if new and u['subs']:
    if len(new)==1: titre,corps=new[0][0],new[0][1]
    else: titre=f"{len(new)} alertes sur tes immeubles suivis";corps=' · '.join(f"{n} : {t}" for n,t in new[:3])+(' …' if len(new)>3 else '')
    payload=json.dumps({'title':titre,'body':corps[:240],'url':'./#suivi'})
    gardes=[]
    for s in u['subs']:
      try:
        webpush(subscription_info=s,data=payload,vapid_private_key=vapid['priv'],vapid_claims={'sub':'mailto:notifications@mabillemandats.invalid'},ttl=86400);gardes.append(s);envoyes+=1
      except WebPushException as e:
        code=e.response.status_code if e.response is not None else 0
        if code not in (404,410): gardes.append(s)
        print('Échec envoi',code)
    u['subs']=gardes
  call('PUT',f'{BASE}/values/{urllib.parse.quote(key,safe="")}',json.dumps(u).encode())
print(len(keys),'utilisateurs,',envoyes,'notifications envoyées')
