# Prépare le stockage Cloudflare KV des notifications : crée l'espace s'il manque,
# génère les clés VAPID (une seule fois) et écrit wrangler.toml pour relier l'API au stockage.
import json,os,base64,urllib.request,urllib.error
ACC=os.environ['CLOUDFLARE_ACCOUNT_ID'];TOK=os.environ['CLOUDFLARE_API_TOKEN']
BASE=f'https://api.cloudflare.com/client/v4/accounts/{ACC}/storage/kv/namespaces'
def call(method,url,data=None,ctype='application/json'):
  req=urllib.request.Request(url,data=data,method=method,headers={'Authorization':'Bearer '+TOK,'Content-Type':ctype})
  with urllib.request.urlopen(req,timeout=60) as r: return r.read()
ns=json.loads(call('GET',BASE+'?per_page=100'))['result']
nid=next((n['id'] for n in ns if n['title']=='mandats-push'),None)
if not nid:
  nid=json.loads(call('POST',BASE,json.dumps({'title':'mandats-push'}).encode()))['result']['id'];print('Espace KV créé')
try: vap=json.loads(call('GET',f'{BASE}/{nid}/values/vapid'))
except urllib.error.HTTPError as e:
  if e.code!=404: raise
  from cryptography.hazmat.primitives.asymmetric import ec
  from cryptography.hazmat.primitives import serialization
  k=ec.generate_private_key(ec.SECP256R1())
  b64=lambda b:base64.urlsafe_b64encode(b).rstrip(b'=').decode()
  pub=b64(k.public_key().public_bytes(serialization.Encoding.X962,serialization.PublicFormat.UncompressedPoint))
  priv=b64(k.private_numbers().private_value.to_bytes(32,'big'))
  vap={'pub':pub,'priv':priv}
  call('PUT',f'{BASE}/{nid}/values/vapid',json.dumps(vap).encode(),'text/plain');print('Clés VAPID générées')
json.dump(vap,open('vapid.json','w'))  # copie locale pour push.py (jamais publiée)
open('wrangler.toml','w').write(f'''name = "mandats"
pages_build_output_dir = "_site"
compatibility_date = "2026-11-01"

[[kv_namespaces]]
binding = "KV"
id = "{nid}"
''')
with open(os.environ.get('GITHUB_ENV','/dev/null'),'a') as f: f.write(f'KV_NAMESPACE_ID={nid}\n')
print('KV prêt')
