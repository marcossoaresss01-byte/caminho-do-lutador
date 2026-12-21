"""Teste do app com Firebase simulado: login, Guilda (convite, aceitar, ranking, conquistas).
Uso: python3 .sync/testar.py   (sobe um servidor local na porta 8766). Imprime OK ou FALHOU."""
import asyncio, json, subprocess, os, sys, time
RAIZ=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRV=subprocess.Popen([sys.executable,"-m","http.server","8766"],cwd=RAIZ,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
from playwright.async_api import async_playwright
DB={}
MOCK=r"""
(function(){
const U=JSON.parse(localStorage.getItem('mockuser')||'null')||window.__U;
const AU='__arrayUnion',AR='__arrayRemove';
function perm(path,op,auth,cur,next){const [c,id]=path.split('/');
 if(c==='usuarios')return auth&&auth.uid===id;
 if(c==='perfis'){if(op==='read')return auth&&(auth.uid===id||(cur&&(cur.amigos||[]).includes(auth.uid)));return auth&&auth.uid===id}
 if(c==='codigos'){if(op==='read')return !!auth;if(!cur)return auth&&next.uid===auth.uid;return auth&&cur.uid===auth.uid&&next.uid===auth.uid}}
function merge(cur,d){const o=Object.assign({},cur||{});for(const k in d){const v=d[k];
 if(v&&v[AU])o[k]=[...new Set([...(o[k]||[]),...v[AU]])];else if(v&&v[AR])o[k]=(o[k]||[]).filter(x=>!v[AR].includes(x));else o[k]=v}return o}
const auth={currentUser:null,cbs:[],onAuthStateChanged(cb){this.cbs.push(cb);setTimeout(()=>cb(this.currentUser),30)},
 signInWithPopup(){this.currentUser=window.__U;localStorage.setItem('mockuser',JSON.stringify(window.__U));this.cbs.forEach(c=>c(this.currentUser));return Promise.resolve()},
 signOut(){this.currentUser=null;localStorage.removeItem('mockuser');this.cbs.forEach(c=>c(null))}};
if(localStorage.getItem('mockuser'))auth.currentUser=JSON.parse(localStorage.getItem('mockuser'));
const ref=(c,id)=>({id,async get(){const path=c+'/'+id;const cur=JSON.parse(await window.dbGet(path)||'null');if(!perm(path,'read',auth.currentUser,cur))throw {code:'permission-denied'};return {id,exists:!!cur,data:()=>cur}},
 async set(d,opt){const path=c+'/'+id;const cur=JSON.parse(await window.dbGet(path)||'null');const next=opt&&opt.merge?merge(cur,d):merge(null,d);if(!perm(path,'write',auth.currentUser,cur,next))throw {code:'permission-denied'};await window.dbSet(path,JSON.stringify(next))}});
const fs={collection:c=>({doc:id=>ref(c,id),where:(f,op,val)=>({async get(){const all=JSON.parse(await window.dbAll(c));const out=[];for(const id in all){const d=all[id];if((d[f]||[]).includes(val)){if(!perm(c+'/'+id,'read',auth.currentUser,d))throw {code:'permission-denied'};out.push({id,data:()=>d})}}return {forEach:f=>out.forEach(f)}}})})};
const fsf=()=>fs;fsf.FieldValue={arrayUnion:(...a)=>({[AU]:a}),arrayRemove:(...a)=>({[AR]:a})};
window.firebase={initializeApp(){},auth:Object.assign(()=>auth,{GoogleAuthProvider:class{setCustomParameters(){}}}),firestore:fsf};
})();
"""
async def dev(br,uid,name,url="http://localhost:8766/"):
    ctx=await br.new_context(viewport={"width":1100,"height":900},service_workers="block")
    await ctx.add_init_script(f"window.__U={{uid:'{uid}',displayName:'{name}'}}")
    await ctx.route("https://www.gstatic.com/**",lambda r:r.fulfill(body=MOCK if "app-compat" in r.request.url else "",content_type="text/javascript"))
    await ctx.expose_function("dbGet",lambda p: DB.get(p))
    def st(p,v): DB[p]=v
    await ctx.expose_function("dbSet",st)
    await ctx.expose_function("dbAll",lambda c: json.dumps({k.split('/')[1]:json.loads(v) for k,v in DB.items() if k.startswith(c+'/')}))
    pg=await ctx.new_page(); errs=[]; pg.on("pageerror",lambda e:errs.append(str(e)))
    await pg.goto(url); await pg.wait_for_timeout(1500)
    if await pg.query_selector("#novOk"): await pg.click("#novOk")  # fecha o aviso de novidades
    return pg,errs
async def gtext(pg): return (await pg.inner_text("#guildBox")).replace("\n"," | ")[:700]
async def main():
  async with async_playwright() as p:
    br=await p.chromium.launch()
    a,ea=await dev(br,"uA","Marcos Soares")
    await a.click("#syncIn"); await a.wait_for_timeout(1200)
    await a.click('nav button[data-tab="guilda"]'); await a.wait_for_timeout(1200)
    print("A guild:",await gtext(a))
    code=await a.inner_text(".gcode"); print("code",code)
    # B opens invite link
    b,eb=await dev(br,"uB","Fulano Silva","http://localhost:8766/?amigo="+code)
    await b.click("#syncIn"); await b.wait_for_timeout(2500)
    print("B guild:",await gtext(b))
    # A sees request, accepts
    await a.click('nav button[data-tab="guilda"]'); await a.wait_for_timeout(1500)
    print("A sees:",await gtext(a))
    await a.click("[data-gok]"); await a.wait_for_timeout(1500)
    # A completes today's daily tasks
    await a.click('nav button[data-tab="diarias"]'); await a.wait_for_timeout(300)
    n=await a.evaluate("document.querySelectorAll('.card .chk').length")
    for i in range(n):
        await a.click(".card:not(.done) .chk"); await a.wait_for_timeout(60)
    await a.click('nav button[data-tab="bosses"]'); await a.click(".card .chk"); await a.wait_for_timeout(2800)
    await b.click('nav button[data-tab="diarias"]'); await b.click('nav button[data-tab="guilda"]'); await b.wait_for_timeout(1800)
    print("B after:",await gtext(b))
    await b.click('nav button[data-tab="cozinha"]') if await b.query_selector('nav button[data-tab="cozinha"]') else None
    if await b.query_selector('[data-czp]'):
        await b.click('[data-czp]'); await b.wait_for_timeout(300)
        print("Cozinha:",(await b.inner_text(".czk")).replace("\n"," "))
    txt=await gtext(b) if False else (await (await b.query_selector('nav button[data-tab="guilda"]')).click() or await b.wait_for_timeout(1500) or await gtext(b))
    ok=not ea and not eb and "completou o treino do dia" in txt and "Marcos Soares" in txt
    print("ERROS:",ea,eb)
    print("OK" if ok else "FALHOU")
    return ok
try: ok=asyncio.run(main())
finally: SRV.terminate()
sys.exit(0 if ok else 1)
