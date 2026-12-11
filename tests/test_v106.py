"""v1.06 재직 리스트 아래 월력: 명단 탭의 날짜 칸을 이름·사번과 함께 표로 보여 주고 공유 (이름은 모두 가짜)"""
from lib import *
import json
HEAD=['No.','계정','TCK사번','K사번','이름','근무시간','Shift','담당 관리자','입사일','12/01','12/02','12/03','12/04','12/05']
def tsv(rows):return '\n'.join('\t'.join(r) for r in [HEAD]+rows)
ROWS=[['1','K1001','T1','K1001','가상일','5시','NE0500-1400(209)','팀장갑','2022-01-01','휴무','1','연차','반차1','시차'],
      ['-','-','-','-','-','반차1','NE0500-0900(105)','','','','','','',''],
      ['2','K1002','T2','K1002','가상이','8시','NE0800-1700(209)','팀장을','2022-01-01','1','주말','','휴무','1']]
def run():
    with Page('gj',{'sharedItems':[]}) as p:
        p.connect_folder();p.view('roster')
        assert p.pg.evaluate("document.querySelector('#ro-wl').classList.contains('hidden')"),'자료 없으면 숨김'
        p.pg.evaluate("t=>{document.querySelector('#ro-raw').value=t;document.querySelector('#ro-save').click();}",tsv(ROWS));p.pg.wait_for_timeout(800)
        head=p.pg.evaluate("[...document.querySelectorAll('#ro-wl thead th')].map(x=>x.textContent)")
        body=p.pg.evaluate("[...document.querySelectorAll('#ro-wl tbody tr:not(.wl-team)')].map(tr=>[...tr.cells].map(c=>c.textContent))")
        assert head[0]=='이름' and head[1]=='사번' and len(head)==7 and head[2].startswith('1') and '12월' in p.pg.evaluate("document.querySelector('#ro-wl h3').textContent"),head
        got={r[0]:r[1:] for r in body}
        assert got['가상일']==['K1001','휴무','출근','연차','반차1','시차'],got
        assert got['가상이']==['K1002','출근','주말','','휴무','출근'],got
        tm=p.pg.evaluate("[...document.querySelectorAll('#ro-wl tr.wl-team')].map(x=>x.textContent)")
        assert tm==['팀장갑 팀 · 1명','팀장을 팀 · 1명'],tm
        p.pg.evaluate("(()=>{const s=document.querySelector('#ro-team');s.value='팀장을';s.dispatchEvent(new Event('change'));})()");p.pg.wait_for_timeout(400)
        names=p.pg.evaluate("[...document.querySelectorAll('#ro-wl tbody tr:not(.wl-team) td:first-child')].map(x=>x.textContent)")
        assert names==['가상이'],names
        assert 'lv' not in str(p.ls('ginjo-roster')) and len(p.ls('ginjo-wl')['rows'])==2
        for _ in range(8):p.pg.clock.run_for(10000);p.pg.wait_for_timeout(100)
        assert any(f.startswith('wl__') and '가상일' in f for f in p.files()),'월력 공유 파일 없음'
        assert not p.errors,p.errors
    # 다른 PC: 공유로 받은 월력이 보임
    wl={'at':1796600000000,'ds':['2026-12-01'],'rows':[['K9','K9','가상삼','팀장병','1']]}
    with Page('gj',{'sharedItems':[{'k':'k_wl','p':json.dumps({'v':1,'at':1,'wl':wl},ensure_ascii=False)}]}) as p:
        p.view('roster');assert '가상삼' in p.pg.evaluate("document.querySelector('#ro-wl').textContent")
        assert not p.errors,p.errors
    # 인앱귀책에서는 숨김(코드만 있음)
    assert 'html:not(.wl-on) #ro-wl{display:none!important}' in html('ia')
    return 'ok'
if __name__=='__main__':print(run())
