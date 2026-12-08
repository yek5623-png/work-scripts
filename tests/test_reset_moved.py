"""초기화 버튼들이 개발 테스트 로그 화면 안으로 옮겨졌고, 눌러서 실제로 비워진다"""
from lib import *
IDS=['ro-clear','ro-x-clear','ap-reset-box','ap-reset-go','edu-clear']
ROSTER={'at':1796000000000,'rows':[{'c':'K1','t':'T1','k':'K1','n':'직원A','s':'NE0500-1400(209)','l':'','j':'2022-01-01','m':'','p':''}]}
def run():
    with Page('gj',seed={'ginjo-roster':ROSTER}) as p:
        pg=p.pg;pg.on('dialog',lambda d:d.accept())
        for i in IDS:
            inside=pg.evaluate("i=>{const e=document.getElementById(i);return !!(e&&e.closest('#dev-view')&&e.closest('#reset-box'))}",i)
            assert inside,i
        p.view('dev');p.master();pg.evaluate("document.querySelector('#reset-box').open=true")
        assert pg.evaluate("document.getElementById('ro-x-gc').options.length")>0
        pg.evaluate("document.getElementById('ro-clear').click()");pg.wait_for_timeout(600)
        v=p.ls('ginjo-roster');assert v and v['rows']==[],v
        assert '초기화했습니다' in pg.inner_text('#rs-ro')
        assert not p.errors,p.errors
    with Page('ia') as p:
        p.pg.wait_for_timeout(2500)
        for fr in p.pg.frames:
            try:
                if not fr.query_selector('#reset-box'):continue
            except Exception:continue
            for i in IDS:assert fr.evaluate("i=>{const e=document.getElementById(i);return !!(e&&e.closest('#dev-view'))}",i),i
        assert not p.errors,p.errors
    return 'ok'
if __name__=='__main__':print(run())
