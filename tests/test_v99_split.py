"""v.99: 재직 엑셀 하나(긴급·CS인앱·귀책전담 탭)를 넣으면 긴급은 재직 리스트, 인앱·귀책은 다른 팀 명단(검색 전용)으로 나눠 저장"""
from lib import *
import os,tempfile
from xlsx_maker import make,roster_cells
from test_v98_roparse import H,P

def run():
    P2=[[('i'+r[0])]+list(r[1:]) for r in P[:3]];P3=[[('g'+r[0])]+list(r[1:]) for r in P[:2]]
    with Page('gj') as p:
        pg=p.pg;pg.on('dialog',lambda d:d.accept());p.view('dev');p.master()
        p.view('roster');pg.evaluate("document.getElementById('ro-paste-box').open=true")
        f=os.path.join(tempfile.mkdtemp(),'재직.xlsx');open(f,'wb').write(make([('CS인앱',roster_cells(H,P2)),('긴급',roster_cells(H,P)),('귀책전담',roster_cells(H,P3))]))
        pg.set_input_files('#ro-xlsx-in',f);pg.wait_for_timeout(1500)
        assert len(p.ls('ginjo-roster')['rows'])==5,pg.inner_text('#ro-note')
        x=p.ls('ginjo-roster-x')['g'];assert len(x['인앱']['rows'])==3 and len(x['귀책']['rows'])==2,x
        assert x['인앱']['rows'][0][0].startswith('i'),x['인앱']['rows'][0]
        t=pg.inner_text('#ro-hdr');assert '인앱 3명' in t and '귀책 2명' in t,t
        assert not p.errors,p.errors
    return 'ok'
