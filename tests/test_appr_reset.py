"""품의상신 달별 초기화: 10월만 지워지고 11월은 남는다, 되돌리기"""
from lib import *
NOW=1796600000000
def run():
    rows=[['2026-10-05','ID1','A','x','y',NOW],['2026-11-05','ID2','A','x','y',NOW]]
    with Page('gj',{'sharedItems':[]},seed={'ginjo-appr':{'rows':rows}}) as p:
        p.pg.on('dialog',lambda d:d.accept())
        p.view('dev');p.master(mode='dev');p.pg.evaluate("document.querySelector('#reset-box').open=true;document.querySelector('#ap-reset-box').open=true")
        p.pg.select_option('#ap-reset-m','2026-10');p.pg.click('#ap-reset-go');p.pg.wait_for_timeout(500)
        left=[r[0] for r in p.ls('ginjo-appr')['rows']];assert not [x for x in left if x.startswith('2026-10')] and '2026-11-05' in left,left
        p.pg.click('#ap-reset-undo');p.pg.wait_for_timeout(300)
        left=[r[0] for r in p.ls('ginjo-appr')['rows']];assert '2026-10-05' in left and '2026-11-05' in left,left
        assert not p.errors,p.errors
    return 'ok'
if __name__=='__main__':print(run())
