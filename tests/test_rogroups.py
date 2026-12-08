"""다른 팀 재직 리스트: 자기 팀을 뺀 두 팀(긴조→인앱·귀책, 인앱→귀책·긴조, 귀책→인앱·긴조), 검색에도 나옴."""
from lib import *
Q="[...document.getElementById('ro-x-g').options].map(o=>o.value)"
X={'g':{'긴조':{'at':1,'rows':[['c1','t1','','홍긴조','A','팀장','01012345678']]}}}
def run():
    with Page('gj') as p:
        p.view('roster');assert p.pg.evaluate(Q)==['인앱','귀책'] and not p.errors,p.errors
    with Page('ia',seed={'ia:ginjo-roster-x':X}) as p:
        pg=p.pg;pg.wait_for_timeout(2500)
        for name,want in (('인앱',['귀책','긴조']),('귀책',['인앱','긴조'])):
            f=pg.query_selector('iframe[title="%s 화면"]'%name).content_frame()
            f.evaluate("window.__setView('roster')");pg.wait_for_timeout(300);assert f.evaluate(Q)==want,f.evaluate(Q)
        f=pg.query_selector('iframe[title="인앱 화면"]').content_frame()
        f.evaluate("(()=>{const q=document.getElementById('ro-q');q.value='홍긴조';q.dispatchEvent(new Event('input'));})()")
        assert '긴조 팀 · 다른 팀' in f.evaluate("document.getElementById('ro-list').textContent") and not p.errors,p.errors
    return 'ok'
if __name__=='__main__':print(run())
