"""폴더 직접 읽기(종류별·재직·품의), 새 버전 알림, 오래된 파일 정리"""
from lib import *
import json
FS="""(files)=>{
 const mkFile=(txt)=>({kind:'file',getFile:async()=>({size:txt.length,text:async()=>txt})});
 const mkDir=(name,map)=>({kind:'directory',name,queryPermission:async()=>'granted',requestPermission:async()=>'granted',
  getDirectoryHandle:async(n)=>{if(!(n in map.dirs))throw Object.assign(new Error('nf'),{name:'NotFoundError'});return mkDir(n,{dirs:{},files:map.dirs[n]});},
  getFileHandle:async(n,o)=>{if(!(n in map.files)){if(o&&o.create){map.files[n]='';return {createWritable:async()=>({write:async()=>{},close:async()=>{},abort:async()=>{}})};}throw new Error('nf');}return mkFile(map.files[n]);},
  removeEntry:async(n)=>{delete map.files[n];window.__removed.push(n);},
  entries:async function*(){for(const [n,t] of Object.entries(map.files))yield [n,mkFile(t)];}});
 window.__removed=[];window.__fs=files;
 window.showDirectoryPicker=async()=>mkDir('root',{dirs:files,files:{}});
}"""
NOW=1796600000000
def run():
    old={('act__share-2026110%d-100000-%08x.json'%(i%9+1,i)):json.dumps({'v':1,'at':NOW,'act':{'list':[]}}) for i in range(12)}
    files={'공유데이터':{**old,
        'lib__share-20261207-190000-aaaa1111.json':json.dumps({'v':1,'at':NOW,'guides':[['g9','폴더가이드','d','','',NOW,0]]},ensure_ascii=False),
        'ver__share-20261207-190001-bbbb2222.json':json.dumps({'v':1,'at':NOW,'ver':'20991231.9'}),},
        '재직리스트':{'share-20261207-190002-cccc3333.json':json.dumps({'v':2,'at':NOW,'savedBy':'x','rows':[['K1','T1','K1','직원A','NE0500-1400(209)','','2022-01-01','','']]},ensure_ascii=False)},
        '품의상신':{'share-20261207-190003-dddd4444.json':json.dumps({'v':1,'at':NOW,'rows':[['2026-12-30','IDX','A','x','y',NOW]],'clr':{}},ensure_ascii=False)}}
    with Page('gj',{'sharedItems':[]}) as p:
        p.pg.evaluate(FS,files);p.pg.click('#shared-folder-btn',force=True);p.pg.wait_for_timeout(500)
        p.pg.wait_for_timeout(8000)   # 6초 뒤 첫 읽기
        t=[x['t'] for x in p.ls('ginjo-guides') or []];assert '폴더가이드' in t,t
        assert p.pg.query_selector('#ver-banner'),'새 버전 알림 없음'
        ro=p.ls('ginjo-roster');assert ro and any(r.get('n')=='직원A' for r in ro['rows']),ro
        ap=p.ls('ginjo-appr');assert any(r[1]=='IDX' for r in ap['rows']),ap
        assert not p.errors,p.errors
        p.pg.wait_for_timeout(24000)  # 30초 뒤 정리
        rem=p.pg.evaluate('window.__removed');assert len(rem)==4 and all(n.startswith('act__') for n in rem),rem  # 12개 중 최신 8개만 남김
    return 'ok'
if __name__=='__main__':print(run())
