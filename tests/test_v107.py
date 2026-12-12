"""v1.07 팀장 출근: 재직 엑셀의 Staff 탭을 월력과 같은 모양의 표로 보여 줌 (이름은 모두 가짜)"""
from lib import *
import os,tempfile,json
from xlsx_maker import make,roster_cells
from test_v98_roparse import H,P

SH=['계정','K사번','TCK 사번(신)','이름','근무시간','Shift','팀명','입사일','총 휴무','총 근무','12/01 화','12/02 수','12/03 목','12/04 금']
SR=[['cssp-x1','KE1','T1','가상장','0','09:00~18:00','센터장','2020-01-01','9','20','8','휴무','연차','시차'],
    ['cssp-x2','KE2','T2','가상팀','0','07:00~16:00','긴급조치 팀장','2021-01-01','9','22','오후반차','8','','오전반차']]

def run():
    with Page('gj',{'sharedItems':[]}) as p:
        pg=p.pg;pg.on('dialog',lambda d:d.accept());p.connect_folder();p.view('dev');p.master()
        p.view('roster');pg.evaluate("document.getElementById('ro-paste-box').open=true")
        f=os.path.join(tempfile.mkdtemp(),'재직.xlsx');open(f,'wb').write(make([('Staff',roster_cells(SH,SR)),('긴급',roster_cells(H,P))]))
        pg.set_input_files('#ro-xlsx-in',f);pg.wait_for_timeout(1500)
        assert len(p.ls('ginjo-roster')['rows'])==5,pg.inner_text('#ro-note')
        pg.evaluate("document.querySelector('#ro-mode [data-mode=cal]').click();document.querySelector('#ro-sub [data-sub=sch]').click()")
        assert pg.evaluate("!document.querySelector('#ro-staff').classList.contains('hidden')"),'팀장 출근 표 없음'
        assert '팀장 스케줄 · 12월' in pg.inner_text('#ro-staff h3')
        body=pg.evaluate("[...document.querySelectorAll('#ro-staff tbody tr:not(.wl-team)')].map(tr=>[...tr.cells].map(c=>c.textContent))")
        assert body==[['가상장','cssp-x1','8','휴무','연차','시차'],['가상팀','cssp-x2','오후반차','8','','오전반차']],body
        tm=pg.evaluate("[...document.querySelectorAll('#ro-staff tr.wl-team')].map(x=>x.textContent)")
        assert tm==['센터장 · 1명','긴급조치 팀장 · 1명'],tm
        for _ in range(8):pg.clock.run_for(10000);pg.wait_for_timeout(100)
        assert any(x.startswith('wls__') and '가상장' in x for x in p.files()),'공유 파일 없음'
        assert not p.errors,p.errors
    wls={'at':1796600000000,'ds':['2026-12-01'],'rows':[['K9','K9','가상삼','실장','8']]}
    with Page('gj',{'sharedItems':[{'k':'k_wls','p':json.dumps({'v':1,'at':1,'wls':wls},ensure_ascii=False)}]}) as p:
        p.view('roster');p.pg.evaluate("document.querySelector('#ro-mode [data-mode=cal]').click();document.querySelector('#ro-sub [data-sub=sch]').click()");assert '가상삼' in p.pg.inner_text('#ro-staff')
        assert not p.errors,p.errors
    assert 'html:not(.wl-on) #ro-staff{display:none!important}' in html('ia')
    return 'ok'
if __name__=='__main__':print(run())
