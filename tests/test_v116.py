"""v1.16 팀장 체크리스트: 일괄·단일 항목, 휴무일 닫힘, 저장·공유, 인앱·귀책 메뉴 (이름은 모두 가짜)"""
from lib import *
from test_v111 import blocks
import json

def run():
    with Page('gj',{'sharedItems':[],'blocks':blocks()}) as p:
        pg=p.pg;pg.on('dialog',lambda d:d.accept());p.connect_folder()
        m=pg.evaluate("(()=>{const d=new Date();return d.toISOString().slice(0,7)})()")
        p.view('lchk');m=pg.inner_text('#lc-month').replace('년 ','-').replace('월','');y,mm=m.split('-');m='%s-%02d'%(y,int(mm))
        wls={'at':1,'ds':[m+'-01',m+'-02',m+'-03'],'rows':[['cssp-x1','K1','가상팀장갑','가상팀','휴무|8|연차'],['cssp-x2','K2','가상팀장을','가상팀','8|8|8']]}
        pg.evaluate("v=>localStorage.setItem('ginjo-wls',v)",json.dumps(wls,ensure_ascii=False))
        p.view('people');p.view('lchk')
        assert pg.locator('#lc-tabs button').all_inner_texts()[:2]==['가상팀장갑','가상팀장을']
        pg.fill('#lc-all','공지 확인');pg.click('#lc-all-form button');pg.fill('#lc-one','개별 면담');pg.click('#lc-one-form button')
        rows=lambda:pg.locator('#lc-wrap tbody tr')
        assert rows().count()==2 and '개별' in rows().nth(1).inner_text()
        box=lambda r,d:rows().nth(r).locator('input[data-d="%d"]'%d)
        assert box(0,1).count()==0 and box(0,3).count()==0 and box(0,2).count()==1,'휴무·연차는 닫힘'
        box(0,2).check()
        pg.click('#lc-tabs button:has-text("가상팀장을")')
        assert rows().count()==1 and box(0,1).count()==1 and not box(0,2).is_checked(),'개별 항목은 그 팀장만, 체크는 팀장별'
        pg.click('#lc-tabs button:has-text("가상팀장갑")');assert box(0,2).is_checked()
        for _ in range(8):pg.clock.run_for(10000);pg.wait_for_timeout(100)
        f=p.files();assert any(x.startswith('lci__') and '공지 확인' in x for x in f) and any(x.startswith('lcc__') for x in f),'공유 파일 없음'
        rows().nth(1).locator('[data-lc-del]').click();assert rows().count()==1
        assert not p.errors,p.errors
    other={'v':1,'at':1,'lci':[{'i':'z1','t':'받은 항목','ld':'','at':5}]}
    with Page('gj',{'sharedItems':[{'k':'k_lci','p':json.dumps(other,ensure_ascii=False)}],'blocks':blocks()}) as p:
        p.view('lchk');assert '받은 항목' in p.pg.inner_text('#lc-wrap')
        assert not p.errors,p.errors
    with Page('ia') as p:
        pg=p.pg;pg.wait_for_timeout(2500)
        menu=lambda k:pg.evaluate("k=>[...document.querySelectorAll('#side .grp[data-app='+k+'] button[data-view]')].map(b=>b.textContent)",k)
        assert '팀장 체크리스트' in menu('inapp') and '팀장 체크리스트' in menu('gwijaek') and '팀장 체크리스트' not in menu('common'),(menu('inapp'),menu('gwijaek'))
        for app in ('inapp','gwijaek'):
            pg.evaluate("a=>document.querySelector('#side .grp[data-app='+a+'] button[data-view=lchk]').click()",app);pg.wait_for_timeout(2000)
        assert not p.errors,p.errors
    return 'ok'
if __name__=='__main__':print(run())
