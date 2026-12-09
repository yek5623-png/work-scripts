"""v.98-4: 양식 바뀜 경고 (재직 리스트 붙여넣기)"""
from lib import *
from test_v98_roparse import H,P,tsv

def run():
    with Page('gj') as p:
        pg=p.pg;p.view('roster');pg.evaluate("document.getElementById('ro-paste-box').open=true")
        pg.on('dialog',lambda d:d.accept())
        def put(text):pg.fill('#ro-raw',text);pg.click('#ro-save');pg.wait_for_timeout(300)
        put(tsv([H]+P))
        f=p.ls('ginjo-fmt-roster');assert f and f['n']==5 and 'shift' in f['names'],f
        assert not any(x[0].isdigit() for x in f['names']),'날짜 제목은 지문에서 뺌'
        # 다음 달: 날짜만 바뀜 → 경고 없음
        H2=list(H);H2[13]='1월 1일';H2[14]='1월 2일'
        put(tsv([H2]+P));assert not pg.is_visible('#ro-fmt-warn'),'날짜만 바뀌면 경고 없음'
        # Shift 열이 빠짐 → 경고, 저장 안 됨
        cut=lambda r:r[:5]+r[6:]
        P3=[cut(r) for r in P];P3[0][3]='바뀐이름'
        put(tsv([cut(H)]+P3))
        assert pg.is_visible('#ro-fmt-warn'),'경고가 보여야 함'
        t=pg.inner_text('#ro-fmt-warn');assert 'Shift 열이 없어졌습니다' in t,t
        assert not any(r['n']=='바뀐이름' for r in p.ls('ginjo-roster')['rows']),'확인 전엔 저장 안 됨'
        assert any(x['k']=='warning' and '양식' in x['m'] for x in p.pg.evaluate("JSON.parse(localStorage.getItem('ginjo-devlog')||'{\"list\":[]}').list")),'개발 로그에 주의'
        pg.click('#ro-fmt-ok');pg.wait_for_timeout(300)
        assert any(r['n']=='바뀐이름' for r in p.ls('ginjo-roster')['rows'])
        assert 'shift' not in p.ls('ginjo-fmt-roster')['names'] and not pg.is_visible('#ro-fmt-warn')
        # 사람 수가 절반 미만 → 경고
        put(tsv([cut(H)]+P3[:2]));t=pg.inner_text('#ro-fmt-warn');assert '사람 수' in t,t
        assert not p.errors,p.errors
    # 품의상신 가져오기: 양식이 바뀌면 확인 버튼을 눌러야 반영
    with Page('gj') as p:
        pg=p.pg;p.view('approve');pg.evaluate("document.getElementById('ap-paste-box').open=true")
        pg.fill('#ap-raw',tsv([H]+P));pg.click('#ap-import');pg.wait_for_timeout(300)
        assert p.ls('ginjo-fmt-appr'),'첫 가져오기 후 지문'
        cut=lambda r:r[:5]+r[6:];P2=[cut(r) for r in P];P2[0][13]='반차'
        pg.fill('#ap-raw',tsv([cut(H)]+P2));pg.click('#ap-import');pg.wait_for_timeout(300)
        t=pg.inner_text('#ap-import-note');assert 'Shift 열이 없어졌습니다' in t,t
        assert not any(a[1]=='가나1' and a[2]=='반차' for a in p.ls('ginjo-appr')['rows'])
        pg.click('#ap-import-confirm');pg.wait_for_timeout(300)
        assert any(a[1]=='가나1' and a[2]=='반차' for a in p.ls('ginjo-appr')['rows'])
        assert not p.errors,p.errors
    return 'ok'
