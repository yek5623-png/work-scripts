"""v1.14 근태 이슈 사유 수정: 직접 입력분·데일리 자동분 모두 고칠 수 있고, 데일리를 다시 읽거나 다른 PC의 자동분이 와도 유지"""
from lib import *
import json
import test_v110 as T

def edit(pg,sel,text):
    pg.fill(sel,text);pg.press(sel,'Enter');pg.wait_for_timeout(300)

def run():
    with Page('gj',{'sharedItems':[],'blocks':T.blocks()}) as p:
        pg=p.pg;p.connect_folder();p.view('att')
        assert pg.locator('#at-rows input.at-why-in').count()==2
        assert p.ls('ginjo-att')['rows'][0]['at']==1,'자동분은 사람이 고친 것보다 항상 오래된 것으로'
        sel='#at-rows tr:has-text("cssp-test01") input.at-why-in'
        assert pg.input_value(sel)=='지각'
        edit(pg,sel,'버스 지연')
        for _ in range(8):pg.clock.run_for(10000);pg.wait_for_timeout(100)
        assert any(x.startswith('att__') and '버스 지연' in x for x in p.files())
        pg.reload();pg.wait_for_timeout(1500);p.view('att')
        assert pg.input_value(sel)=='버스 지연','데일리를 다시 읽어도 고친 사유 유지'
        assert not p.errors,p.errors
        mine=p.ls('ginjo-att')['rows']
    k=next(r['k'] for r in mine if r['id']=='cssp-test01');d=daily()['date']
    other={'v':1,'at':1,'att':[[k,d,'cssp-test01','가상','지각','',9999999999999,0,'다른 PC에서 고침',1]]}
    with Page('gj',{'sharedItems':[{'k':'k_att','p':json.dumps(other,ensure_ascii=False)}],'blocks':T.blocks()}) as p:
        p.view('att')
        assert p.pg.input_value('#at-rows tr:has-text("cssp-test01") input.at-why-in')=='다른 PC에서 고침'
        assert not p.errors,p.errors
    return 'ok'
if __name__=='__main__':print(run())
