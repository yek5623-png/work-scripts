"""v.96: 확인 시각 기록(개발 화면), 팀장 명단 변경 이력, 내일 부족 예상 알림(20시)"""
from lib import *
import json,time
LEAD={'list':[{'id':'l1','name':'가팀장'},{'id':'l2','name':'나팀장'}],'at':1}
def hrow(i):return {'i':i,'d':'2026-12-01','c':'분류','l':'','t':'인계 내용','f':'','k':{'l1':'O'},'h':0,'a':1796000000000,'x':0,'ct':1796000000000}
def run():
    # 확인 시각 기록 + 다른 PC에서 팀장 이름이 바뀐 이력
    now=int(time.time()*1000)
    shared={'v':1,'at':now,'hoLeaders':{'at':now,'list':[['l1','새이름',0],['l2','나팀장',0]]}}
    with Page('gj',{'sharedItems':[{'k':'k_ho','p':json.dumps(shared,ensure_ascii=False)}]},seed={'ginjo-ho-leaders':LEAD,'ginjo-handover':[hrow('a')]}) as p:
        pg=p.pg;p.view('handover');pg.wait_for_timeout(400)
        pg.evaluate("()=>{const s=document.querySelector('#ho-body tr[data-id=a] .ho-sel');s.value='확인';s.dispatchEvent(new Event('change',{bubbles:true}));}")
        row=[x for x in p.ls('ginjo-handover') if x['i']=='a'][0];assert row['kt'] and list(row['kt'].values())[0]>0,row
        p.view('dev');p.master();pg.evaluate("document.querySelector('#ctime-box').open=true;document.querySelector('#lhist-box').open=true");pg.wait_for_timeout(500)
        t=pg.inner_text('#ctime-body');assert '인수인계' in t and '인계 내용' in t,t
        h=pg.inner_text('#lhist-body');assert '이름 변경' in h and '새이름' in h and '다른 PC에서 받음' in h,h
        assert not p.errors,p.errors
    # 내일 부족 예상 알림(한국 시간 20시)
    d=daily();fc=d['forecast'][0]
    for r in fc['values']:r[0]=10;r[4]=2
    with Page('gj',{'forecast':[fc]+d['forecast'][1:]}) as p:
        pg=p.pg;pg.clock.set_system_time('2026-11-23T11:00:00Z');pg.clock.run_for(35000);pg.wait_for_timeout(300)
        assert pg.is_visible('#tmr-banner'),'20시에 알림이 떠야 함'
        t=pg.inner_text('#tmr-banner');assert '내일(11/24)' in t and '부족 예상' in t,t
        pg.click('#tmr-ok');assert not pg.is_visible('#tmr-banner')
        pg.clock.run_for(40000);assert not pg.is_visible('#tmr-banner'),'확인 후 같은 시간대에 다시 뜨면 안 됨'
        assert not p.errors,p.errors
    with Page('gj') as p:  # 20시가 아니면 알림 없음
        p.pg.clock.run_for(35000);assert not p.pg.is_visible('#tmr-banner')
    return 'ok'
if __name__=='__main__':print(run())
