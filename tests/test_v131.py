"""v1.31 인앱·귀책 개인 메뉴(○○ 메뉴)와 사이드바 순서"""
from lib import *
def run():
    with Page('ia') as p:
        pg=p.pg;pg.wait_for_timeout(2500);pg.click('.sw[data-head=inapp]');pg.wait_for_timeout(300)
        assert pg.query_selector('.sgrp[data-my]') is None
        pg.evaluate("localStorage.setItem('ginjo-me','가나다')");pg.wait_for_timeout(2200)
        assert pg.inner_text('.grp[data-app=inapp] .sgrp[data-my] .sgrp-head span')=='나다 메뉴'
        pg.click('[data-menubtn]');pg.wait_for_selector('#nm-panel')
        for k in ('roster','ot','forecast'): pg.click('#nm-panel [data-list=all] [data-k=%s] [data-nm=add]'%k)
        keys=lambda:pg.eval_on_selector_all('.grp[data-app=inapp] .sgrp[data-my] button[data-view]','e=>e.map(x=>x.dataset.view)')
        assert keys()==['roster','ot','forecast'],keys()
        assert pg.query_selector('.grp[data-app=inapp] > .grp-body > button[data-view=ot]'),'원래 메뉴는 그대로'
        pg.drag_and_drop('#nm-panel [data-list=f] [data-k=forecast]','#nm-panel [data-list=f] [data-k=roster]');assert keys()[0]=='forecast',keys()
        pg.click('#nm-panel [data-list=f] [data-k=ot] [data-nm=del]');assert 'ot' not in keys()
        top=lambda s:pg.evaluate("s=>document.querySelector(s).getBoundingClientRect().top",s)
        emp=lambda:pg.evaluate("()=>[...document.querySelectorAll('.grp[data-app=inapp] .sgrp:not([data-my])')].find(g=>g.textContent.includes('재직 리스트')).getBoundingClientRect().top")
        pg.drag_and_drop('#nm-panel [data-list=o] [data-k="g:재직 관련"]','#nm-panel [data-list=o] [data-k="v:issues"]')
        assert top('.grp[data-app=inapp] button[data-view=people]')<emp()<top('.grp[data-app=inapp] button[data-view=issues]'),'묶음 순서'
        assert top('.grp[data-app=inapp] hr')>top('.grp[data-app=inapp] button[data-view=edu]'),'관리는 맨 아래'
        pg.click('#nm-panel [data-nm=close]');assert pg.query_selector('#nm-panel') is None
        pg.click('.grp[data-app=inapp] .sgrp[data-my] .sgrp-head');pg.click('.grp[data-app=inapp] .sgrp[data-my] button[data-view=roster]');pg.wait_for_timeout(600)
        assert pg.evaluate("document.querySelector('.grp[data-app=inapp] .sgrp[data-my] button[data-view=roster]').classList.contains('act')")
        # 귀책에도 같은 사람 메뉴가 보임
        pg.click('.sw[data-head=gwijaek]');pg.wait_for_timeout(500)
        assert pg.inner_text('.grp[data-app=gwijaek] .sgrp[data-my] .sgrp-head span')=='나다 메뉴'
        pg.evaluate("localStorage.setItem('ginjo-me','라마바')");pg.wait_for_timeout(2200)
        assert pg.inner_text('.grp[data-app=gwijaek] .sgrp[data-my] .sgrp-head span')=='마바 메뉴'
        assert not p.errors,p.errors
