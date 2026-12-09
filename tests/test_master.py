"""마스터 권한: 개발 화면의 상태·기록은 평소 숨김, master 입력+비밀번호로 열리고 새로고침하면 다시 잠김."""
from lib import *
def shown(f):return f.evaluate("['health-box','dv-log','changes-board'].map(i=>document.querySelector('[data-dv=\"'+i+'\"]').getClientRects().length>0)")
def run():
    with Page() as p:
        pg=p.pg;p.view('dev')
        assert shown(pg)==[False]*3 and not pg.is_visible('#repair-copy') and not pg.is_visible('#dev-copy') and pg.is_visible('[data-dv=chk-box]')
        pg.keyboard.type('master');pg.wait_for_timeout(200);pg.fill('#master-input','틀림');pg.click('#master-ok')
        assert shown(pg)==[False]*3
        pg.fill('#master-input','test-master');pg.click('#master-ok');pg.wait_for_timeout(300)
        assert pg.is_visible('#master-pick'),'v1.01: 비밀번호 뒤 마스터 메뉴/개발 테스트 로그 고르기'
        pg.click('#master-pick [data-m=master]');pg.wait_for_timeout(300)
        assert shown(pg)==[True]*3 and pg.is_visible('#repair-copy')
        assert not pg.is_visible('[data-dv=chk-box]') and pg.inner_text('#dev-view h2')=='마스터 메뉴','마스터 메뉴에는 마스터 항목만'
        on="[...document.querySelectorAll('.dv-list button.on')].map(b=>b.dataset.dv)"
        seen=[]
        for i in range(6):seen.append(pg.evaluate(on));pg.wait_for_timeout(70)
        assert seen==[['repair-box']]*6,seen
        p.view('people');p.view('dev');assert shown(pg)==[True]*3
        pg.reload();pg.wait_for_timeout(1500);p.view('dev');assert shown(pg)==[False]*3 and not p.errors,p.errors
    with Page('ia') as p:
        pg=p.pg;pg.wait_for_timeout(2500)
        fr=pg.query_selector('iframe[title="인앱 화면"]').content_frame()
        fr.evaluate("sessionStorage.setItem('ginjo-devun','1');window.__setView('dev')");pg.wait_for_timeout(400);assert shown(fr)==[False]*3
        p.master(fr);assert shown(fr)==[True]*3 and not p.errors,p.errors
    return 'ok'
if __name__=='__main__':print(run())
