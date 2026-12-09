"""v.98-8: 저장 공간이 가득 찼을 때 — 성공 안내가 뜨지 않고 위쪽 알림, 상태 점검 85% 빨강"""
from lib import *
from test_v98_roparse import H,P,tsv

FULL="(()=>{const s0=Storage.prototype.setItem;Storage.prototype.setItem=function(k,v){if(String(k).startsWith('ginjo-roster')||String(k).startsWith('ginjo-appr')){const e=new Error('full');e.name='QuotaExceededError';throw e;}return s0.call(this,k,v);};})()"

def run():
    with Page('gj') as p:
        pg=p.pg;pg.evaluate(FULL)
        p.view('roster');pg.evaluate("document.getElementById('ro-paste-box').open=true")
        pg.fill('#ro-raw',tsv([H]+P));pg.click('#ro-save');pg.wait_for_timeout(300)
        t=pg.inner_text('#ro-note');assert '저장 완료' not in t and '저장하지 못했습니다' in t,t
        assert pg.is_visible('#ls-full') and '저장 공간이 가득 찼습니다' in pg.inner_text('#ls-full')
        # 품의상신 가져오기도 성공 안내 없음
        p.view('approve');pg.evaluate("document.getElementById('ap-paste-box').open=true")
        pg.fill('#ap-raw',tsv([H]+P));pg.click('#ap-import');pg.wait_for_timeout(300)
        t=pg.inner_text('#ap-import-note');assert '저장하지 못했습니다' in t and '추가 1건' not in t,t
        assert not p.errors,p.errors
    with Page('gj') as p:
        pg=p.pg;pg.evaluate("localStorage.setItem('ginjo-zz-big','x'.repeat(4300000))")
        p.view('dev');pg.evaluate("document.getElementById('health-box').open=true");pg.wait_for_timeout(300)
        pg.evaluate("document.getElementById('health-refresh')&&document.getElementById('health-refresh').click()");pg.wait_for_timeout(500)
        h=pg.evaluate("document.getElementById('health-body').innerHTML");assert 'lsq-red' in h,h[:500]
        assert not p.errors,p.errors
    with Page('gj') as p:
        pg=p.pg;pg.evaluate("localStorage.setItem('ginjo-zz-big','x'.repeat(3700000))")
        p.view('dev');pg.evaluate("document.getElementById('health-box').open=true");pg.wait_for_timeout(300)
        pg.evaluate("document.getElementById('health-refresh')&&document.getElementById('health-refresh').click()");pg.wait_for_timeout(500)
        h=pg.evaluate("document.getElementById('health-body').innerHTML");assert 'lsq-yel' in h,h[:500]
    return 'ok'
