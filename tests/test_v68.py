"""v.68: IM이관 완료·숨김, 확인 현황(실장/선임팀장/팀장·독촉 문구), 시트 바로가기, 데일리 형식 점검, 변경 이력, 정리"""
from lib import *
import json
NOW=1796600000000
IM=[['r1','2026-12-07','크리티컬','가','2026-12-20','내용1','직원A','l1:O|l2:O',NOW,0,NOW,0],
    ['r2','2026-12-06','IM','나','','내용2','직원B','l1:C|l2:O',NOW,0,NOW-1,0],
    ['r3','2026-10-01','IM','다','','오래','직원B','l3:C',1,0,1,0]]
def run():
    with Page('gj',{'sharedItems':[{'k':'k_im','p':json.dumps({'v':1,'at':NOW,'im':IM},ensure_ascii=False)}]}) as p:
        pg=p.pg;pg.on('dialog',lambda d:d.accept())
        p.view('im');pg.wait_for_timeout(400)
        # 완료(한 명이라도 확인) 표시, 오래된 완료 줄은 자동 숨김
        st=pg.evaluate("Array.from(document.querySelectorAll('#im-body tbody tr')).map(t=>[t.querySelector('[data-f=p]').value,t.classList.contains('im-done')])")
        assert ['나',True] in st and ['가',False] in st and not any(x[0]=='다' for x in st),st
        assert pg.inner_text('#im-hidn')=='1'
        pg.check('#im-showhid');pg.wait_for_timeout(300)
        assert pg.evaluate("Array.from(document.querySelectorAll('#im-body tbody tr')).some(t=>t.querySelector('[data-f=p]').value==='다')")
        pg.uncheck('#im-showhid');pg.wait_for_timeout(300)
        # 숨김 버튼
        pg.evaluate("()=>{const tr=Array.from(document.querySelectorAll('#im-body tbody tr')).find(t=>t.querySelector('[data-f=p]').value==='나');tr.querySelector('[data-a=hide]').click();}");pg.wait_for_timeout(300)
        assert not pg.evaluate("Array.from(document.querySelectorAll('#im-body tbody tr')).some(t=>t.querySelector('[data-f=p]').value==='나')")
        rows={r['p']:r for r in p.ls('ginjo-im')};assert rows['나']['hd']==1
        # 확인 현황: 대기는 미완료 줄만, 독촉 문구
        p.view('dev');pg.evaluate("document.querySelector('#chk-box').open=true");pg.wait_for_timeout(400)
        t=pg.inner_text('#chk-body');assert '팀장 (' in t,t
        w=pg.evaluate("(()=>{const r=Array.from(document.querySelectorAll('#chk-body tbody tr')).filter(x=>x.querySelector('td'));const o={};r.forEach(x=>{o[x.querySelector('th').textContent]=Array.from(x.querySelectorAll('td')).map(c=>c.textContent)});return o})()")
        l2=[v for v in w.values() if v[0]=='0' and v[1]=='1']  # l2: r1에서 O(미완료) 1건, r2는 완료라 대기 제외
        assert l2,w
        # 시트 바로가기
        pg.evaluate("document.querySelector('#links-box').open=true");pg.fill('#lk-name','1팀 시트');pg.fill('#lk-url','javascript:alert(1)');pg.click('#lk-add');pg.wait_for_timeout(200)
        assert not p.ls('ginjo-links'),p.ls('ginjo-links')
        pg.fill('#lk-url','https://example.com/sheet1');pg.click('#lk-add');pg.wait_for_timeout(300)
        assert p.ls('ginjo-links')[0]['u']=='https://example.com/sheet1'
        p.view('links');assert pg.get_attribute('#lk-view a','href')=='https://example.com/sheet1' and pg.get_attribute('#lk-view a','rel')=='noopener noreferrer'
        # 데일리 점검(정상) · 변경 이력 · 정리
        p.view('dev');pg.evaluate("['dchk-box','chg-box','arc-box'].forEach(i=>document.getElementById(i).open=true)");pg.wait_for_timeout(500)
        assert '확인 필요' in pg.inner_text('#dchk-body') or '이상 없음' in pg.inner_text('#dchk-body')
        assert '시트 바로가기 추가' in pg.inner_text('#chg-body')
        assert '전체 ' in pg.inner_text('#arc-body')
        assert not p.errors,p.errors
    # 데일리 형식이 바뀌면 경고
    with Page('gj',{'blocks':[]}) as p:
        p.view('dev');p.pg.evaluate("document.querySelector('#dchk-box').open=true");p.pg.wait_for_timeout(500)
        t=p.pg.inner_text('#dchk-body');assert '확인 필요' in t and ('읽은 블록' in t or '예상과 다릅니다' in t),t
    # 정상 데일리는 범위 점검 통과(시간 경과 경고는 제외)
    with Page('gj') as p:
        p.view('dev');p.pg.evaluate("document.querySelector('#dchk-box').open=true");p.pg.wait_for_timeout(500)
        t=p.pg.inner_text('#dchk-body');assert '범위가 예상과 다릅니다' not in t and '종류가 예상과 다릅니다' not in t,t
    # 인앱귀책 공용 칸에 바로가기 메뉴
    with Page('ia') as p:
        p.pg.wait_for_timeout(2500)
        assert p.pg.evaluate("Array.from(document.querySelectorAll('.grp[data-app=common] button[data-view]')).map(b=>b.dataset.view).includes('links')")
        assert not p.errors,p.errors
    return 'ok'
if __name__=='__main__':print(run())
