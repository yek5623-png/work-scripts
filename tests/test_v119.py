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
        # v1.26: 근무 시간 → 주간·야간·근무 팀장 자동, 휴무는 빠짐
        f.evaluate("d=>{localStorage.setItem('ginjo-ls',JSON.stringify({'가상주':['07-16',1],'가상야':['15-24',1],'가상휴':['09-18',1]}));localStorage.setItem('ginjo-wls',JSON.stringify({at:1,ds:[d],rows:[['c','k','가상휴','t','휴무']]}))}",d)
        f.click('[data-lc-move="1"]');f.click('[data-lc-move="-1"]')
        adm=f.locator('#wp-adm tbody tr').nth(0).locator('td').all_inner_texts();assert adm==['가상주','가상야'],adm
        assert f.locator('#wp-adm tbody tr').count()>=6 and '가상휴' not in f.inner_text('#wp-adm')
        lead=f.inner_text('#wp-lead');assert '가상주(07-16), 가상야(15-24)' in lead and '가상휴' not in lead,lead
        assert '근무 팀장' in f.inner_text('#wp-lead-title') and '월' in f.inner_text('#wp-lead-title')
        form=f.inner_text('#wp-box .wp-form');assert '[00시 업무분배]' in form and '포상불, 음상불' in form and '운영방 공유 필수' in form,form
        assert not f.is_visible('#ls-box')
        g=frame('gwijaek');assert g.inner_text('#lc-title')=='팀장 체크리스트' and not g.is_visible('#wp-box')
        f=frame('inapp');f.locator('#lc-view').screenshot(path=os.path.join(tempfile.gettempdir(),'ginjo_wp.png'))
        assert not p.errors,p.errors
    return 'ok'
if __name__=='__main__':print(run())
