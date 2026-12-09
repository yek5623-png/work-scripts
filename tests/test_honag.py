"""인수인계 마감 임박 알림: 기한 지남·오늘·임박만 세고, 확인 누르면 닫힘(새 임박 건이 생기면 다시)"""
from lib import *
import datetime
LEAD={'list':[{'id':'l1','name':'가팀장'},{'id':'l2','name':'나팀장'}],'at':1}
def row(i,l,k,t='내용'):return {'i':i,'d':'2026-12-01','c':'분류','l':l,'t':t,'f':'','k':k,'h':0,'a':1796000000000,'x':0,'ct':1796000000000}
def run():
    today=(datetime.datetime.utcnow()+datetime.timedelta(hours=9)).strftime('%Y-%m-%d')
    past=(datetime.datetime.utcnow()+datetime.timedelta(hours=9)-datetime.timedelta(days=3)).strftime('%Y-%m-%d')
    far=(datetime.datetime.utcnow()+datetime.timedelta(hours=9)+datetime.timedelta(days=30)).strftime('%Y-%m-%d')
    rows=[row('a',past,{'l1':'O'}),row('b',today,{'l1':'O'}),row('c',far,{'l1':'O'}),row('d',past,{'l1':'확인'})]
    with Page('gj',seed={'ginjo-ho-leaders':LEAD,'ginjo-handover':rows},clock=False) as p:
        pg=p.pg;pg.wait_for_timeout(3600)
        t=pg.inner_text('#ho-nag-text');assert '마감 임박 2건' in t and '기한 지남 1' in t and '오늘 마감 1' in t,t
        assert pg.is_visible('#ho-nag')
        pg.click('#ho-nag-x');pg.wait_for_timeout(300);assert not pg.is_visible('#ho-nag')
        pg.reload();pg.wait_for_timeout(3800);assert not pg.is_visible('#ho-nag'),'확인 후 새로고침해도 닫혀 있어야 함'
        assert not p.errors,p.errors
    return 'ok'
if __name__=='__main__':print(run())
