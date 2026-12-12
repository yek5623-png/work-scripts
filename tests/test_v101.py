"""v1.01: 마스터 메뉴/개발 테스트 로그 고르기·전환, 메뉴 구조 편집은 마스터 메뉴 안, 다른 팀 명단 엑셀 고르기(팀→탭 자동, 탭 직접 선택), 버전 표시 v1.01"""
from lib import *
import os,tempfile
from xlsx_maker import make,roster_cells
from test_v98_roparse import H,P

def run():
    P2=[[('i'+r[0])]+list(r[1:]) for r in P[:3]];P3=[[('g'+r[0])]+list(r[1:]) for r in P[:2]]
    with Page('gj') as p:
        pg=p.pg;pg.on('dialog',lambda d:d.accept())
        assert CUR_LABEL in pg.inner_text('footer') and CUR_VER in pg.inner_text('footer') and CUR_LABEL.startswith('v1.')
        p.view('dev');p.master(mode='dev')
        # 개발 테스트 로그를 고르면 마스터 항목은 숨김, 전환 버튼만 보임
        assert pg.is_visible('[data-dv=chk-box]') and not pg.is_visible('[data-dv=repair-box]') and not pg.is_visible('[data-dv=nav-struct-box]')
        assert pg.inner_text('#dev-mode-sw').startswith('마스터 메뉴로')
        pg.click('#dev-mode-sw');pg.wait_for_timeout(200)
        assert pg.is_visible('[data-dv=repair-box]') and pg.is_visible('[data-dv=nav-struct-box]') and not pg.is_visible('[data-dv=chk-box]')
        assert pg.inner_text('#dev-view h2')=='마스터 메뉴' and '개발 테스트 로그로' in pg.inner_text('#dev-mode-sw')
        pg.click('[data-dv=nav-struct-box]');pg.click('#nav-struct-edit');pg.wait_for_timeout(200);assert pg.is_visible('#nav-struct-dlg')
        pg.click('#nav-struct-close')
        # 다른 팀 명단: 엑셀 고르기 → 팀에 맞는 탭 자동 선택 → 팀 바꾸면 탭도 바뀜 → 저장
        p.view('roster');pg.evaluate("document.getElementById('ro-x-box').open=true")
        assert pg.is_visible('#ro-x-xlsx')
        f=os.path.join(tempfile.mkdtemp(),'재직.xlsx');open(f,'wb').write(make([('긴급',roster_cells(H,P)),('CS인앱',roster_cells(H,P2)),('귀책전담',roster_cells(H,P3)),('메모',{'A1':'메모'})]))
        pg.select_option('#ro-x-g','인앱');pg.set_input_files('#ro-x-xlsx-in',f);pg.wait_for_timeout(1200)
        assert pg.input_value('#ro-x-sheet')=='CS인앱' and '3명 읽음' in pg.inner_text('#ro-x-file'),pg.inner_text('#ro-x-file')
        pg.select_option('#ro-x-g','귀책');pg.wait_for_timeout(800)
        assert pg.input_value('#ro-x-sheet')=='귀책전담' and '2명 읽음' in pg.inner_text('#ro-x-file'),pg.inner_text('#ro-x-file')
        pg.click('#ro-x-save');pg.wait_for_timeout(500)
        x=p.ls('ginjo-roster-x')['g'];assert len(x['귀책']['rows'])==2 and x['귀책']['rows'][0][0].startswith('g'),x
        assert '엑셀 탭 귀책전담' in pg.inner_text('#ro-x-note') and not pg.is_visible('#ro-x-tabs')
        # 탭을 직접 고름(팀 이름과 다른 탭이면 확인 후 저장)
        pg.select_option('#ro-x-g','인앱');pg.set_input_files('#ro-x-xlsx-in',f);pg.wait_for_timeout(1200)
        pg.select_option('#ro-x-sheet','긴급');pg.wait_for_timeout(800)
        assert '5명 읽음' in pg.inner_text('#ro-x-file'),pg.inner_text('#ro-x-file')
        pg.click('#ro-x-save');pg.wait_for_timeout(500)
        assert len(p.ls('ginjo-roster-x')['g']['인앱']['rows'])==5
        assert len(p.ls('ginjo-roster-x')['g']['귀책']['rows'])==2,'다른 팀 명단은 그대로'
        assert not p.errors,p.errors
    with Page('gj') as p:  # 마스터가 아니면 엑셀 고르기 버튼 없음
        pg=p.pg;p.view('roster');pg.evaluate("document.getElementById('ro-x-box').open=true")
        assert pg.is_visible('#ro-x-xlsx') and not p.errors  # v1.32: 마스터가 아니어도 보임
    return 'ok'
if __name__=='__main__':print(run())
