"""시트 바로가기: 옆 메뉴에 등록한 링크가 보이고, 누르면 새 탭으로 열림(긴조). 인앱귀책에는 숨김."""
from lib import *
ROW=[{'i':'a','n':'1팀 시트','u':'https://example.com/a','a':1,'x':0,'o':0}]
HOOK="window.__opened=[];window.open=u=>{window.__opened.push(u)};0"
def run():
    with Page(seed={'ginjo-links':ROW}) as p:
        pg=p.pg;pg.evaluate(HOOK);pg.hover('#nav-links-head');pg.click('#lk-fly button')
        assert pg.evaluate('window.__opened')==['https://example.com/a'] and not p.errors,p.errors
    with Page('ia',seed={'ia:ginjo-links':ROW}) as p:
        pg=p.pg;pg.wait_for_timeout(1500)
        # 인앱귀책은 시트 바로가기·SOP 한 장 정리를 숨김
        assert not pg.query_selector('#side [data-lkbox]') and not pg.query_selector('#side [data-view=sop]')
        t=pg.inner_text('#side');assert '시트 바로가기' not in t and 'SOP' not in t and not p.errors,(t,p.errors)
    return '긴조 바로가기 열림, 인앱귀책은 숨김'
