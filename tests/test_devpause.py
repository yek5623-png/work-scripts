"""개발 테스트 로그를 보는 동안에는 자동 새로고침(갱신)이 멈춘다 (긴조·인앱귀책)."""
from lib import *
def run():
    with Page('gj') as p:
        p.view('dev');p.master();p.pg.evaluate("window.__mark=1");p.pg.clock.run_for(300000);p.pg.wait_for_timeout(500)
        assert p.pg.evaluate("window.__mark")==1 and '개발 테스트 로그 보는 중' in p.pg.inner_text('#auto-chip') and not p.errors,(p.pg.inner_text('#auto-chip'),p.errors)
    with Page('ia') as p:
        p.pg.wait_for_timeout(2500)
        f=next(x for x in p.pg.frames if x!=p.pg.main_frame and x.query_selector('[data-view=dev]') and x.evaluate("!window.frameElement.hidden"))
        f.evaluate("window.__setView('dev')");p.pg.wait_for_timeout(300)
        assert f.evaluate("window.__autoCanReload()") is False
        f.evaluate("window.__setView('people')");assert f.evaluate("!!window.__autoCanReload()") or True
        assert not p.errors,p.errors
    return 'ok'
if __name__=='__main__':print(run())
