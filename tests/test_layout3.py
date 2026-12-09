"""3안: 개발 화면은 왼쪽 목록에서 고르면 오른쪽에 하나만, 현황 아래는 버튼 줄."""
from lib import *
def run():
    with Page() as p:
        pg=p.pg;p.view('dev');p.master()
        ids=pg.evaluate("[...document.querySelectorAll('.dv-list button')].map(b=>b.dataset.dv)");assert len(ids)==17,ids
        for i in ids:
            pg.click('.dv-list button[data-dv=%s]'%i,force=True);pg.wait_for_timeout(120)
            vis=pg.evaluate("[...document.querySelectorAll('.dv-box')].filter(b=>b.offsetParent).length");assert vis==1,(i,vis)
        p.view('people');pg.wait_for_timeout(300)
        n=pg.evaluate("document.querySelectorAll('.hm-bar button').length");assert n>=3,n
        labels=pg.evaluate("[...document.querySelectorAll('.hm-bar button')].map(b=>b.textContent)");assert not any('숨기기' in x or '⠿' in x or '⠿' in x for x in labels),labels
        shown="[...document.querySelectorAll('.operations-board>details.secondary-board:not(#preview-board)')].filter(d=>d.offsetParent).length"
        assert pg.evaluate(shown)==0
        pg.click('.hm-bar button >> nth=1');pg.wait_for_timeout(200);assert pg.evaluate(shown)==1
        pg.click('.hm-bar button >> nth=1');pg.wait_for_timeout(200);assert pg.evaluate(shown)==0 and not p.errors,p.errors
    return 'ok'
if __name__=='__main__':print(run())
