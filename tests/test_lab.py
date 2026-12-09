"""v.70: 실험실 — 만약에 시뮬, 과투입 줄이기(저장 버튼), 질문창, 인계 요약, 신호등"""
from lib import *
def run():
    with Page('gj') as p:
        pg=p.pg;pg.on('dialog',lambda d:d.accept())
        p.view('dev');p.master(mode='dev');pg.evaluate("document.querySelector('#lab-box').open=true");pg.wait_for_timeout(500)
        # ① 시뮬: 사람/인원수
        t=pg.inner_text('#lab-body');assert '변경 후' in t and '목표' in t,t[:200]
        pg.select_option('#lab-sim-from','8');pg.select_option('#lab-sim-to','12');pg.fill('#lab-sim-n','2');pg.dispatch_event('#lab-sim-n','change');pg.wait_for_timeout(300)
        assert pg.evaluate("Array.from(document.querySelectorAll('#lab-body tbody tr')).some(r=>r.children[4].textContent.startsWith('−'))")
        if pg.query_selector('#lab-sim-mode option[value=who]'):
            pg.select_option('#lab-sim-mode','who');pg.wait_for_timeout(300);assert pg.query_selector('#lab-sim-who')
        # ② 과투입 줄이기: 저장 누르기 전에는 저장 안 됨
        pg.click('[data-lab=over]');pg.wait_for_timeout(300)
        inp=pg.query_selector('.lab-cut')
        if inp:
            inp.fill('1');pg.dispatch_event('.lab-cut','change');pg.wait_for_timeout(300)
            assert '저장 안 됨' in pg.inner_text('#lab-over-msg')
            assert not p.ls('ginjo-lab-plans')
            pg.click('#lab-over-save');pg.wait_for_timeout(300)
            assert p.ls('ginjo-lab-plans'),'저장 안 됨'
        # ③ 질문창
        pg.click('[data-lab=ask]');pg.fill('#lab-q','오늘 부족한 시간');pg.click('#lab-ask-go');pg.wait_for_timeout(200)
        assert '미달' in pg.inner_text('#lab-a'),pg.inner_text('#lab-a')
        pg.fill('#lab-q','내일 15시 인원');pg.click('#lab-ask-go');pg.wait_for_timeout(200)
        assert pg.inner_text('#lab-a').strip()
        pg.fill('#lab-q','아무말');pg.click('#lab-ask-go');pg.wait_for_timeout(200);assert '이해하지 못했습니다' in pg.inner_text('#lab-a')
        # ④ 인계 요약 ⑤ 신호등
        pg.click('[data-lab=hand]');pg.wait_for_timeout(200);assert '인계 요약' in pg.inner_text('#lab-hand') and '미달' in pg.inner_text('#lab-hand')
        pg.click('[data-lab=sig]');pg.wait_for_timeout(200);assert '전체' in pg.inner_text('#lab-body') and '오늘 미달' in pg.inner_text('#lab-body')
        assert not p.errors,p.errors
    import datetime
    old=int(datetime.datetime.fromisoformat(daily()['capturedAt'].replace('Z','+00:00')).timestamp()*1000)-10*864e5
    seed={'ginjo-ho-leaders':{'list':[{'id':'l1','name':'가팀장'}],'at':1},'ginjo-im':[{'i':'r1','d':'2026-11-28','y':'크리티컬','p':'홍민원','l':'','t':'x','w':'a','k':{'l1':'O'},'ct':old,'x':0,'a':old}]}
    with Page('gj',seed=seed) as p:
        pg=p.pg;p.view('dev');p.master(mode='dev');pg.evaluate("document.querySelector('#lab-box').open=true");pg.wait_for_timeout(300)
        pg.click('[data-lab=sig]');pg.wait_for_timeout(300);t=pg.inner_text('#lab-body')
        assert 'IM이관 2026-11-28 크리티컬 / 홍민원' in t and '일째' in t and not p.errors,(t,p.errors)
    return 'ok'
if __name__=='__main__':print(run())
