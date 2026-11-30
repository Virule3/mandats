// API de MabilleMandats (Cloudflare Pages Functions), derrière Cloudflare Access.
// L'utilisateur est identifié par l'email pro vérifié par Access.
const json=(o,s=200)=>new Response(JSON.stringify(o),{status:s,headers:{'content-type':'application/json','cache-control':'no-store'}});
function emailOf(req){
  let e=req.headers.get('cf-access-authenticated-user-email');
  if(!e){const jwt=req.headers.get('cf-access-jwt-assertion')||'';try{e=JSON.parse(atob(jwt.split('.')[1].replace(/-/g,'+').replace(/_/g,'/'))).email}catch(_){}}
  return (e||'').toLowerCase();
}
const str=(v,n)=>typeof v==='string'?v.slice(0,n):'';
export async function onRequest({request,env,params}){
  const email=emailOf(request);
  if(!email)return json({error:'non connecté'},401);
  if(!env.KV)return json({error:'stockage non configuré'},503);
  const path=(params.path||[]).join('/'),m=request.method,key='user:'+email;
  const load=async()=>Object.assign({follows:[],subs:[],snap:{},sent:[]},JSON.parse(await env.KV.get(key)||'{}'));
  const save=u=>env.KV.put(key,JSON.stringify(u));
  if(path==='me')return json({email});
  if(path==='vapid'){const v=await env.KV.get('vapid',{type:'json'});return v?json({pub:v.pub}):json({error:'pas encore prêt'},503)}
  if(path==='suivi'){
    const u=await load();
    if(m==='GET')return json({follows:u.follows});
    if(m==='PUT'){const b=await request.json().catch(()=>null);if(!b||!Array.isArray(b.follows))return json({error:'format'},400);
      u.follows=b.follows.slice(0,500).map(f=>({id:str(f.id,40),dep:str(f.dep,4),nom:str(f.nom,120),adr:str(f.adr,160)})).filter(f=>f.id);
      await save(u);return json({ok:true,n:u.follows.length})}
  }
  if(path==='subscribe'){
    const u=await load(),b=await request.json().catch(()=>null);const s=b&&b.sub;
    if(!s||typeof s.endpoint!=='string'||!s.endpoint.startsWith('https://'))return json({error:'abonnement invalide'},400);
    u.subs=u.subs.filter(x=>x.endpoint!==s.endpoint);
    if(m==='POST'){u.subs.push({endpoint:s.endpoint,keys:{p256dh:str(s.keys&&s.keys.p256dh,200),auth:str(s.keys&&s.keys.auth,100)},ua:str(request.headers.get('user-agent'),120),date:new Date().toISOString().slice(0,10)});u.subs=u.subs.slice(-10)}
    await save(u);return json({ok:true,n:u.subs.length});
  }
  return json({error:'inconnu'},404);
}
