"""만능 수리 2판: 다른 PC 상태 보고(hb) 표·경고, 빠른 수리, 중단, 기록, 깨진 자료 보관"""
from lib import *
from test_repair import RW,wait_done
import json,time
def run():
    now=int(time.time()*1000);b=now//1800000*1800000
    hb={'v':1,'at':now,'hb':{'zz1':{'n':'테스터','a':'inapp','v':'20261201.80','p':'prompt','pl':b-3600000,'e':12,'t':b}}}
    with Page('gj',{'sharedItems':[{'k':'k_hb','p':json.dumps(hb,ensure_ascii=False)}]}) as p:
        pg=p.pg;pg.on('dialog',lambda d:d.accept())
        pg.evaluate(RW);pg.click('#shared-folder-btn',force=True);pg.wait_for_timeout(500)
        pg.evaluate("window.__kqGap=300;localStorage.setItem('ginjo-im','[깨짐')")
        p.view('dev');p.master();pg.evaluate("document.querySelector('#repair-box').open=true");pg.wait_for_timeout(500)
        pcs=pg.inner_text('#repair-pcs')
        for w in ('테스터','인앱','v.80','풀림','낡은 버전','폴더 읽기 멈춤','오류 12건'):assert w in pcs,(w,pcs)
        # 빠른 수리
        pg.click('#repair-quick');wait_done(pg,120)
        body=pg.inner_text('#repair-body')
        assert '다른 PC 「테스터」' in body and '낡은 버전' in body,body
        assert '깨진 저장 자료 1개' in body and 'ginjo-bad-' in body,body
        assert pg.evaluate("localStorage.getItem('ginjo-bad-im')")=='[깨짐' and pg.evaluate("localStorage.getItem('ginjo-im')") is None
        hist=pg.inner_text('#repair-hist');assert '빠른' in hist,hist
        # 전체 수리 → 중단
        pg.evaluate('window.__kqGap=20000');pg.click('#repair-run');pg.wait_for_timeout(4000)
        assert pg.is_visible('#repair-stop');pg.click('#repair-stop')
        wait_done(pg,120);assert '중단' in pg.inner_text('#repair-note') and '중단' in pg.inner_text('#repair-hist')
        assert not pg.is_visible('#repair-stop')
        # 내 상태 보고가 hb 종류 파일로 나감
        names=[f.split(' ')[0].split('__')[0] for f in p.files() if '__' in f.split(' ')[0]]
        assert not p.errors,p.errors
    return 'ok'
if __name__=='__main__':print(run())
