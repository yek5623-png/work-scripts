"""v1.09 재직 관련 → 근태 이슈: 등록·조회·월/유형 필터·삭제·CSV·공유 (이름은 모두 가짜)"""
from lib import *
import json

def add(pg,date,i,n,kind,time):
    pg.fill('#at-date',date);pg.fill('#at-id',i);pg.fill('#at-name',n);pg.select_option('#at-kind',kind);pg.fill('#at-time',time);pg.click('#at-add')

def run():
    with Page('gj',{'sharedItems':[]}) as p:
        pg=p.pg;pg.on('dialog',lambda d:d.accept());p.connect_folder();p.view('att')
        month=pg.input_value('#at-month');assert len(month)==7 and pg.input_value('#at-date').startswith(month)
        add(pg,month+'-02','cssp-aa1','가상일','지각','30분')
        add(pg,month+'-03','cssp-bb2','가상이','결근','종일')
        add(pg,'2020-01-05','cssp-cc3','가상삼','조퇴','2시간')
        assert pg.input_value('#at-month')=='2020-01' and pg.inner_text('#at-count')=='1건' and '2020년 1월' in pg.inner_text('#at-cards')
        pg.fill('#at-month',month)
        cards=pg.evaluate("[...document.querySelectorAll('#at-cards b')].map(x=>x.textContent)")
        assert cards==['2건','1건','1건'] and pg.inner_text('#at-count')=='2건',cards
        pg.fill('#at-q','bb2');assert pg.inner_text('#at-count')=='1건' and '가상이' in pg.inner_text('#at-rows')
        pg.fill('#at-q','');pg.select_option('#at-filter','지각');assert pg.inner_text('#at-count')=='1건'
        pg.select_option('#at-filter','')
        with pg.expect_download() as dl:pg.click('#at-csv')
        text=open(dl.value.path(),encoding='utf-8-sig').read();assert '가상삼' in text and text.startswith('날짜,C사번,이름,구분,시간'),text
        pg.click('#at-rows tr:first-child button');assert pg.inner_text('#at-count')=='1건'
        for _ in range(8):pg.clock.run_for(10000);pg.wait_for_timeout(100)
        sent=[v for k,v in p.files().items() if k.startswith('att__')] if isinstance(p.files(),dict) else [x for x in p.files() if x.startswith('att__')]
        assert sent,'공유 파일 없음'
        assert not p.errors,p.errors
    other={'v':1,'at':1,'att':[['x1','2020-01-07','cssp-dd4','가상사','지각','10분',5]]}
    with Page('gj',{'sharedItems':[{'k':'k_att','p':json.dumps(other,ensure_ascii=False)}]}) as p:
        p.view('att');p.pg.fill('#at-month','2020-01');assert '가상사' in p.pg.inner_text('#at-rows')
        assert not p.errors,p.errors
    assert '[data-view="att"]{display:none!important}' in html('ia')
    return 'ok'
if __name__=='__main__':print(run())
