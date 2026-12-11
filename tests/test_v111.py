"""v1.11 인수인계 → 투입률 사유서(등록·팀장 사유 작성·월별·공유), 근태 이슈는 인앱만 현황 아래 (이름은 모두 가짜)"""
from lib import *
import json

def blocks():
    b=daily()['blocks'];get=lambda a:next(x for x in b if x['address']==a)['values']
    for i,leader in enumerate(['가상팀장갑','가상팀장을']):
        get('C6:C140')[i]=['cssp-test0%d'%i];get('I6:K140')[i]=[leader,1,'']
    return b

def run():
    with Page('gj',{'sharedItems':[],'blocks':blocks()}) as p:
        pg=p.pg;pg.on('dialog',lambda d:d.accept());p.connect_folder();p.view('srep')
        month=pg.input_value('#sr-date')[:7]
        leaders=pg.evaluate("[...document.querySelectorAll('#sr-leaders input')].map(x=>x.value)")
        assert len(leaders)>=2,leaders
        pg.fill('#sr-date',month+'-03');pg.select_option('#sr-hour','14');pg.select_option('#sr-type','미달')
        assert pg.locator('#sr-ex').count()==0;pg.fill('#sr-re','94');pg.locator('#sr-leaders label').nth(0).click();pg.locator('#sr-leaders label').nth(1).click();pg.click('#sr-add')
        card=pg.inner_text('#sr-list')
        assert '14시~15시' in card and '실 투입 94%' in card and '예상' not in card and leaders[0] in card and '미작성' in card,card
        assert '미작성 1건' in pg.inner_text('#sr-sum')
        pg.evaluate("n=>{localStorage.setItem('ginjo-me',n)}",leaders[0]);pg.evaluate("document.querySelector('#sr-month button').click()");pg.fill('#sr-list textarea','OT 구인 실패');pg.locator('#sr-list .sr-why label').filter(has_text='OT 못 구함').click()
        pg.evaluate("document.querySelector('#sr-month button').click()")
        assert pg.input_value('#sr-list textarea')=='OT 구인 실패','다시 그려도 적던 글 유지'
        pg.click('#sr-list [data-sr-save]');card=pg.inner_text('#sr-list')
        assert '작성 완료' in card and '미작성 0건' in pg.inner_text('#sr-sum')
        pg.fill('#sr-date','2020-01-05');pg.select_option('#sr-hour','9');pg.locator('#sr-leaders label').nth(0).click();pg.click('#sr-add')
        tabs=pg.inner_text('#sr-month');assert '20년 1월 투입률' in tabs and str(int(month[5:]))+'월 투입률' in tabs,tabs
        assert pg.locator('#sr-list .sr-item').count()==1
        pg.click('#sr-list [data-sr-del]');assert '20년' not in pg.inner_text('#sr-month') and '14시~15시' in pg.inner_text('#sr-list'),'지우면 그 달 탭이 없어지고 이번 달로'
        for _ in range(8):pg.clock.run_for(10000);pg.wait_for_timeout(100)
        assert any(x.startswith('srep__') and 'OT 구인 실패' in x for x in p.files()),'공유 파일 없음'
        assert not p.errors,p.errors
    other={'v':1,'at':1,'srep':[{'k':'z1','d':'2020-02-07','h':3,'t':'과투입','ex':'99','re':'111','ld':['가상팀장'],'why':['기타'],'tx':'받은 사유','at':5}]}
    with Page('gj',{'sharedItems':[{'k':'k_srep','p':json.dumps(other,ensure_ascii=False)}]}) as p:
        p.view('srep');p.pg.evaluate("localStorage.setItem('ginjo-me','가상팀장')");p.pg.evaluate("[...document.querySelectorAll('#sr-month button')].find(b=>b.textContent.includes('2월')).click()")
        assert p.pg.input_value('#sr-list textarea')=='받은 사유'
        assert not p.errors,p.errors
    with Page('ia') as p:
        pg=p.pg;pg.wait_for_timeout(2500)
        menu=lambda k:pg.evaluate("k=>[...document.querySelectorAll('#side .grp[data-app='+k+'] button[data-view]')].map(b=>b.textContent)",k)
        assert menu('inapp')[:3]==['인앱현황','근태 이슈','팀장 체크리스트'] and '근태 이슈' not in menu('gwijaek') and '근태 이슈' not in menu('common'),(menu('inapp'),menu('gwijaek'))
        assert not any('사유서' in x for k in ('inapp','gwijaek','common') for x in menu(k))
        assert not p.errors,p.errors
    return 'ok'
if __name__=='__main__':print(run())
