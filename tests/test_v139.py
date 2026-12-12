"""v1.39 재직 리스트 엑셀을 동기화된 파일로 연결해 읽기 (브라우저 임시 파일 핸들로 흉내, 이름은 모두 가짜)"""
from lib import *
import base64
from xlsx_maker import make,make_xlsb,roster_cells
from test_v98_roparse import H,P

def run():
    for mk in (make,make_xlsb):one(mk)
    return run_ex()

def one(mk):
    data=mk([('메모',{'A1':'빈 시트'}),('재직',roster_cells(H,P,'C',6))])
    with Page('gj') as p:
        pg=p.pg;p.view('roster');pg.evaluate("document.getElementById('ro-paste-box').open=true")
        pg.on('dialog',lambda d:d.accept())
        pg.evaluate("""async b=>{const d=await navigator.storage.getDirectory(),fh=await d.getFileHandle('재직.xlsx',{create:true}),w=await fh.createWritable();await w.write(Uint8Array.from(atob(b),c=>c.charCodeAt(0)));await w.close();window.showOpenFilePicker=async o=>{window.__ty=JSON.stringify(o.types);return [fh];};}""",base64.b64encode(data).decode())
        assert pg.is_visible('#ro-link') and not pg.is_visible('#ro-link-now')
        pg.click('#ro-link');pg.wait_for_timeout(2500)
        assert '.xlsb' in pg.evaluate('window.__ty'),'파일 고르기 창에 xlsb 보이기'
        rows=(p.ls('ginjo-roster') or {}).get('rows',[])
        assert sorted(r['n'] for r in rows)==[r[3] for r in P],(rows,pg.inner_text('#ro-note'),pg.inner_text('#ro-link-state'))
        assert '연결됨: 재직.xlsx' in pg.inner_text('#ro-link-state') and pg.is_visible('#ro-link-now')
        # 지금 읽기: 이미 저장돼 있어도 묻지 않고 바꿔 저장(자동)
        n0=p.ls('ginjo-roster')['at'];pg.click('#ro-link-now');pg.wait_for_timeout(2000)
        assert p.ls('ginjo-roster')['at']>=n0 and len(p.ls('ginjo-roster')['rows'])==len(P)
        pg.click('#ro-link-off');pg.wait_for_timeout(400);assert pg.is_visible('#ro-link') and not pg.is_visible('#ro-link-now')
        assert not p.errors,p.errors
if __name__=='__main__':print(run())

def run_ex():
    """v1.41 공유 폴더 안 '엑셀연동' 폴더의 엑셀을 읽기 (플로우가 복사해 두는 파일)"""
    import test_v132 as t
    with Page('gj') as p:
        pg=p.pg;p.view('roster');pg.on('dialog',lambda d:d.accept())
        t.MO=int(pg.evaluate("new Date(Date.now()+9*3600000).toISOString().slice(5,7)"));t.PM=t.MO-1 or 12;t.D=int(pg.evaluate("new Date(Date.now()+9*3600000).toISOString().slice(8,10)"))
        put="""async ([a,b])=>{const root=await navigator.storage.getDirectory(),d=await root.getDirectoryHandle('엑셀연동',{create:true});
         for(const [n,x] of [['재직리스트.xlsb',a],['팀장스케줄.xlsx',b]]){const fh=await d.getFileHandle(n,{create:true}),w=await fh.createWritable();await w.write(Uint8Array.from(atob(x),c=>c.charCodeAt(0)));await w.close();}
         const db=await new Promise((res,rej)=>{const r=indexedDB.open('ginjo-share',1);r.onupgradeneeded=()=>r.result.createObjectStore('h');r.onsuccess=()=>res(r.result);r.onerror=()=>rej(r.error);});
         await new Promise((res,rej)=>{const tx=db.transaction('h','readwrite');tx.objectStore('h').put(root,'dir');tx.oncomplete=res;tx.onerror=()=>rej(tx.error);});}"""
        pg.evaluate(put,[base64.b64encode(make_xlsb([('재직',roster_cells(H,P,'C',6))])).decode(),base64.b64encode(t.sched()).decode()])
        pg.evaluate("document.getElementById('ro-paste-box').open=true;document.getElementById('sc-box').open=true")
        pg.click('#ro-ex');pg.wait_for_timeout(2500)
        rows=(p.ls('ginjo-roster') or {}).get('rows',[])
        assert sorted(r['n'] for r in rows)==[r[3] for r in P],(pg.inner_text('#ro-link-state'),pg.inner_text('#ro-note'))
        pg.click('#sc-ex');pg.wait_for_timeout(2500)
        w=p.ls('ginjo-wls');assert [r[2] for r in w['rows']]==['가상갑','가상을 D','가상병'],(w,pg.inner_text('#sc-link-state'))
        assert not p.errors,p.errors
    return 'ok'
