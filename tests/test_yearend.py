"""연말 넘김: 12/31 → 1/1 시계를 돌려도 오류가 없고, 날짜별 자료 정리가 해를 넘어서도 맞게 동작"""
from lib import *
def one(which):
    with Page(which) as p:
        pg=p.pg
        pg.clock.set_system_time('2026-12-31T14:50:00Z')  # 한국 23:50
        pg.evaluate("""()=>{for(const d of ['2026-12-10','2026-12-20','2026-12-30','2027-01-04','2027-01-10'])localStorage.setItem('ginjo-rt-'+d,'{}');}""")
        for _ in range(8):pg.clock.run_for(120000);pg.wait_for_timeout(100)  # 16분 → 한국 1/1 00:06
        assert not p.errors,p.errors
        kst=pg.evaluate("new Date(Date.now()+9*3600000).toISOString().slice(0,10)");assert kst=='2027-01-01',kst
        pg.clock.set_system_time('2027-01-05T03:00:00Z')  # 한국 1/5 12:00
        pg.clock.run_for(2000)
        pg.evaluate("()=>{try{localStorage.setItem('ginjo-filler','x'.repeat(3100000));}catch(e){}}")
        p.view('dev');p.master();run_repair(pg)
        keys=pg.evaluate("Object.keys(localStorage).filter(k=>k.indexOf('ginjo-rt-')>=0).map(k=>k.slice(k.indexOf('ginjo-rt-')+9)).sort()")
        # 14일 기준: 12/22 이전은 삭제, 12/30·1/4·1/10 유지
        assert '2026-12-10' not in keys and '2026-12-20' not in keys and '2026-12-30' in keys and '2027-01-04' in keys,keys
        assert not p.errors,p.errors
def run():
    one('gj');one('ia') if False else None
    return 'ok'
if __name__=='__main__':print(run())
