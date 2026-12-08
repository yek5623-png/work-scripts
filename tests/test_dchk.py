"""데일리 읽기 점검: 지금 스크립트 범위(180줄)는 정상, 다르면 어디가 다른지 안내. 변경 기록은 개발 화면."""
from lib import *
def blocks(extra=()):
    out=[{'address':b['address'].replace('140','180'),'values':b['values']} for b in daily()['blocks']]
    return out
def run():
    b=blocks()
    with Page('gj',{'blocks':b}) as p:
        pg=p.pg;p.view('dev');p.master();pg.evaluate("document.querySelector('#dchk-box').open=true");pg.wait_for_timeout(500)
        t=pg.inner_text('#dchk-body');assert '예상과 다' not in t and '다릅니다. 기대' not in t and '같음' in t,t
        assert pg.evaluate("!!document.querySelector('#dev-view #changes-board')") and not p.errors,p.errors
    b=blocks();b[0]=dict(b[0],address='C6:C100')
    with Page('gj',{'blocks':b}) as p:
        pg=p.pg;p.view('dev');p.master();pg.evaluate("document.querySelector('#dchk-box').open=true");pg.wait_for_timeout(500)
        t=pg.inner_text('#dchk-body');assert '사번 칸이 다릅니다. 기대 C6:C180 / 읽은 값 C6:C100' in t,t
    return 'ok'
if __name__=='__main__':print(run())
