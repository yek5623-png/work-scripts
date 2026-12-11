"""v1.24 긴조 메뉴 순서(재직 리스트·SOP 밖으로, 시트 바로가기 위치), 추가 요청 복사 (이름은 모두 가짜)"""
from lib import *
import os,tempfile
import json

def run():
    top="[...document.querySelectorAll('#nav>button[data-view]')].map(b=>b.dataset.view)"
    grp="[...document.querySelectorAll('aside .nav-group')].map(g=>g.id)"
    ho="[...document.querySelectorAll('#nav-ho .nav-group-body>button')].map(b=>b.dataset.view)"
    def check(pg):
        t=pg.evaluate(top);assert t[:8]==['people','issues','ot','ext','roster','handover','im','forecast'],t
        g=pg.evaluate(grp);assert g==['nav-emp','nav-search','nav-ho','nav-sop','nav-links','nav-close'],g
        gap=pg.evaluate("(()=>{const r=i=>document.querySelector(i).getBoundingClientRect();return [r('#nav-close').top-r('#nav-links').bottom,r('#nav2').top-r('#nav-close').bottom]})()");assert gap[0]>40 and gap[1]<40,('마감업무와 아래 메뉴는 바닥 고정',gap)
        assert pg.evaluate(ho)==['lchk','srep'] and pg.inner_text('#nav-ho-head span')=='체크리스트'
        pg.click('#nav-sop [data-view=sop]');assert pg.is_visible('#sop-view')
    with Page('gj') as p:
        pg=p.pg;check(pg)
        pg.evaluate("navigator.clipboard.writeText=async t=>{window.__clip=t}")
        p.view('settings');pg.fill('#req-text','가짜 요청');pg.click('#req-copy');pg.wait_for_timeout(300)
        c=pg.evaluate("window.__clip");assert '가짜 요청' in c and '1.23' not in c.split('요청:')[1] and '버전 2026' in c and '품의상신' not in c and '[체크리스트] 팀장 체크리스트, 투입률 사유서' in c,c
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
