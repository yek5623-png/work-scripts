"""v.99: .xlsb(엑셀 바이너리)도 읽기 · 파일 고르기 창에 xlsx/xlsm/xlsb 보이기"""
from lib import *
import base64,os,tempfile
from xlsx_maker import make_xlsb,roster_cells
from test_v98_roparse import H,P
from test_v98_xlsx import rd

def run():
    with Page('gj') as p:
        pg=p.pg
        x=make_xlsb([('긴급',{'B2':'계정','C2':'이름','B3':'c001','C3':'가나1','D3':7,'E3':-3,'F3':2.5,'G3':(46357.0,'date'),'H3':('안쪽','inl'),'I3':('','err'),'J3':True}),('CS인앱',{'A1':'인앱사람'})])
        r=rd(pg,x);assert 'err' not in r,r
        assert r['sheets']==['긴급','CS인앱'] and r['sheet']=='긴급',r
        assert r['r0']==2 and r['c0']==1,r
        assert r['rows'][0][:2]==['계정','이름'],r['rows']
        assert r['rows'][1]==['c001','가나1','7','-3','2.5','2026-12-01','안쪽','#오류','TRUE'],r['rows'][1]
        r2=pg.evaluate("async b=>{const u=Uint8Array.from(atob(b),c=>c.charCodeAt(0));return await window.xlsxRead(u.buffer,{sheet:'CS인앱'});}",base64.b64encode(x).decode())
        assert r2['rows']==[['인앱사람']],r2
        for i in ['ro-xlsx-in','ap-xlsx-in','xp-file']:
            acc=pg.get_attribute('#'+i,'accept');assert all(e in acc for e in ['.xlsx','.xlsm','.xlsb']),(i,acc)
        # 재직 리스트를 xlsb로 첨부해 저장
        pg.on('dialog',lambda d:d.accept());p.view('dev');p.master()
        p.view('roster');pg.evaluate("document.getElementById('ro-paste-box').open=true")
        cells={k:(v if not str(v).isdigit() else str(v)) for k,v in roster_cells(H,P).items()}
        f=os.path.join(tempfile.mkdtemp(),'재직.xlsb');open(f,'wb').write(make_xlsb([('긴급',cells)]))
        pg.set_input_files('#ro-xlsx-in',f);pg.wait_for_timeout(900)
        assert len(p.ls('ginjo-roster')['rows'])==5,pg.inner_text('#ro-note')
        assert not p.errors,p.errors
    return 'ok'
