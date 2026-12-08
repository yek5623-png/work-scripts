"""인앱귀책: 재직 관련 옆 메뉴(IN / OUT, 월별 팀 구성)"""
from lib import *
def run():
    with Page('ia') as p:
        pg=p.pg;pg.wait_for_timeout(2500)
        items=pg.evaluate("Array.from(document.querySelector('.sgrp-body:not([data-lkbox])').querySelectorAll('button')).map(b=>b.textContent)")
        assert items==['재직 리스트','장기 휴무 인원','IN / OUT','월별 팀 구성','품의상신','교육 리스트'],items
        head=pg.query_selector('.sw[data-head=inapp]');head.click();pg.wait_for_timeout(300)
        # 사이드바: 고른 칸의 메뉴 하나만 보이고, 다른 칸 위에 마우스를 올려도 늘어나지 않는다. 작은 화면에서도 스크롤 없이 들어간다.
        pg.set_viewport_size({'width':1300,'height':640});pg.wait_for_timeout(200)
        vis=pg.evaluate("Array.from(document.querySelectorAll('.grp')).filter(g=>getComputedStyle(g).display!=='none').map(g=>g.dataset.app)");assert vis==['inapp'],vis
        pg.hover('.sw[data-head=gwijaek]');pg.wait_for_timeout(200)
        vis=pg.evaluate("Array.from(document.querySelectorAll('.grp')).filter(g=>getComputedStyle(g).display!=='none').map(g=>g.dataset.app)");assert vis==['inapp'],vis
        h=pg.evaluate("(()=>{const s=document.getElementById('side');return [s.scrollHeight,s.clientHeight]})()");assert h[0]<=h[1]+2,h
        pg.click('.sw[data-head=gwijaek]');pg.wait_for_timeout(500)
        vis=pg.evaluate("Array.from(document.querySelectorAll('.grp')).filter(g=>getComputedStyle(g).display!=='none').map(g=>g.dataset.app)");assert vis==['gwijaek'],vis
        pg.click('.sw[data-head=inapp]');pg.wait_for_timeout(500)
        sg=pg.query_selector('.grp[data-app=inapp] .sgrp:has(.sgrp-body:not([data-lkbox])) .sgrp-head')
        sg.hover();pg.wait_for_timeout(300)
        info=pg.evaluate("(()=>{const g=document.querySelector('.grp[data-app=inapp] .sgrp-body:not([data-lkbox])').parentNode;const b=g.querySelector('.sgrp-body');const h=g.querySelector('.sgrp-head').getBoundingClientRect();const r=b.getBoundingClientRect();return {disp:getComputedStyle(b).display,left:r.left,hr:h.right,top:r.top,ht:h.top}})()")
        assert info['disp']=='flex' and info['left']>=info['hr']-4,info
        # 옆 메뉴 항목 클릭 → 해당 화면 열림(안쪽 화면 id)
        for label,vid in (('장기 휴무 인원','leave-view'),('IN / OUT','nb-view'),('월별 팀 구성','ts-view')):
            pg.evaluate("t=>{const g=document.querySelector('.grp[data-app=inapp] .sgrp-body:not([data-lkbox])').parentNode;g.classList.add('fly');Array.from(g.querySelectorAll('button')).find(b=>b.textContent===t).click();}",label)
            pg.wait_for_timeout(600)
            vis=pg.evaluate("v=>{const f=document.querySelector('iframe:not([hidden])');return !f.contentDocument.getElementById(v).classList.contains('hidden')}",vid)
            assert vis,label
        # IN 표: 17000/17001 열 숨김, 5일 후 인센 이름, 칸 수 12
        pg.evaluate("t=>{const g=document.querySelector('.grp[data-app=inapp] .sgrp-body:not([data-lkbox])').parentNode;g.classList.add('fly');Array.from(g.querySelectorAll('button')).find(b=>b.textContent===t).click();}",'IN / OUT')
        pg.wait_for_timeout(500)
        r=pg.evaluate("""()=>{const f=document.querySelector('iframe:not([hidden])');const d=f.contentDocument;d.getElementById('nb-add').click();const h=d.getElementById('nb-table').tHead.textContent;return {w:Array.from(d.querySelectorAll('#nb-table col')).map(c=>parseFloat(c.style.width)).reduce((a,b)=>a+b,0),cls:Array.from(d.querySelectorAll('#nb-table thead th')).filter(x=>x.textContent==='행정 메일 발송').map(x=>x.className),th:Array.from(d.querySelectorAll('#nb-table thead th')).map(x=>x.textContent),h,sel:d.querySelectorAll('#nb-table tbody tr:first-child select').length,cols:d.querySelectorAll('#nb-table col').length}}""")
        assert '17000' not in r['h'] and '5일 후 인센 프로모션 설명' in r['h'] and '3주 후' not in r['h'],r
        assert 'DM 공유' in r['th'] and '메일 발송' not in r['th'] and '행정 메일 발송' in r['th'],r
        assert r['cls']==['nb-g2'] and abs(r['w']-100)<3,r
        assert r['sel']==11 and r['cols']==6+11+2,r
        assert not p.errors,p.errors
    return 'ok'
if __name__=='__main__':print(run())
