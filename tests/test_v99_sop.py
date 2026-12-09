"""v.99: SOP 비밀번호 창 — 저장하면 창이 닫히고, 입력칸 클릭·두 번 누르기로 '현재 비밀번호가 맞지 않습니다'가 뜨지 않음"""
from lib import *
from test_sop import FS

def youn(pg):
    pg.evaluate("for(const c of 'YOUN')document.body.dispatchEvent(new KeyboardEvent('keydown',{code:'Key'+c,bubbles:true}))");pg.wait_for_timeout(300)

def run():
    with Page() as p:
        pg=p.pg;pg.evaluate(FS);pg.evaluate("document.getElementById('shared-folder-btn').click()");pg.wait_for_timeout(400)
        youn(pg);assert pg.is_visible('#sop-pw-dialog')
        assert '없습니다' in pg.inner_text('#sop-pw-state')
        pg.fill('#sop-pw-new','sop12');pg.fill('#sop-pw-new2','sop12')
        pg.evaluate("document.getElementById('sop-pw-save').click();document.getElementById('sop-pw-save').click();")
        pg.wait_for_timeout(500)
        assert '잠금.json' in pg.evaluate('[...window.__sop.keys()]'),'저장됨'
        assert not pg.is_visible('#sop-pw-dialog'),'저장하면 창이 닫힘'
        # 다시 열면 잠긴 상태로 보이고, 입력칸을 눌러도 오류 문구가 없음
        youn(pg);assert '걸려 있습니다' in pg.inner_text('#sop-pw-state') and pg.is_visible('#sop-pw-cur')
        pg.click('#sop-pw-new');pg.click('#sop-pw-cur')
        assert '맞지 않습니다' not in pg.inner_text('#sop-pw-note'),pg.inner_text('#sop-pw-note')
        pg.fill('#sop-pw-cur','sop12');pg.click('#sop-pw-off');pg.wait_for_timeout(400)
        assert '잠금.json' not in pg.evaluate('[...window.__sop.keys()]'),'현재 비밀번호로 잠금 풀기'
        assert not p.errors,p.errors
    return 'ok'

def run_shade():
    with Page() as p:
        pg=p.pg;p.view('dev');p.master()
        # v1.01: 덮어씌우는 음영 대신 마스터 메뉴 전체를 보라 줄·선택 색으로 구분(채도 10% 낮춤)
        bg=pg.evaluate("getComputedStyle(document.querySelector('.dv-list button.on')).backgroundColor")
        assert bg=='rgb(126, 97, 191)',bg
        assert pg.evaluate("getComputedStyle(document.querySelector('.dv-list button.on'),'::before').content")=='none'
    return 'ok'

_sop=run
def run():
    _sop();return run_shade()
