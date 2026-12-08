"""상태 점검 패널: 열리고, 수치가 나오고, 오류가 없다"""
from lib import *
def run():
    with Page('gj',{'sharedItems':[]}) as p:
        p.view('dev');p.master();p.pg.evaluate("document.querySelector('#health-box').open=true");p.pg.wait_for_timeout(500)
        t=p.pg.inner_text('#health-body')
        for w in ('공유 입력 크기','브라우저 저장 용량','화면 사용 통계'):assert w in t,t[:200]
        assert not p.errors,p.errors
    return 'ok'
if __name__=='__main__':print(run())
