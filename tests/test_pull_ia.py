"""인앱귀책: 폴더 직접 읽기는 재직 리스트·품의상신만 켜짐(종류별 공유 파일은 안 읽음)"""
from lib import *
from test_pull import FS
import json
NOW=1796600000000
def run():
    files={'공유데이터':{'lib__share-20261207-190000-aaaa1111.json':json.dumps({'v':1,'at':NOW,'guides':[['g9','폴더가이드','d','','',NOW,0]]},ensure_ascii=False)},
        '재직리스트':{'share-20261207-190002-cccc3333.json':json.dumps({'v':2,'at':NOW,'savedBy':'x','rows':[['K1','T1','K1','직원A','NE0500-1400(209)','','2022-01-01','','']]},ensure_ascii=False)},
        '품의상신':{'share-20261207-190003-dddd4444.json':json.dumps({'v':1,'at':NOW,'rows':[['2026-12-30','IDX','A','x','y',NOW]],'clr':{}},ensure_ascii=False)}}
    with Page('ia') as p:
        p.pg.wait_for_timeout(3000)
        frs=[]
        for fr in p.pg.frames:
            try:
                if fr.query_selector('#shared-folder-btn'):frs.append(fr)
            except Exception:pass
        for fr in frs:
            fr.evaluate(FS,files);fr.evaluate("document.querySelector('#shared-folder-btn').click()")
        p.pg.wait_for_timeout(9000)
        res=[]
        for fr in frs:
            keys=fr.evaluate("Array.from({length:localStorage.length},(_,i)=>localStorage.key(i))")
            ro=[k for k in keys if k.endswith('ginjo-roster')];ap=[k for k in keys if k.endswith('ginjo-appr')];gd=[k for k in keys if k.endswith('ginjo-guides')]
            assert ro and 'K1' in fr.evaluate("k=>localStorage.getItem(k)",ro[0]),keys
            assert ap and 'IDX' in fr.evaluate("k=>localStorage.getItem(k)",ap[0]),keys
            assert not gd or '폴더가이드' not in fr.evaluate("k=>localStorage.getItem(k)",gd[0])
            res.append(1)
        for fr in frs:
            t=fr.evaluate("document.querySelector('#ro-kp')&&document.querySelector('#ro-kp').textContent")
            assert t and '적용함' in t,t
        assert res,'앱 프레임을 찾지 못함'
        assert not p.errors,p.errors
    return 'ok(%d개 앱)'%len(res)
if __name__=='__main__':print(run())
