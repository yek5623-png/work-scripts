"""v.98-7: 블랙박스 — 최근 행동 50칸, 오류 순간 기록(새로고침 뒤에도), 이름·사번·입력값 없음, 진단 복사에 포함"""
from lib import *

def bb(pg):return pg.evaluate("window.__v98.bbText()")

def run():
    with Page('gj') as p:
        pg=p.pg
        for v in ['ot','ext','roster']:p.view(v)
        pg.evaluate("document.getElementById('ro-paste-box').open=true");pg.fill('#ro-raw','김테스트\tK777777')
        t=bb(pg);assert t.count('view')>=3 and 'roster' in t and 'ext' in t,t
        assert '김테스트' not in t and 'K777777' not in t,'입력값은 기록하지 않음'
        pg.evaluate("window.dispatchEvent(new ErrorEvent('error',{error:new TypeError('홍길동 K123456 오류'),message:'홍길동 K123456 오류',lineno:4321}))");pg.wait_for_timeout(600)
        p.errors.clear()
        t=bb(pg);assert '오류 순간 기록 1건' in t and 'TypeError' in t,t
        assert '홍길동' not in t and 'K123456' not in t,t
        for i in range(60):pg.evaluate("window.__v98.bbAdd('click','test-btn')")
        assert pg.evaluate("window.__v98.bbRing().length")==50
        pg.evaluate("window.__v98.bbFlush()");pg.wait_for_timeout(300)
        pg.reload();pg.wait_for_timeout(1500)
        t=bb(pg);assert '오류 순간 기록 1건' in t and 'test-btn' in t,'새로고침 뒤에도 남음: '+t[:300]
        p.view('dev');assert pg.evaluate("!document.getElementById('bb-dot').classList.contains('hidden')"),'새 오류 표시'
        pg.evaluate("navigator.clipboard.writeText=async t=>{window.__clip=t}")
        pg.evaluate("document.getElementById('dev-copy-err').click()");pg.wait_for_timeout(500)
        c=pg.evaluate("window.__clip||''");assert '[블랙박스]' in c and 'TypeError' in c,c[:300]
        assert pg.evaluate("document.getElementById('bb-dot').classList.contains('hidden')"),'복사하면 표시 꺼짐'
        assert not p.errors,p.errors
    return 'ok'
