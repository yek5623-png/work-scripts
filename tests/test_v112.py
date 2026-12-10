"""v1.12 인앱귀책: 저장된 팀장 목록에 '숨김'이 남아 있어도 데일리 팀장 칸이 나와야 함 (이름은 모두 가짜)"""
from lib import *
import test_v111 as T

def run():
    saved={'at':5,'list':[{'id':'n_'+n,'name':n,'del':True} for n in ('가상팀장갑','가상팀장을')]}
    with Page('ia',{'blocks':T.blocks()},seed={'ginjo-ho-leaders':saved}) as p:
        pg=p.pg;pg.wait_for_timeout(5000)
        f=next(x for x in pg.frames if x.evaluate("typeof APP_CONFIG!=='undefined'&&APP_CONFIG.key==='common'"))
        for view,box in (('handover','#ho-body'),('im','#im-body')):
            pg.evaluate("v=>document.querySelector('#side button[data-app=common][data-view='+v+']').click()",view);pg.wait_for_timeout(4000)
            heads=f.evaluate("b=>[...document.querySelectorAll(b+' th')].map(x=>x.textContent)",box)
            assert '가상팀장갑' in heads and '가상팀장을' in heads,(view,heads)
        assert not f.is_visible('#ho-lead-edit'),'인앱귀책은 팀장을 데일리에서만 가져와 편집 버튼 없음'
        assert not p.errors,p.errors
    return 'ok'
if __name__=='__main__':print(run())
