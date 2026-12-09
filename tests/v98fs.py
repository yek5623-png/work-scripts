"""v.98 시험용 가짜 공유 폴더 (하위 폴더·읽기·쓰기·목록·삭제). connect(p, seed) → 화면이 이 폴더를 공유 폴더로 씀. 내용은 window.__fs (경로 → 글자)"""
FSN="""(seed)=>{const store=window.__fs=new Map(Object.entries(seed||{}));window.__dirs=new Set();
const nf=()=>{const e=new Error('nf');e.name='NotFoundError';return e;};
const fileH=(p,n)=>({kind:'file',name:n,getFile:async()=>{if(!store.has(p))throw nf();return new Blob([store.get(p)]);},createWritable:async()=>{let b='';return {write:async c=>{b+=typeof c==='string'?c:await new Blob([c]).text()},close:async()=>{store.set(p,b)},abort:async()=>{}}}});
const dir=(path)=>({kind:'directory',name:path.split('/').filter(Boolean).pop()||'root',queryPermission:async()=>window.__deny?'prompt':'granted',requestPermission:async()=>'granted',
 getDirectoryHandle:async(n,o)=>{const p=path+n+'/';if(!(o&&o.create)&&![...store.keys()].some(k=>k.startsWith(p))&&!window.__dirs.has(p))throw nf();window.__dirs.add(p);return dir(p);},
 getFileHandle:async(n,o)=>{const p=path+n;if(!store.has(p)&&!(o&&o.create))throw nf();return fileH(p,n);},
 async *entries(){const seen=new Set();for(const k of [...store.keys()]){if(!k.startsWith(path))continue;const rest=k.slice(path.length),i=rest.indexOf('/');if(i<0)yield [rest,fileH(k,rest)];else{const dn=rest.slice(0,i);if(!seen.has(dn)){seen.add(dn);yield [dn,dir(path+dn+'/')];}}}},
 async *keys(){for await(const [k] of this.entries())yield k;},
 removeEntry:async n=>{store.delete(path+n)}});
window.showDirectoryPicker=async()=>dir('');}"""

def connect(p,seed=None):
    p.pg.evaluate(FSN,seed or {})
    p.pg.evaluate("document.getElementById('shared-folder-btn').click()");p.pg.wait_for_timeout(500)

def fs(p):return p.pg.evaluate("Object.fromEntries(window.__fs)")
