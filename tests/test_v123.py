"""v1.23 긴조 메뉴 정리(인수인계·IM이관 밖으로, 체크리스트 묶음, 시트 바로가기 위치), 추가 요청 복사 (이름은 모두 가짜)"""
from lib import *
import os,tempfile
import json

def run():
    top="[...document.querySelectorAll('#nav>button[data-view]')].map(b=>b.dataset.view)"
    grp="[...document.querySelectorAll('aside .nav-group')].map(g=>g.id)"
    ho="[...document.querySelectorAll('#nav-ho .nav-group-body>button')].map(b=>b.dataset.view)"
    def check(pg):
        t=pg.evaluate(top);i=t.index('forecast');assert t[i+1:i+3]==['handover','im'],t
        g=pg.evaluate(grp);assert g.index('nav-links')==g.index('nav-sop')+1 and g[0]=='nav-ho',g
        assert pg.evaluate(ho)==['lchk','srep'] and pg.inner_text('#nav-ho-head span')=='체크리스트'
    with Page('gj') as p:
        pg=p.pg;check(pg)
        pg.evaluate("navigator.clipboard.writeText=async t=>{window.__clip=t}")
        p.view('settings');pg.fill('#req-text','가짜 요청');pg.click('#req-copy');pg.wait_for_timeout(300)
        c=pg.evaluate("window.__clip");assert '가짜 요청' in c and '1.23' not in c.split('요청:')[1] and '123' in c and '[체크리스트] 팀장 체크리스트, 투입률 사유서' in c,c
        pg.screenshot(path=os.path.join(tempfile.gettempdir(),'ginjo_nav.png'))
        assert not p.errors,p.errors
    old={'rev':3,'at':1000,'hidden':[],'cats':[{'id':'top','name':'','items':['people','issues','ot','ext','forecast']},{'id':'links','name':'','items':[]},{'id':'ho','name':'인수인계','items':['handover','lchk','im','srep']},{'id':'search','name':'','items':['macro','guide','sheets']},{'id':'emp','name':'','items':['roster']},{'id':'sop','name':'','items':[]},{'id':'close','name':'','items':['rt','edu','clist']}]}
    with Page('gj',seed={'ginjo-nav-struct':json.dumps(old,ensure_ascii=False)}) as p:
        check(p.pg);assert not p.errors,p.errors
    with Page('ia') as p:
        pg=p.pg;pg.wait_for_timeout(2500)
        pg.evaluate("document.querySelector('#side .grp[data-app=inapp] button[data-view=settings]').click()");pg.wait_for_timeout(1500)
        f=next(f for f in pg.frames[1:] if f.locator('#req-copy').count() and f.locator('#req-copy').is_visible())
        f.fill('#req-text','가짜 요청');assert '화면: 인앱' in f.evaluate("(()=>{let c='';navigator.clipboard.writeText=async t=>{c=t};document.getElementById('req-copy').click();return c})()")
        assert not p.errors,p.errors
    return 'ok'
if __name__=='__main__':print(run())
