"""v1.10 데일리 R열에 지각·조퇴가 있으면 근태 이슈로 자동 등록, 인앱귀책에도 탭 보임"""
from lib import *
import re

def blocks():
    """가짜 사번이 있는 앞의 두 줄에 지각·조퇴를 적음"""
    b=daily()['blocks'];get=lambda a:next(x for x in b if x['address']==a)['values']
    # 시험 자료의 사번(ID000)은 앱이 읽는 모양이 아니라 두 줄만 가짜 C사번으로 바꿈
    for i,(cid,why,a,z) in enumerate([('cssp-test01','지각','09:00','09:30'),('cssp-test02','개인사유 조퇴','','')]):
        get('C6:C140')[i]=[cid];get('R6:R140')[i]=[why];get('L6:M140')[i]=[a,z]
    return b

def run():
    with Page('gj',{'blocks':blocks()}) as p:
        pg=p.pg;pg.on('dialog',lambda d:d.accept())
        rows=p.ls('ginjo-att')['rows']
        assert sorted(r['t'] for r in rows)==['조퇴','지각'],rows
        late=next(r for r in rows if r['t']=='지각');early=next(r for r in rows if r['t']=='조퇴')
        assert late['d']==daily()['date'] and late['id'] and late['tm']=='09:00~09:30 (30분)' and early['tm']=='' and early['rs']=='개인사유 조퇴' and late['rs']=='지각',(late,early)
        p.view('att');assert pg.inner_text('#at-count')=='2건'
        pg.click('#at-rows tr:first-child button');assert pg.inner_text('#at-count')=='1건'
        pg.reload();pg.wait_for_timeout(1500);p.view('att')
        assert pg.inner_text('#at-count')=='1건','지운 기록은 다시 생기지 않음'
        assert len(p.ls('ginjo-att')['rows'])==2
        assert not p.errors,p.errors
    with Page('ia',{'blocks':blocks()}) as p:
        pg=p.pg;pg.wait_for_timeout(2500)
        pg.evaluate("[...document.querySelectorAll('#side button')].find(b=>b.textContent.includes('근태 이슈')).click()");pg.wait_for_timeout(800)
        f=pg.frame_locator('iframe[title="인앱 화면"]')
        assert f.locator('#at-view').is_visible() and f.locator('#at-count').inner_text()=='2건'
        g=pg.frame_locator('iframe[title="귀책 화면"]')
        key=[x for x in pg.evaluate("Object.keys(localStorage)") if x.endswith(':ginjo-att')]
        assert key==['ia:ginjo-att'],key
        assert not p.errors,p.errors
    assert "k:'att'+(APP_CONFIG.ns||'')" in html('ia')
    return 'ok'
if __name__=='__main__':print(run())
