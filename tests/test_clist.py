"""마감 체크리스트(긴조 마감업무): 등록→체크, 14:00에 체크만 풀림, 파일 공유, 인앱귀책 메뉴에는 없음."""
from lib import *
def run():
    with Page('gj') as p:
        pg=p.pg;pg.on('dialog',lambda d:d.accept());p.connect_folder();p.view('clist')
        pg.fill('#cl-new','시험 항목');pg.click('#cl-add');pg.wait_for_timeout(300)
        pg.check('#cl-list input[type=checkbox]');assert '1 / 1' in pg.inner_text('#cl-state')
        pg.clock.run_for(5000);pg.wait_for_timeout(800)
        assert any(x.startswith('clist__') and '시험 항목' in x for x in p.files()),p.files()
        # 시험 시계는 02시 무렵 → 05시를 지나도 유지, 14시를 지나면 체크만 풀림
        pg.clock.fast_forward(4*3600000);p.view('clist');assert pg.is_checked('#cl-list input[type=checkbox]')
        pg.clock.fast_forward(9*3600000);p.view('clist')
        assert not pg.is_checked('#cl-list input[type=checkbox]') and '시험 항목' in pg.inner_text('#cl-list') and not p.errors,p.errors
    with Page('ia') as p:
        p.pg.wait_for_timeout(2000);assert '마감 체크리스트' not in p.pg.inner_text('#side') and not p.errors,p.errors
    return 'ok'
if __name__=='__main__':print(run())
