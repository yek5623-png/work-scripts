"""v.98-5: 사이드바 메뉴 구조 — 마스터 편집·공유, 팀장 PC 적용, 숨길 수 없는 메뉴, 충돌 막기"""
from lib import *
import json
from v98fs import connect,fs

GROUP_OF="v=>{const b=document.querySelector('aside [data-view=\"'+v+'\"]:not(.nav-group-head)');if(!b)return null;const g=b.closest('.nav-group');return g?g.id:b.parentElement.id;}"
def group_of(pg,v):return pg.evaluate(GROUP_OF,v)
def visible(pg,v):return pg.evaluate("v=>{const b=document.querySelector('aside [data-view=\"'+v+'\"]');return !!b&&getComputedStyle(b).display!=='none';}",v)
def pull(pg):pg.evaluate("window.__v98.navPull()");pg.wait_for_timeout(400)

def run():
    with Page('gj') as p:
        pg=p.pg
        # 기본: v.97 자리 그대로
        assert group_of(pg,'people')=='nav' and group_of(pg,'macro')=='nav-search' and group_of(pg,'rt')=='nav-close'
        # 팀장: 구조 편집 버튼 없음, 맨 위 순서 바꾸기(기존 기능)는 있음
        assert not pg.is_visible('#nav-struct-edit') and pg.is_visible('#nav-edit')
        connect(p)
        p.view('ext')
        p.view('dev');p.master()
        assert not pg.is_visible('aside #nav-struct-edit'),'v1.01: 사이드바에는 없음'
        pg.click('[data-dv=nav-struct-box]');pg.wait_for_timeout(100)
        assert pg.is_visible('#nav-struct-edit')
        pg.click('#nav-struct-edit');pg.wait_for_timeout(200)
        assert pg.is_visible('#nav-struct-dlg')
        assert pg.locator('[data-item-hide=dev]').count()==0 and pg.locator('[data-item-hide=settings]').count()==0,'잠긴 메뉴는 편집 목록에 없음'
        pg.fill('#nav-cat-new','테스트');pg.click('#nav-cat-add')
        nid=pg.evaluate("[...document.querySelectorAll('[data-cat-name]')].pop().dataset.catName")
        pg.fill('[data-cat-name=search]','검색 모음');pg.dispatch_event('[data-cat-name=search]','change')
        pg.select_option('[data-item-move=macro]',nid);pg.wait_for_timeout(100)
        pg.check('[data-item-hide=ext]');pg.wait_for_timeout(100)
        pg.click('#nav-struct-share');pg.wait_for_timeout(800)
        assert '공유했습니다' in pg.text_content('#nav-struct-note'),pg.text_content('#nav-struct-note')
        f=fs(p);s=json.loads(f['페이지/메뉴구조.json']);assert s['rev']==1 and 'ext' in s['hidden'],s
        assert group_of(pg,'macro')=='nav-'+nid and not visible(pg,'ext')
        assert pg.inner_text('#nav-search .nav-group-head span')=='검색 모음'
        # 카테고리 삭제 → 안의 메뉴는 '분류 없음'
        pg.click('#nav-struct-edit');pg.wait_for_timeout(200)
        pg.on('dialog',lambda d:d.accept())
        pg.click(f'[data-cat-del={nid}]');pg.wait_for_timeout(100)
        pg.click('#nav-struct-share');pg.wait_for_timeout(800)
        s2=json.loads(fs(p)['페이지/메뉴구조.json']);none=[c for c in s2['cats'] if c['name']=='분류 없음']
        assert s2['rev']==2 and none and 'macro' in none[0]['items'],s2
        # 충돌: 폴더에 더 최신(rev 9)이 있으면 공유 막고 새로 불러옴
        s9=dict(s2);s9['rev']=9;s9['hidden']=[]
        pg.evaluate("t=>window.__fs.set('페이지/메뉴구조.json',t)",json.dumps(s9,ensure_ascii=False))
        pg.click('#nav-struct-edit');pg.wait_for_timeout(200);pg.check('[data-item-hide=ot]');pg.click('#nav-struct-share');pg.wait_for_timeout(800)
        assert '더 최신 메뉴' in pg.text_content('#nav-struct-note'),pg.text_content('#nav-struct-note')
        assert json.loads(fs(p)['페이지/메뉴구조.json'])['rev']==9 and visible(pg,'ext') and visible(pg,'ot')
        assert not p.errors,p.errors
        shared=fs(p)['페이지/메뉴구조.json']
    # 팀장 PC: 폴더에서 받아 적용, 보고 있던 화면이 숨겨지면 현황으로
    hide=json.loads(shared);hide['rev']=10;hide['hidden']=['forecast']
    with Page('gj',seed={'ginjo-nav-order':['forecast','ot','people','issues','ext']}) as p:
        pg=p.pg;connect(p,{'페이지/메뉴구조.json':json.dumps(hide,ensure_ascii=False)})
        p.view('forecast');pull(pg)
        assert not visible(pg,'forecast')
        assert pg.evaluate("document.querySelector('aside [data-view=people]').classList.contains('active')"),'숨겨진 화면을 보고 있었으면 현황으로'
        none=[c for c in hide['cats'] if c['name']=='분류 없음'][0]
        assert group_of(pg,'macro')=='nav-'+none['id']
        top=pg.evaluate("[...document.querySelectorAll('#nav>button[data-view]:not(.nav-hid)')].map(b=>b.dataset.view)")
        assert top[:2]==['ot','people'],('개인 순서 유지',top)
        assert not pg.is_visible('#nav-struct-edit')
        # 메뉴 클릭이 새 묶음에서도 동작
        pg.evaluate("document.querySelector('aside [data-view=macro]').click()");pg.wait_for_timeout(300)
        assert pg.evaluate("document.querySelector('aside [data-view=macro]').classList.contains('active')")
        assert not p.errors,p.errors
    return 'ok'
