"""v.98-6: 엑셀로 페이지 만들기 (마스터 전용) — 미리보기·저장·메뉴 추가·검색·다시 올리기·크기 제한·삭제·팀장 PC 수신·폴더 미연결"""
from lib import *
import json,os,tempfile
from xlsx_maker import make
from v98fs import connect,fs

def xfile(cells,name='p.xlsx',sheets=None):
    f=os.path.join(tempfile.mkdtemp(),name);open(f,'wb').write(make(sheets or [('목록',cells)]));return f

CELLS={'B2':'팀','C2':'담당','D2':'메모','B3':'가팀','C3':'가나1','D3':'첫째','B4':'나팀','C4':'가나2','D4':'둘째'}

def page_files(p):return {k:json.loads(v) for k,v in fs(p).items() if k.startswith('페이지/') and not k.endswith('메뉴구조.json')}

def run():
    with Page('gj') as p:
        pg=p.pg;connect(p);p.view('dev')
        assert pg.locator('#xp-make-box').count()==0 or not pg.is_visible('#xp-make-box'),'마스터 아니면 안 보임'
        p.master();p.view('dev');pg.evaluate("document.getElementById('xp-make-box').open=true")
        f=xfile(None,sheets=[('메모',{'A1':'x'}),('목록',CELLS)])
        pg.set_input_files('#xp-file',f);pg.wait_for_timeout(600)
        assert pg.locator('#xp-sheets button').count()==2
        pg.click('#xp-sheets button:has-text("목록")');pg.wait_for_timeout(400)
        t=pg.inner_text('#xp-preview');assert 'B' in t and 'D' in t and '가나2' in t and '2' in t,t
        pg.fill('#xp-name','테스트페이지');pg.select_option('#xp-cat','search')
        pg.click('#xp-save');pg.wait_for_timeout(1200)
        pf=page_files(p);assert len(pf)==1,(pf,pg.text_content('#xp-note'))
        pid,pg1=next(iter(pf.items()));pid=pg1['id']
        assert pg1['rows'][0]==['팀','담당','메모'] and pg1['rev']==1 and pg1['name']=='테스트페이지'
        s=json.loads(fs(p)['페이지/메뉴구조.json']);assert any('page:'+pid in c['items'] for c in s['cats'] if c['id']=='search'),s
        btn=f'aside [data-xpage="{pid}"]'
        assert pg.evaluate(f"!!document.querySelector('#nav-search {btn[6:]}')"),'각종 검색 묶음 안에 생김'
        pg.evaluate(f"document.querySelector('{btn}').click()");pg.wait_for_timeout(400)
        assert pg.is_visible('#xpage-view') and '테스트페이지' in pg.inner_text('#xpage-view')
        pg.fill('#xp-q','둘째');pg.wait_for_timeout(300)
        rows=pg.locator('#xp-table tbody tr').count();assert rows==1,rows
        # 다시 올리기: 제목 줄이 바뀌면 경고 후 확인
        p.view('dev');pg.evaluate("document.getElementById('xp-make-box').open=true")
        pg.select_option('#xp-target',pid)
        C2=dict(CELLS);C2['D2']='비고';C2['B5']='다팀';C2['C5']='가나3'
        pg.set_input_files('#xp-file',xfile(C2));pg.wait_for_timeout(600)
        pg.click('#xp-save');pg.wait_for_timeout(600)
        assert '메모 열이 없어졌습니다' in pg.text_content('#xp-note'),pg.text_content('#xp-note')
        assert page_files(p)[f'페이지/{pid}.json']['rev']==1,'확인 전엔 그대로'
        pg.click('#xp-save-ok');pg.wait_for_timeout(1000)
        pv=page_files(p)[f'페이지/{pid}.json'];assert pv['rev']==2 and len(pv['rows'])==4,pv
        # 너무 큰 시트
        big={f'A{i}':'가'*60 for i in range(1,3001)}
        pg.select_option('#xp-target','');pg.set_input_files('#xp-file',xfile(big));pg.wait_for_timeout(1500)
        pg.fill('#xp-name','큰페이지');pg.click('#xp-save');pg.wait_for_timeout(800)
        assert '줄여' in pg.text_content('#xp-note') and len(page_files(p))==1,pg.text_content('#xp-note')
        assert not p.errors,p.errors
        shared=fs(p)
    # 팀장 PC: 받기
    with Page('gj') as p:
        pg=p.pg;connect(p,shared);pg.evaluate("window.__v98.navPull()");pg.evaluate("window.__v98.xpPull()");pg.wait_for_timeout(800)
        assert pg.evaluate(f"!!document.querySelector('#nav-search [data-xpage=\"{pid}\"]')"),'팀장 화면에도 페이지'
        assert not pg.is_visible('#xp-make-box')
        pg.evaluate(f"document.querySelector('aside [data-xpage=\"{pid}\"]').click()");pg.wait_for_timeout(400)
        assert '가나3' in pg.inner_text('#xp-table')
        assert not p.errors,p.errors
    # 폴더 미연결 팀장 PC: 지난번 받은 사본 + 안내 (이 PC의 IndexedDB 사본은 같은 Page 안에서만 유지되므로, 받은 뒤 폴더를 끊는 상황으로 시험)
    with Page('gj') as p:
        pg=p.pg;connect(p,shared);pg.evaluate("window.__v98.navPull()");pg.evaluate("window.__v98.xpPull()");pg.wait_for_timeout(800)
        pg.evaluate("window.__v98.xpNoFolder=true")
        pg.evaluate(f"document.querySelector('aside [data-xpage=\"{pid}\"]').click()");pg.wait_for_timeout(600)
        assert '가나3' in pg.inner_text('#xp-table') and '폴더 연결 필요' in pg.inner_text('#xpage-view')
        assert not p.errors,p.errors
    # 삭제: 메뉴에서 빠지고 파일은 삭제 표시
    with Page('gj') as p:
        pg=p.pg;connect(p,shared);pg.evaluate("window.__v98.navPull()");pg.evaluate("window.__v98.xpPull()");pg.wait_for_timeout(600)
        p.view('dev');p.master();p.view('dev');pg.evaluate("document.getElementById('xp-make-box').open=true")
        pg.on('dialog',lambda d:d.accept())
        pg.select_option('#xp-target',pid);pg.click('#xp-del');pg.wait_for_timeout(1200)
        pf=page_files(p)[f'페이지/{pid}.json'];assert pf.get('deleted') and pf['rev']==3,pf
        s=json.loads(fs(p)['페이지/메뉴구조.json']);assert not any('page:'+pid in c['items'] for c in s['cats'])
        assert pg.locator(f'aside [data-xpage="{pid}"]').count()==0 or not pg.is_visible(f'aside [data-xpage="{pid}"]')
        assert not p.errors,p.errors
    return 'ok'
