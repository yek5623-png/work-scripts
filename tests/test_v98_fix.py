"""v.98 GPT 최종 검토 지적 고침 시험"""
from lib import *
import json,os,tempfile
from xlsx_maker import make,roster_cells
from test_v98_roparse import H,P,tsv
from v98fs import connect,fs

def xf(sheets,name='p.xlsx'):
    f=os.path.join(tempfile.mkdtemp(),name);open(f,'wb').write(make(sheets));return f

def roster(p,text):
    pg=p.pg;p.view('roster');pg.evaluate("document.getElementById('ro-paste-box').open=true")
    pg.fill('#ro-raw',text);pg.click('#ro-save');pg.wait_for_timeout(300);return pg.inner_text('#ro-note')+' | '+pg.inner_text('#ro-hdr')

def page_files(p):return {k:json.loads(v) for k,v in fs(p).items() if k.startswith('페이지/') and not k.endswith('메뉴구조.json')}

def make_page(p,name,cells):
    pg=p.pg;p.view('dev');pg.evaluate("document.getElementById('xp-make-box').open=true");pg.wait_for_timeout(200)
    pg.select_option('#xp-target','');pg.set_input_files('#xp-file',xf([('S',cells)]));pg.wait_for_timeout(600)
    pg.fill('#xp-name',name);pg.select_option('#xp-cat','search');pg.click('#xp-save');pg.wait_for_timeout(1200)
    return [v for v in page_files(p).values() if v.get('name')==name][0]['id']

def run():
    # 1. 날짜 열이 계정 왼쪽 + 사이에 빠진 날짜(12/2): 엑셀에 없는 날짜의 미상신 품의는 지우지 않음
    Hd=['12월 1일','12월 3일']+H[:13];Pd=[[('반차' if i==1 else ''),''] + r[:13] for i,r in enumerate(P,1)]
    with Page('gj',seed={'ginjo-appr':{'rows':[['2026-12-02','가나1','연차',0,'',1,'r'],['2026-12-03','가나3','연차',0,'',1,'r']]}}) as p:
        roster(p,tsv([Hd]+Pd));rows=p.ls('ginjo-appr')['rows']
        assert any(a[0]=='2026-12-02' and a[1]=='가나1' for a in rows),('12/2는 엑셀에 없으니 그대로',rows)
        assert not any(a[0]=='2026-12-03' and a[1]=='가나3' for a in rows),('12/3은 엑셀에 있고 비었으니 제거',rows)
        assert any(a[0]=='2026-12-01' and a[1]=='가나1' and a[2]=='반차' for a in rows)
        assert '빠진 휴가 1건 제거' in p.pg.inner_text('#ro-hdr'),p.pg.inner_text('#ro-hdr')
        assert not p.errors,p.errors
    # 4. 제목 없는 예전 붙여넣기에 '관리자'·'연락처' 글자가 있어도 저장 / 계정·이름 두 제목만 있어도 제목으로
    with Page('gj') as p:
        P4=[list(r[:13]) for r in P];P4[0][6]='관리자';P4[0][11]='연락처'
        roster(p,tsv(P4));assert len(p.ls('ginjo-roster')['rows'])==5,p.pg.inner_text('#ro-note')
    with Page('gj') as p:
        roster(p,tsv([['이름','계정']]+[[r[3],r[0]] for r in P]));rows=p.ls('ginjo-roster')['rows']
        assert sorted(r['c'] for r in rows)==[r[0] for r in P],rows
    # 2. 마스터가 잠그면 확인 대기 자료는 버림 / 10. 파일 이름이 진단에 안 들어감
    H5=H[:5]+H[6:];P5=[r[:5]+r[6:] for r in P]
    with Page('gj') as p:
        pg=p.pg;pg.on('dialog',lambda d:d.accept());p.view('dev');p.master()
        p.view('roster');pg.evaluate("document.getElementById('ro-paste-box').open=true")
        pg.set_input_files('#ro-xlsx-in',xf([('재직',roster_cells(H,P))],'a.xlsx'));pg.wait_for_timeout(900)
        pg.set_input_files('#ro-xlsx-in',xf([('재직',roster_cells(H5,P5))],'홍길동명단.xlsx'));pg.wait_for_timeout(900)
        assert pg.is_visible('#ro-fmt-warn')
        pg.evaluate("navigator.clipboard.writeText=async t=>{window.__clip=t}")
        p.view('dev');pg.evaluate("document.getElementById('dev-copy-err').click()");pg.wait_for_timeout(500)
        assert '홍길동명단' not in pg.evaluate("window.__clip||''"),'파일 이름은 진단에 안 들어감'
        pg.evaluate("document.getElementById('dev-lock').click()");pg.wait_for_timeout(300)
        p.view('roster');assert not pg.is_visible('#ro-fmt-warn')
        pg.evaluate("document.getElementById('ro-fmt-ok').click()");pg.wait_for_timeout(300)
        assert 'shift' in p.ls('ginjo-fmt-roster')['names'],'잠근 뒤 확인 눌러도 저장 안 됨'
        assert not p.errors,p.errors
    # 9. 재직은 저장됐지만 품의 저장이 실패하면 따로 알림
    with Page('gj') as p:
        p.pg.evaluate("(()=>{const s0=Storage.prototype.setItem;Storage.prototype.setItem=function(k,v){if(String(k).includes('ginjo-appr')){const e=new Error('f');e.name='QuotaExceededError';throw e;}return s0.call(this,k,v);};})()")
        t=roster(p,tsv([H]+P));assert '품의상신 반영은 저장 공간이 가득 차 실패' in t,t
    # 3·5·6·7·8: 페이지
    C={'A1':'팀','B1':'이름','A2':'가','B2':'가나1'}
    with Page('gj') as p:
        pg=p.pg;connect(p);p.view('dev');p.master()
        a=make_page(p,'첫페이지',C);b=make_page(p,'둘페이지',C)
        # 6. 하나만 강조
        pg.evaluate(f"document.querySelector('aside [data-xpage=\"{a}\"]').click()");pg.wait_for_timeout(400)
        act=pg.evaluate("[...document.querySelectorAll('[data-xpage].active')].map(x=>x.dataset.xpage)");assert act==[a],act
        # 6. 메뉴를 못 받는 묶음(SOP)은 고를 수 없음
        p.view('dev');pg.evaluate("document.getElementById('xp-make-box').open=true");pg.wait_for_timeout(200)
        assert 'sop' not in pg.evaluate("[...document.querySelectorAll('#xp-cat option')].map(o=>o.value)")
        # 3. 폴더에 더 최신 판이 있으면 교체 막음
        f=page_files(p)[f'페이지/{a}.json'];f['rev']=5;pg.evaluate("([k,t])=>window.__fs.set(k,t)",[f'페이지/{a}.json',json.dumps(f,ensure_ascii=False)])
        pg.select_option('#xp-target',a);pg.set_input_files('#xp-file',xf([('S',C)]));pg.wait_for_timeout(600);pg.click('#xp-save');pg.wait_for_timeout(800)
        assert '먼저 바꿨습니다' in pg.text_content('#xp-note') and page_files(p)[f'페이지/{a}.json']['rev']==5,pg.text_content('#xp-note')
        # 5. 시트를 빨리 바꿔 눌러도 마지막 선택이 남음
        big={f'A{i}':'x'*30 for i in range(1,4001)}
        pg.select_option('#xp-target','');pg.set_input_files('#xp-file',xf([('큰',big),('작은',{'A1':'작은시트'})]));pg.wait_for_timeout(1500)
        pg.evaluate("(()=>{document.querySelector('[data-xp-sheet=\"큰\"]').click();document.querySelector('[data-xp-sheet=\"작은\"]').click();})()");pg.wait_for_timeout(1500)
        assert '작은시트' in pg.inner_text('#xp-preview'),pg.inner_text('#xp-preview')[:100]
        # 7. 메뉴 구조에서 빠진 페이지는 사이드바에서 사라지고, 보고 있었으면 현황으로
        pg.evaluate(f"document.querySelector('aside [data-xpage=\"{b}\"]').click()");pg.wait_for_timeout(300)
        s=json.loads(fs(p)['페이지/메뉴구조.json']);s['rev']+=1
        for c in s['cats']:c['items']=[k for k in c['items'] if k!='page:'+b]
        pg.evaluate("t=>window.__fs.set('페이지/메뉴구조.json',t)",json.dumps(s,ensure_ascii=False));pg.evaluate("window.__v98.navPull()");pg.wait_for_timeout(400)
        assert pg.evaluate(f"!document.querySelector('aside [data-xpage=\"{b}\"]')"),'구조에 없는 페이지 버튼은 숨김'
        assert pg.evaluate("document.querySelector('aside [data-view=people]').classList.contains('active')")
        # 8. 페이지를 보는 중 폴더 권한이 풀리면 안내
        pg.evaluate(f"document.querySelector('aside [data-xpage=\"{a}\"]').click()");pg.wait_for_timeout(400)
        assert not pg.is_visible('#xp-nofolder')
        pg.evaluate("window.__deny=true");pg.evaluate("window.__v98.xpPull()");pg.wait_for_timeout(300)
        assert pg.is_visible('#xp-nofolder')
        assert not p.errors,p.errors
    return 'ok'
