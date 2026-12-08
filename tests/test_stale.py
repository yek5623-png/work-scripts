"""새로고침을 멈춘 화면(개발 로그)에서는 '데일리 생성이 …분 전' 경고를 남기지 않고, 현황 화면에서는 남긴다."""
from lib import *
def warns(p):return [x for x in ((p.ls('ginjo-devlog') or {}).get('list') or []) if '데일리 생성이' in x['m']]
def run():
    for view,want in (('dev',False),('people',True)):
        with Page('gj') as p:
            p.view(view);p.pg.route('https://test.local/**',lambda r:r.abort())
            p.pg.clock.run_for(45*60000);p.pg.wait_for_timeout(500)
            got=[x for x in warns(p) if x['v']==view]
            assert bool(got)==want and not p.errors,(view,got,p.errors)
    return 'ok'
if __name__=='__main__':print(run())
