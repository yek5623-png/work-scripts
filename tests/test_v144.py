"""v1.44 데일리 엑셀 파일 → 데일리 JSON (플로우 고장 대비 첨부). 이름은 가린 자료(tests/fixtures)만 사용"""
from lib import *
import base64,json,os
from xlsx_maker import make,make_xlsb
FX=os.path.join(os.path.dirname(__file__),'fixtures','daily_sanitized.json')
TODAY="(()=>{const l=new Date(Date.now()+9*3600000);if(l.getUTCHours()<5)l.setUTCDate(l.getUTCDate()-1);return l.toISOString().slice(0,10)})()"
def col(l):
    n=0
    for ch in l:n=n*26+ord(ch)-64
    return n
def name(c):
    s=''
    while c:c,r=divmod(c-1,26);s=chr(65+r)+s
    return s
def cells(d):
    out={}
    for b in d['blocks']:
        a=b['address'].split(':')[0];c0=col(''.join(ch for ch in a if ch.isalpha()));r0=int(''.join(ch for ch in a if ch.isdigit()))
        for i,row in enumerate(b['values']):
            for j,v in enumerate(row):
                if v=='' or v is None:continue
                out[name(c0+j)+str(r0+i)]=(v,'n') if isinstance(v,(int,float)) else (v,'s')
    out['BL7']=('#N/A','err') if False else out.get('BL7',('x','s'))
    return out
def run():
    d=json.load(open(FX,encoding='utf-8'))
    with Page('gj') as p:
        pg=p.pg;today=pg.evaluate(TODAY);from datetime import date,timedelta
        t=date.fromisoformat(today);nm=lambda x:'긴급 %02d(%d)'%(x.month,x.day)
        c=cells(d);sheets=[('메모',{'A1':'x'}),(nm(t),c),(nm(t+timedelta(days=1)),c)]
        for mk in (make,make_xlsb):
            data=mk(sheets)
            r=pg.evaluate("async b=>{const f=new File([Uint8Array.from(atob(b),c=>c.charCodeAt(0))],'a.xlsx');return await dailyFromXlsx(f)}",base64.b64encode(data).decode())
            assert r['type']=='ginjo-daily-blocks' and r['date']==today and r['sourceSheet']==nm(t),(r['date'],today)
            for b in d['blocks']:
                g=[x for x in r['blocks'] if x['address'].split(':')[0]==b['address'].split(':')[0]][0]['values']
                for i,row in enumerate(b['values']):
                    for j,v in enumerate(row):
                        w=g[i][j];assert (w==v) or (isinstance(v,(int,float)) and isinstance(w,(int,float)) and abs(w-v)<1e-9) or (v in('',None) and w==''),(b['address'],i,j,v,w)
            assert len(r['forecast'])==9 and r['forecast'][0]['sheetName']==nm(t+timedelta(days=1)) and 'values' in r['forecast'][0] and r['forecast'][1].get('error')=='시트 없음',r['forecast'][:2]
            assert r['next'] and r['next']['date']==(t+timedelta(days=1)).isoformat() and r['forecast'][0]['staff'],'내일 시트 · 명단'
        # 화면 단추: 파일을 고르면 수동 데일리로 저장
        pg.evaluate("""async b=>{const d=await navigator.storage.getDirectory(),fh=await d.getFileHandle('d.xlsx',{create:true}),w=await fh.createWritable();await w.write(Uint8Array.from(atob(b),c=>c.charCodeAt(0)));await w.close();window.showOpenFilePicker=async()=>[fh];}""",base64.b64encode(make(sheets)).decode())
        pg.evaluate("document.getElementById('manual-xlsx').click()");pg.wait_for_timeout(3500)
        m=p.ls('ginjo-manual-daily');assert m and m['data']['date']==today,(m and m['data'].get('date'),pg.inner_text('#manual-state'))
        assert not p.errors,p.errors
    return 'ok'
if __name__=='__main__':print(run())
