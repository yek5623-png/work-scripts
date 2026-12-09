"""확인 안 된 IM 알림(인앱·귀책 현황, ✕ 후 다음 정각에 다시)과, 한 명이 확인하면 나머지 칸 잠금."""
from lib import *
T=1795450000000
LEAD={'list':[{'id':'l1','name':'가팀장'},{'id':'l2','name':'나팀장'}],'at':1}
def row(i,k):return {'i':i,'d':'2026-11-23','y':'IM','p':'CS','l':'','t':'x','f':'','k':k,'a':T,'ct':T,'x':0}
def run():
    with Page('ia',seed={'ginjo-ho-leaders':LEAD,'cm:ginjo-im':[row('a',{'l1':'O'}),row('b',{'l1':'확인','l2':'O'})]}) as p:
        pg=p.pg;pg.wait_for_timeout(2500);pg.clock.run_for(8000)
        for name in ('인앱','귀책'):
            f=pg.query_selector('iframe[title="%s 화면"]'%name).content_frame()
            assert f.evaluate("document.getElementById('im-nag-text').textContent")=='체크해야 할 IM 1건'
            assert f.evaluate("!document.getElementById('im-nag').classList.contains('hidden')")
        f=pg.query_selector('iframe[title="인앱 화면"]').content_frame()
        hid="document.getElementById('im-nag').classList.contains('hidden')"
        f.evaluate("document.getElementById('im-nag-x').click()");pg.clock.run_for(10000);assert f.evaluate(hid)
        pg.clock.run_for(3600000);pg.wait_for_timeout(500)
        f=pg.query_selector('iframe[title="인앱 화면"]').content_frame();assert not f.evaluate(hid)
        assert not p.errors,p.errors
    with Page('gj',seed={'ginjo-ho-leaders':LEAD,'ginjo-im':[row('a',{'l1':'O'}),row('b',{'l1':'확인','l2':'O'})]}) as p:
        pg=p.pg;p.view('im');pg.wait_for_timeout(500)
        q="[...document.querySelector('#im-body tr[data-id=%s]').querySelectorAll('.ho-sel')].map(s=>s.disabled)"
        d=pg.evaluate(q%'b');assert len(d)>1 and d.count(False)==1,d
        assert not any(pg.evaluate(q%'a'))
        p.view('people');pg.clock.run_for(8000)
        assert pg.evaluate("document.getElementById('im-nag-text').textContent")=='체크해야 할 IM 1건' and not pg.evaluate("document.getElementById('im-nag').classList.contains('hidden')")  # 긴조 현황에도 알림
        assert not p.errors,p.errors
    return 'ok'
if __name__=='__main__':print(run())
