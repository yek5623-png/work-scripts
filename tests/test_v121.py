"""v1.21 월력·팀장 출근: 인앱에는 보이고 귀책에는 숨김 (이름은 모두 가짜)"""
from lib import *
import json

def run():
    wl=json.dumps({'at':1,'ds':['2026-11-01','2026-11-02'],'rows':[['cssp-x1','K1','가상갑','가상팀','8|휴무']]},ensure_ascii=False)
    with Page('ia') as p:
        pg=p.pg;pg.wait_for_timeout(2500)
        pg.on('dialog',lambda d:d.accept())
        def frame(app):
            pg.evaluate("a=>document.querySelector('#side .grp[data-app='+a+'] button[data-view=roster]').click()",app);pg.wait_for_timeout(2500)
            f=next(f for f in pg.frames[1:] if f.locator('#ro-wl').count() and f.locator('#ro-paste-box').is_visible())
            f.evaluate("v=>{localStorage.setItem('ginjo-wl',v);localStorage.setItem('ginjo-wls',v)}",wl)
            pg.evaluate("a=>{document.querySelector('#side .grp[data-app='+a+'] button[data-view=people]').click()}",app);pg.wait_for_timeout(500)
            pg.evaluate("a=>document.querySelector('#side .grp[data-app='+a+'] button[data-view=roster]').click()",app);pg.wait_for_timeout(1000)
            f.evaluate("document.querySelector('#ro-mode [data-mode=cal]').click()")
            return f
        f=frame('inapp');assert f.is_visible('#ro-wl') and not f.is_visible('#ro-staff') and f.is_visible('#wl-bar') and '가상갑' in f.inner_text('#ro-wl')
        f.evaluate("document.querySelector('#ro-mode [data-mode=sch]').click()");assert f.is_visible('#ro-staff') and not f.is_visible('#ro-wl')
        g=frame('gwijaek');assert not any(g.is_visible(x) for x in ('#ro-wl','#ro-staff','#wl-bar'))
        import tempfile,os
        from test_v98_xlsx import make,roster_cells
        from test_v98_roparse import H,P
        x=os.path.join(tempfile.mkdtemp(),'재직.xlsx');open(x,'wb').write(make([('인앱',roster_cells(H,P)),('Staff',roster_cells(['계정','K사번','TCK 사번(신)','이름','근무시간','Shift','팀명','입사일','총 휴무','총 근무','11/01 일','11/02 월'],[['cssp-x9','K9','T9','가상병','0','09:00~18:00','가상팀','2020-01-01','1','1','8','휴무']]))]))
        f=frame('inapp');f.evaluate("document.getElementById('ro-paste-box').open=true");assert f.is_visible('#ro-xlsx')
        f.set_input_files('#ro-xlsx-in',x);pg.wait_for_timeout(2000)
        f.evaluate("document.querySelector('#ro-mode [data-mode=sch]').click()")
        assert '가상병' in f.inner_text('#ro-staff'),f.inner_text('#ro-note')+f.inner_text('#ro-hdr')
        assert not p.errors,p.errors
    return 'ok'
if __name__=='__main__':print(run())
