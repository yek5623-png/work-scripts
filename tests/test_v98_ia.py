"""v.98-9: 인앱귀책 — 메뉴 구조 편집·엑셀 페이지·엑셀 첨부 버튼은 꺼짐, 제목 줄 판정·블랙박스는 동작, 버전 98"""
from lib import *
from test_v98_roparse import H,P,tsv

def run():
    with Page('ia') as p:
        pg=p.pg;pg.wait_for_timeout(2500)
        assert '20261210.101' in pg.content()
        f=next(fr for fr in pg.frames if fr!=pg.main_frame and fr.evaluate("!!document.getElementById('ro-raw')"))
        pg.evaluate("window.__master=true")
        f.evaluate("document.documentElement.classList.add('master-on')")
        assert f.evaluate("!document.getElementById('nav-struct-edit')&&!document.getElementById('xp-make-box')&&!document.getElementById('xpage-view')"),'메뉴 구조·페이지 없음'
        assert f.evaluate("getComputedStyle(document.getElementById('ro-xlsx')).display")=='none','엑셀 첨부 버튼 숨김'
        assert f.evaluate("typeof window.__v98.bbText")=='function','블랙박스는 있음'
        # 제목 줄 불완전 → 저장 막힘
        H2=list(H);H2[3]='비고'
        f.evaluate("t=>{document.getElementById('ro-raw').value=t;document.getElementById('ro-save').click();}",tsv([H2]+P));pg.wait_for_timeout(300)
        assert '이름 열을 찾지 못했습니다' in f.evaluate("document.getElementById('ro-note').textContent")
        assert not p.errors,p.errors
    with Page('gj') as p:
        assert '20261210.101' in p.pg.inner_text('footer')
    return 'ok'
