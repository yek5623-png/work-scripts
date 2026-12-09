"""v.98-1: 엑셀 붙여넣기 제목 줄 자동 인식 (시트 전체·C열부터·열 섞임·예전 방식·제목 불완전·날짜 왼쪽·품의 미리보기)"""
from lib import *

H=['계정','TCK사번(신)','K사번','이름','근무시간','Shift','담당 관리자','입사일','채널 배치일','근속(월)','주차','일자','연락처','12월 1일','12월 2일']
P=[[f'c0000{i}',f'T10{i}',f'K90{i}',f'가나{i}','09-18',f'S{i}','팀장가','2026-01-0'+str(i),'2026-02-01','10','1','','010-1234-567'+str(i),'',('연차' if i==2 else '')] for i in range(1,6)]

def tsv(rows):return '\n'.join('\t'.join(r) for r in rows)

def save_roster(p,text):
    """반환: (안내+제목 줄 표시, 저장된 사람들)"""
    pg=p.pg
    p.view('roster');pg.evaluate("document.getElementById('ro-paste-box').open=true")
    pg.fill('#ro-raw',text);pg.click('#ro-save');pg.wait_for_timeout(300)
    return pg.inner_text('#ro-note')+' | '+pg.inner_text('#ro-hdr'),(p.ls('ginjo-roster') or {}).get('rows',[])

def fresh(text):
    with Page('gj') as p:
        note,rows=save_roster(p,text);appr=(p.ls('ginjo-appr') or {}).get('rows',[])
        assert not p.errors,p.errors
        return note,rows,appr

def names(rows):return sorted((r['c'],r['k'],r['n']) for r in rows)
WANT=sorted((r[0],r[2],r[3]) for r in P)

def run():
    # 제목부터 정확히
    note,rows,appr=fresh(tsv([H]+P))
    assert names(rows)==WANT,(note,rows)
    assert any(a[1]=='가나2' and a[2]=='연차' and a[0].endswith('-12-02') for a in appr),appr
    # 시트 전체: 왼쪽 빈 열 2개, 위 잡동사니 5줄, 아래 빈 줄 25줄 뒤 합계 줄
    junk=[['','','투입률 재직 리스트'],['','','기준일','2026-12-01'],[],['','','메모'],['']]
    body=[['','']+r for r in [H]+P]+[['']]*25+[['','','합계','','','5명']]
    note,rows,_=fresh(tsv(junk+body))
    assert names(rows)==WANT,(note,rows)
    assert '제목 줄 6번째 줄' in note and '사람 5명' in note,note
    # 열 순서 섞기: 이름·계정·K사번을 뒤바꿈
    order=[3,0,2,1]+list(range(4,len(H)))
    note,rows,appr=fresh(tsv([[r[i] for i in order] for r in [H]+P]))
    assert names(rows)==WANT,(note,rows)
    assert any(a[1]=='가나2' for a in appr),appr
    # 예전 방식: 제목 없이 위치 순서
    note,rows,_=fresh(tsv([r[:13] for r in P]))
    assert names(rows)==WANT,(note,rows)
    # 제목 불완전: 이름 열 없음 → 저장 안 함
    H2=list(H);H2[3]='비고'
    note,rows,_=fresh(tsv([H2]+P))
    assert rows==[] and '이름 열을 찾지 못했습니다' in note,(note,rows)
    # 날짜 열이 계정 왼쪽
    order=[13,14]+list(range(13))
    note,rows,appr=fresh(tsv([[r[i] for i in order] for r in [H]+P]))
    assert names(rows)==WANT,(note,rows)
    assert any(a[1]=='가나2' and a[2]=='연차' for a in appr),appr
    # 품의 이전 달 가져오기: 추가·삭제 예정 미리보기와 확인
    with Page('gj') as p:
        pg=p.pg;p.view('approve');pg.evaluate("document.getElementById('ap-paste-box').open=true")
        pg.fill('#ap-raw',tsv([H]+P));pg.click('#ap-import');pg.wait_for_timeout(300)
        t=pg.inner_text('#ap-import-note');assert '추가 1건' in t,t
        rows=p.ls('ginjo-appr')['rows'];assert any(a[1]=='가나2' for a in rows),rows
        # 다음 가져오기에서 가나2 휴가가 빠짐 → 삭제 예정 1건, 확인 전엔 그대로
        P2=[list(r) for r in P];P2[1][14]=''
        P2[0][13]='반차'
        pg.fill('#ap-raw',tsv([H]+P2));pg.click('#ap-import');pg.wait_for_timeout(300)
        t=pg.inner_text('#ap-import-note');assert '삭제 예정 1건' in t,t
        assert pg.is_visible('#ap-import-confirm'),'삭제 예정이 있으면 확인 버튼'
        assert any(a[1]=='가나2' for a in p.ls('ginjo-appr')['rows']),'확인 전에는 지우지 않음'
        pg.click('#ap-import-confirm');pg.wait_for_timeout(300)
        rows=p.ls('ginjo-appr')['rows']
        assert not any(a[1]=='가나2' and a[2]=='연차' for a in rows) and any(a[1]=='가나1' and a[2]=='반차' for a in rows),rows
        assert not p.errors,p.errors
    return 'ok'
