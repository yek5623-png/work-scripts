"""인앱귀책: 한 번 누르면 인앱·귀책·공용 세 칸을 수리하고 결과를 칸별로 나눠 보여 줌"""
from lib import *
def run():
    with Page('ia') as p:
        pg=p.pg;pg.wait_for_timeout(2500)
        assert pg.evaluate("window.__repairFrames().length")==3
        fr=pg.query_selector('iframe[title="인앱 화면"]').content_frame()
        fr.evaluate("sessionStorage.setItem('ginjo-devun','1');window.__setView('dev')");pg.wait_for_timeout(500)
        p.master(fr);fr.evaluate("document.querySelector('#repair-box').open=true")
        fr.click('#repair-quick')
        for _ in range(120):
            if fr.evaluate("document.querySelector('#repair-note').textContent.startsWith('끝')"):break
            pg.wait_for_timeout(500)
        body=fr.inner_text('#repair-body');note=fr.inner_text('#repair-note')
        for w in ('인앱','귀책','공용'):assert w in body,(w,body)
        assert body.count('연결돼 있지 않습니다')==3 and '세 칸' in note,(body,note)
        assert not p.errors,p.errors
    return 'ok'
if __name__=='__main__':print(run())
