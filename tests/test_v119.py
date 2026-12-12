"""v1.19 팀장 업무표(인앱만): 07:00~28:30+05:00, 수기 저장·날짜별·공유, 긴조·귀책에는 숨김 (이름은 모두 가짜)"""
from lib import *
import os,tempfile

def run():
    with Page('gj',{'sharedItems':[]}) as p:
        p.view('lchk');assert not p.pg.is_visible('#wp-box') and p.pg.inner_text('#lc-title')=='팀장 체크리스트'
        assert not p.errors,p.errors
    with Page('ia') as p:
        pg=p.pg;pg.wait_for_timeout(2500)
        def frame(app):
            pg.evaluate("a=>document.querySelector('#side .grp[data-app='+a+'] button[data-view=lchk]').click()",app);pg.wait_for_timeout(2500)
            return next(f for f in pg.frames[1:] if f.locator('#wp-box').count() and f.locator('#lc-title').is_visible())
        f=frame('inapp')
        assert f.inner_text('#lc-title')=='팀장 업무표 및 체크리스트' and f.is_visible('#wp-box')
        times=f.locator('#wp-table tbody th').all_inner_texts()
        assert len(times)==45 and times[0]=='07:00' and times[-2:]==['28:30','05:00'] and '24:30' in times,times
        a='#wp-table input[aria-label="07:00 인앱 질의"]'
        f.fill(a,'가상갑');f.press(a,'Enter')
        assert f.evaluate("document.activeElement.getAttribute('aria-label')")=='07:30 인앱 질의'
        d=f.input_value('#lc-date');f.click('[data-lc-move="1"]');assert f.input_value(a)=='','날짜별로 따로'
        f.click('[data-lc-move="-1"]');assert f.input_value('#lc-date')==d and f.input_value(a)=='가상갑'
        part=f.evaluate("JSON.parse(localStorage.getItem('ginjo-wp')).d");assert any(x[0]=='가상갑' for x in part[d].values()),part
        # v1.35: 팀장 스케줄(엑셀)에서만 읽음. 7 → 7~16, 20 → 20~5, 필휴는 빠짐
        import re,glob
        src=open(glob.glob(os.path.join(os.path.dirname(__file__),'..','*','템플릿','긴조웹_템플릿.txt'))[0],encoding='utf-8').read()
        f.evaluate("n=>localStorage.setItem('ginjo-me',n)",re.search(r"HO_LEAD=\['([^']+)'",src).group(1))
        names=['가상팀장갑','가상팀장을','가상팀장병']
        f.evaluate("ns=>{const v=JSON.parse(localStorage.getItem('ginjo-lc')||'null')||{items:[],ck:{}};v.items=v.items||[];ns.forEach((n,i)=>v.items.push({i:'t'+i,t:'시험'+i,ld:n,at:Date.now()+i}));localStorage.setItem('ginjo-lc',JSON.stringify(v));}",names)
        f.evaluate("([d,n])=>{localStorage.setItem('ginjo-wls',JSON.stringify({at:1,ds:[d],rows:[['','',n[0],'팀장','7'],['','',n[1],'팀장','20'],['','',n[2],'팀장','필휴']]}))}",[d,names])
        f.click('[data-lc-move="1"]');f.click('[data-lc-move="-1"]')
        adm=f.locator('#wp-adm tbody tr').nth(0).locator('td').all_inner_texts();assert adm==[names[0],names[1]],adm
        assert f.locator('#wp-adm tbody tr').count()>=6 and names[2] not in f.inner_text('#wp-adm')
        lead=f.inner_text('#wp-lead');assert names[0]+'(7~16), '+names[1]+'(20~5)' in lead and names[2] not in lead,lead
        assert '근무 팀장' in f.inner_text('#wp-lead-title') and '월' in f.inner_text('#wp-lead-title')
        form=f.inner_text('#wp-box .wp-form');assert '시 업무분배]' in form and '운영방 공유 필수' in form,form
        g=frame('gwijaek');assert g.inner_text('#lc-title')=='팀장 체크리스트' and not g.is_visible('#wp-box')
        f=frame('inapp');f.locator('#lc-view').screenshot(path=os.path.join(tempfile.gettempdir(),'ginjo_wp.png'))
        assert not p.errors,p.errors
    return 'ok'
if __name__=='__main__':print(run())
