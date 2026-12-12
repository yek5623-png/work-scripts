"""v1.39 재직 리스트 엑셀을 동기화된 파일로 연결해 읽기 (브라우저 임시 파일 핸들로 흉내, 이름은 모두 가짜)"""
from lib import *
import base64
from xlsx_maker import make,make_xlsb,roster_cells
from test_v98_roparse import H,P

def run():
    for mk in (make,make_xlsb):one(mk)
    return 'ok'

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
