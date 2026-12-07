"""시프트 해석 확인: 30분이 붙은 시프트(1830-2300 → 19:00~23:00)는 정상으로 본다 (함수만 따로 실행)"""
import re,subprocess,os,tempfile
from lib import TEMPLATES
def run():
    t=open(TEMPLATES['gj'],encoding='utf-8').read()
    i=t.index('function shiftSuspects(r,atMin){');j=t.index('\n}\n',i)+3
    js="const state={daily:{schedule:[{id:'T1',name:'a',shift:'NP1830-2300(42)',flag:'4.2',window:{startMinutes:1140,endMinutes:1380}},{id:'T2',name:'b',shift:'NE1200-2100',flag:'6',window:{startMinutes:720,endMinutes:1080}}]}};const E={};\n"+t[i:j]+"\nconst o={};for(const at of [1118,1140,1200])o[at]=shiftSuspects({at:0},at).map(x=>x.id);console.log(JSON.stringify(o));"
    f=tempfile.mktemp(suffix='.js');open(f,'w',encoding='utf-8').write(js)
    out=subprocess.run(['node',f],capture_output=True,text=True).stdout.strip();os.remove(f)
    assert out=='{"1118":["T2"],"1140":["T2"],"1200":["T2"]}',out
    return 'ok'
if __name__=='__main__':print(run())
