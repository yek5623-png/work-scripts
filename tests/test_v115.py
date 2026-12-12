"""v1.15 투입률 사유서: 체크된 팀장·선임·실장만 수정, 예상 칸 없음 / 긴조 품의상신 숨김 (이름은 모두 가짜)"""
from lib import *
import os
from test_v111 import blocks

def run():
    with Page('gj',{'sharedItems':[],'blocks':blocks()}) as p:
        pg=p.pg;pg.on('dialog',lambda d:d.accept());p.connect_folder()
        shown=lambda v:pg.evaluate("v=>{const b=document.querySelector('[data-view=\"'+v+'\"]');return !!b&&getComputedStyle(b).display!=='none'}",v)
        assert shown('approve'),'긴조에서 품의상신은 다시 보임(v1.31)'
        p.view('srep')
        a,b=pg.evaluate("[...document.querySelectorAll('#sr-leaders input')].map(x=>x.value)")[:2]
        def me(n):pg.evaluate("n=>{localStorage.setItem('ginjo-me',n);document.querySelector('#sr-month button').click()}",n)
        pg.fill('#sr-re','94');pg.select_option('#sr-type','미달');pg.locator('#sr-leaders label').nth(0).click();pg.click('#sr-add')
        for who in ('',b):
            me(who)
            assert pg.locator('#sr-list textarea').is_disabled() and pg.locator('#sr-list [data-sr-save]').count()==0 and pg.locator('#sr-list [data-sr-del]').count()==0,who
        me(a)
        pg.fill('#sr-list .sr-re','108');pg.select_option('#sr-list .sr-t','과투입');pg.fill('#sr-list textarea','인원 겹침');pg.click('#sr-list [data-sr-save]')
        card=pg.inner_text('#sr-list')
        assert '실 투입 108%' in card and '작성 완료' in card and pg.input_value('#sr-list .sr-t')=='과투입' and pg.input_value('#sr-list textarea')=='인원 겹침',card
        import re,glob
        src=open(glob.glob(os.path.join(os.path.dirname(__file__),'..','*','템플릿','긴조웹_템플릿.txt'))[0],encoding='utf-8').read()
        rank=re.search(r"HO_LEAD=\['([^']+)'",src).group(1)
        pg.clock.run_for(31000);pg.wait_for_timeout(200);assert rank in pg.evaluate("[...document.querySelectorAll('#actor-sel option')].map(o=>o.value)"),'선임도 작업자 목록에서 선택 가능'
        me(rank);assert pg.locator('#sr-list textarea').is_enabled(),'선임·실장은 체크 안 돼도 수정'
        assert not p.errors,p.errors
    return 'ok'
if __name__=='__main__':print(run())
