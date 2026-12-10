"""v1.03: 폴더에서 받은 내용과 같으면 다시 올리지 않음(온드라이브 파일 수 줄이기)"""
from lib import *
import json
FS="""(files)=>{
 window.__written=[];window.__fs=files;let seq=0;
 const mkFile=(txt)=>({kind:'file',getFile:async()=>({size:txt.length,text:async()=>txt})});
 const mkDir=(name,map)=>({kind:'directory',name,queryPermission:async()=>'granted',requestPermission:async()=>'granted',
  getDirectoryHandle:async(n)=>{if(!(n in map.dirs))map.dirs[n]={};return mkDir(n,{dirs:{},files:map.dirs[n]});},
  getFileHandle:async(n,o)=>{if(!(n in map.files)&&!(o&&o.create))throw new Error('nf');
   return {...mkFile(map.files[n]||''),createWritable:async()=>{let b='';return {write:async(c)=>{b+=c},close:async()=>{map.files[n]=b;window.__written.push(n);},abort:async()=>{}}}};},
  removeEntry:async(n)=>{delete map.files[n];},
  entries:async function*(){for(const [n,t] of Object.entries(map.files))yield [n,mkFile(t)];}});
 window.showDirectoryPicker=async()=>mkDir('root',{dirs:files,files:{}});
}"""
NOW=1796600000000
def doc(o):return json.dumps({'v':1,'at':NOW,**o},ensure_ascii=False)
GUIDE=['g9','폴더가이드','d','','',NOW,0]
def folder():
    return {'공유데이터':{'lib__share-20261207-190000-aaaa1111.json':doc({'guides':[GUIDE]}),
        'devlog__share-20261207-190000-aaaa2222.json':doc({'clr':0,'rows':[['zz1',NOW-1000,'다른PC','error','people','(자동)','원격 오류']]})}}
def open_with(p,files):
    p.pg.evaluate(FS,files);p.pg.click('#shared-folder-btn',force=True);p.pg.wait_for_timeout(500)
def run_for(p,sec):
    for _ in range(sec//5):p.pg.clock.run_for(5000);p.pg.wait_for_timeout(100)
def count(p,k):return sum(1 for n in p.pg.evaluate('window.__written') if n.startswith(k+'__'))
def run():
    # 받기만 한 PC는 같은 내용을 다시 올리지 않음
    with Page('gj',{'sharedItems':[]}) as p:
        open_with(p,folder());run_for(p,150)
        assert any(x['t']=='폴더가이드' for x in p.ls('ginjo-guides') or []),'폴더 자료를 못 받음'
        assert count(p,'lib')==0,('받은 lib를 다시 올림',count(p,'lib'))
        assert count(p,'devlog')==0,('받은 devlog를 다시 올림',count(p,'devlog'))
        # 상태 보고: 내 상태는 한 번, 다른 PC 보고를 받았다고 또 올리지 않음
        assert count(p,'hb')==1,count(p,'hb')
        t=p.pg.evaluate('Date.now()')
        p.pg.evaluate("a=>{window.__fs['공유데이터'][a[0]]=a[1]}",['hb__share-20991231-000000-bbbb1111.json',doc({'hb':{'other1':{'n':'남','a':'gj','v':'x','p':'granted','pl':0,'e':0,'t':t}}})])
        run_for(p,150)
        assert 'other1' in (p.ls('ginjo-hb') or {}),'상태 보고를 못 받음'
        assert count(p,'hb')==1,('남의 상태 보고를 받고 다시 올림',count(p,'hb'))
        # 6시간이 지나도 폴더에 파일이 있으면 같은 내용은 다시 안 올림
        run_for(p,60)
        p.pg.evaluate("()=>{const s=JSON.parse(localStorage.getItem('ginjo-ks-sig'));for(const k in s)s[k].t=0;localStorage.setItem('ginjo-ks-sig',JSON.stringify(s));}")
        run_for(p,90)
        assert count(p,'lib')==0,('시간이 지났다고 다시 올림',count(p,'lib'))
        assert not p.errors,p.errors
    # 내게만 있는 자료가 있으면 합쳐서 올림
    with Page('gj',{'sharedItems':[]},seed={'ginjo-guides':[{'id':'g1','t':'내가이드','d':'x','l':'','c':'','at':NOW}]}) as p:
        open_with(p,folder());run_for(p,90)
        assert count(p,'lib')==1,count(p,'lib')
        body=[v for n,v in p.pg.evaluate("window.__fs['공유데이터']").items() if n.startswith('lib__') and '내가이드' in v]
        assert body and '폴더가이드' in body[0],'합친 내용이 아님'
        assert not p.errors,p.errors
    return 'ok'
if __name__=='__main__':print(run())
