"""v.97: 폴더 정리(30개 넘으면 20개), SOP 비밀번호(youn), 마스터 개발 비밀번호 재설정, 파일 크기·보관 방침·백업 연습, 연말 알림"""
from lib import *
import json
def run():
    with Page('gj') as p:
        pg=p.pg
        # 보관 방침·파일 크기·백업 연습
        p.view('dev');p.master(mode='dev')
        pg.evaluate("for(const i of ['keep-box','size-box','dev-bk-box'])document.getElementById(i).open=true");pg.wait_for_timeout(500)
        assert '30개' in pg.inner_text('#keep-body') and '14일' in pg.inner_text('#keep-body')
        assert 'ms' in pg.inner_text('#size-body'),pg.inner_text('#size-body')
        pg.click('#dev-drill-self');t=pg.inner_text('#dev-drill-out');assert '복원 가능' in t,t
        # 마스터 개발 비밀번호 재설정
        pg.evaluate("document.querySelector('[data-dv=dev-pw-box]').click()");pg.wait_for_timeout(300)
        pg.fill('#mpw-new','abcd1');pg.fill('#mpw-new2','abcd1');pg.click('#mpw-set')
        v=p.ls('ginjo-devpw');assert v and v['h'] and v['at']>0
        pg.click('#mpw-default');v2=p.ls('ginjo-devpw');assert v2['h']!=v['h']
        assert not p.errors,p.errors
    # SOP 잠금: 현황 화면에서 youn → 변경창
    from test_sop import FS,PNG
    with Page() as p:
        pg=p.pg;pg.evaluate(FS);pg.evaluate("document.getElementById('shared-folder-btn').click()");pg.wait_for_timeout(400)
        pg.evaluate("for(const c of 'YOUN')document.body.dispatchEvent(new KeyboardEvent('keydown',{code:'Key'+c,bubbles:true}))");pg.wait_for_timeout(300)
        assert pg.is_visible('#sop-pw-dialog'),'youn 으로 변경창이 떠야 함'
        pg.fill('#sop-pw-new','sop12');pg.fill('#sop-pw-new2','sop12');pg.click('#sop-pw-save');pg.wait_for_timeout(400)
        assert '잠금.json' in pg.evaluate('[...window.__sop.keys()]'),pg.evaluate('[...window.__sop.keys()]')
        assert not pg.is_visible('#sop-pw-dialog'),'저장하면 창이 닫힘'
        pg.click('#nav-sop button');pg.wait_for_timeout(300);pg.click('#sop-add-box summary')
        pg.fill('#sop-name','논푸드');pg.set_input_files('#sop-file',PNG);pg.click('#sop-add');pg.wait_for_timeout(300)
        assert pg.is_visible('#sop-ask-dialog');pg.fill('#sop-ask-input','틀림');pg.click('#sop-ask-ok');pg.wait_for_timeout(400)
        assert not [k for k in pg.evaluate('[...window.__sop.keys()]') if not k.endswith('.json')],'틀린 비밀번호로는 등록되면 안 됨'
        pg.click('#sop-add');pg.wait_for_timeout(300);pg.fill('#sop-ask-input','sop12');pg.click('#sop-ask-ok');pg.wait_for_timeout(600)
        assert len([k for k in pg.evaluate('[...window.__sop.keys()]') if not k.endswith('.json')])==1
        # 마스터가 SOP 잠금 풀기
        p.view('dev');p.master(mode='dev');pg.evaluate("document.querySelector('[data-dv=dev-pw-box]').click()");pg.wait_for_timeout(300);pg.click('#mpw-sop');pg.wait_for_timeout(400)
        assert '잠금.json' not in pg.evaluate('[...window.__sop.keys()]')
        assert not p.errors,p.errors
    # 공유 폴더 정리: 한 종류가 30개를 넘으면 20개만 남김
    FS2="""()=>{const files=new Map();for(let i=0;i<35;i++)files.set('devlog__share-20261124-00'+String(10+i).padStart(2,'0')+'00-'+i.toString(16).padStart(4,'0')+'.json','{}');for(let i=0;i<10;i++)files.set('lib__share-20261124-00'+String(10+i).padStart(2,'0')+'00-'+i.toString(16).padStart(4,'0')+'.json','{}');
const dir={kind:'directory',name:'공유데이터',async *entries(){for(const k of [...files.keys()])yield [k,{kind:'file'}]},removeEntry:async n=>{files.delete(n)},getFileHandle:async n=>({getFile:async()=>new Blob([files.get(n)||'']),createWritable:async()=>({write:async()=>{},close:async()=>{}})})};
const root={kind:'directory',name:'root',queryPermission:async()=>'granted',requestPermission:async()=>'granted',getDirectoryHandle:async n=>{if(n==='공유데이터')return dir;const e=new Error('x');e.name='NotFoundError';throw e;}};window.showDirectoryPicker=async()=>root;window.__kf=files;}"""
    with Page() as p:
        pg=p.pg;pg.evaluate(FS2);pg.evaluate("document.getElementById('shared-folder-btn').click()");pg.wait_for_timeout(400)
        p.view('dev');p.master();pg.evaluate("document.querySelector('[data-dv=kind-box]').click()");pg.wait_for_timeout(300)
        pg.click('#kprune-now');pg.wait_for_timeout(800)
        n=pg.evaluate("[...window.__kf.keys()].filter(k=>k.startsWith('devlog__')).length");m=pg.evaluate("[...window.__kf.keys()].filter(k=>k.startsWith('lib__')).length")
        assert n==20 and m==10,(n,m,pg.inner_text('#kprune-note'))
        assert '정리했습니다' in pg.inner_text('#kprune-note')
        assert not p.errors,p.errors
    # 인앱귀책: 한쪽 재직 리스트가 다른 쪽 '다른 팀(검색 전용)'으로 자동 전달
    with Page('ia') as p:
        pg=p.pg
        pg.evaluate("""()=>{localStorage.setItem('ia:ginjo-roster',JSON.stringify({at:5000,rows:[{c:'C1',t:'T1',k:'K1',n:'직원A',s:'NE0500-1400(209)',l:'',p:'010'}]}));localStorage.setItem('gj:ginjo-roster',JSON.stringify({at:7000,rows:[{c:'C2',t:'T2',k:'K2',n:'직원B',s:'',l:'',p:''}]}));}""")
        pg.clock.run_for(22000);pg.wait_for_timeout(300)
        a=p.pg.evaluate("JSON.parse(localStorage.getItem('gj:ginjo-roster-x')||'null')");b=p.pg.evaluate("JSON.parse(localStorage.getItem('ia:ginjo-roster-x')||'null')")
        assert a and a['g']['인앱']['rows'][0][3]=='직원A',a
        assert b and b['g']['귀책']['rows'][0][3]=='직원B',b
        # 더 새로운 값(직접 붙여넣기)은 덮어쓰지 않음
        pg.evaluate("()=>{const x=JSON.parse(localStorage.getItem('gj:ginjo-roster-x'));x.g['인앱']={at:9999,rows:[]};localStorage.setItem('gj:ginjo-roster-x',JSON.stringify(x));}")
        pg.clock.run_for(22000);a=p.pg.evaluate("JSON.parse(localStorage.getItem('gj:ginjo-roster-x'))");assert a['g']['인앱']['rows']==[],a
        assert not p.errors,p.errors
    return 'ok'
if __name__=='__main__':print(run())
