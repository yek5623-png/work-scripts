"""v.98-2·3: xlsx 읽개, 마스터 전용 엑셀 첨부(재직 리스트)"""
from lib import *
import base64,os,tempfile
from xlsx_maker import make,roster_cells
from test_v98_roparse import H,P

READ="async b=>{const u=Uint8Array.from(atob(b),c=>c.charCodeAt(0));try{return await window.xlsxRead(u.buffer);}catch(e){return {err:String(e.message||e)};}}"

def rd(pg,data):return pg.evaluate(READ,base64.b64encode(data).decode())

def run():
    with Page('gj') as p:
        pg=p.pg
        x=make([('명단',{'A1':'이름','B1':('00123','inline'),'C1':(46357,'date'),'D1':(7,'f'),'E1':(0,'err'),'F1':(('가나','다라'),'rich'),'G1':(3.5,'n'),'H1':(True,'b'),'A3':'끝','B2':(0,'fnocache')}),('둘째',{'B2':'x'})],merges={'명단':['A1:A2']})
        r=rd(pg,x);assert 'err' not in r,r
        assert r['sheets']==['명단','둘째'] and r['sheet']=='명단',r
        row=r['rows'][0];assert row[:8]==['이름','00123','2026-12-01','7','#오류','가나다라','3.5','TRUE'],row
        assert r['rows'][1][0]=='' and r['rows'][1][1]=='' and r['rows'][2][0]=='끝',r['rows']
        assert r['r0']==1 and r['c0']==0,r
        # 1904 기준, sharedStrings 없음, 무압축
        r=rd(pg,make([('S',{'B3':(44895,'date'),'C3':('가','inline')})],date1904=True,shared=False,stored=True))
        assert r['rows']==[['2026-12-01','가']] and r['r0']==3 and r['c0']==1,r
        # 시트 고르기
        r=pg.evaluate("async b=>{const u=Uint8Array.from(atob(b),c=>c.charCodeAt(0));return await window.xlsxRead(u.buffer,{sheet:'둘째'});}",base64.b64encode(x).decode())
        assert r['sheet']=='둘째' and r['rows']==[['x']],r
        # .xls(옛 형식)·깨진 파일
        r=rd(pg,bytes.fromhex('D0CF11E0A1B11AE1')+b'\0'*100);assert '다른 이름으로 저장' in r['err'],r
        # 5,001행 시트는 너무 큼
        big={f'A{i}':(i,'n') for i in range(1,5002)}
        r=rd(pg,make([('큰',big)]));assert '너무' in r['err'],r
        assert not p.errors,p.errors
    # Task 3: 마스터 전용 첨부
    f=os.path.join(tempfile.mkdtemp(),'재직.xlsx');open(f,'wb').write(make([('메모',{'A1':'빈 시트'}),('재직',roster_cells(H,P,'C',6))]))
    with Page('gj') as p:
        pg=p.pg;p.view('roster');pg.evaluate("document.getElementById('ro-paste-box').open=true")
        assert not pg.is_visible('#ro-xlsx'),'마스터 아니면 버튼 안 보임'
        pg.set_input_files('#ro-xlsx-in',f);pg.wait_for_timeout(800)
        assert not (p.ls('ginjo-roster') or {}).get('rows'),'마스터 아니면 저장 안 됨'
        p.view('dev');p.master();p.view('roster')
        assert pg.is_visible('#ro-xlsx'),'마스터면 보임'
        pg.set_input_files('#ro-xlsx-in',f);pg.wait_for_timeout(1000)
        rows=(p.ls('ginjo-roster') or {}).get('rows',[])
        assert sorted(r['n'] for r in rows)==[r[3] for r in P],(rows,pg.inner_text('#ro-note'))
        t=pg.inner_text('#ro-hdr');assert '계정=C' in t and '이름=F' in t and '재직' in t,t
        assert not p.errors,p.errors
    # 품의상신 이전 달 가져오기: 마스터면 엑셀 파일로
    with Page('gj') as p:
        pg=p.pg;p.view('approve');pg.evaluate("document.getElementById('ap-paste-box').open=true")
        assert not pg.is_visible('#ap-xlsx')
        pg.set_input_files('#ap-xlsx-in',f);pg.wait_for_timeout(800)
        assert not any(a[1]=='가나2' for a in (p.ls('ginjo-appr') or {}).get('rows',[])),'마스터 아니면 반영 안 됨'
        p.view('dev');p.master();p.view('approve')
        assert pg.is_visible('#ap-xlsx')
        pg.set_input_files('#ap-xlsx-in',f);pg.wait_for_timeout(1000)
        assert any(a[1]=='가나2' and a[2]=='연차' for a in p.ls('ginjo-appr')['rows']),pg.inner_text('#ap-import-note')
        assert not p.errors,p.errors
    return 'ok'
