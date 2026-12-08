"""종류별 공유 파일: 받기(sharedItems → 화면 자료)와 보내기(파일 쓰기, 공유 입력에서 빠짐)"""
from lib import *
import json
NOW=1796600000000
def items():
    return [{'k':'k_lib','p':json.dumps({'v':1,'at':NOW,'guides':[['g9','원격가이드','d','','',NOW,0]]},ensure_ascii=False)},
            {'k':'k_act','p':json.dumps({'v':1,'at':NOW,'act':{'list':[['a9',NOW,'다른PC','view','people','원격']]}},ensure_ascii=False)},
            {'k':'k_devlog','p':json.dumps({'v':1,'at':NOW,'clr':0,'rows':[['zz1',NOW-1000,'다른PC','error','people','(자동)','원격 오류']]},ensure_ascii=False)}]
SEED={'ginjo-macros':[{'id':'m1','no':'1','desc':'매크로','at':NOW}],'ginjo-guides':[{'id':'g1','t':'가이드1','d':'x','l':'','c':'','at':NOW}],
 'ginjo-sheets':[{'id':'s1','t':'시트1','d':'x','l':'','c':'','at':NOW}],'ginjo-ext-map':[{'k':'가나다','e':'gnd','at':NOW}],
 'ginjo-ext-src':{'text':'원문','at':NOW,'owner':'a'},'ginjo-act':[{'i':'a1','a':NOW,'w':'나','k':'view','v':'people','m':'x'}]}
def run():
    # 받기
    with Page('gj',{'sharedItems':items()},seed=None) as p:
        assert not p.errors,p.errors
        t=[x['t'] for x in p.ls('ginjo-guides') or []];assert '원격가이드' in t,t
        assert any(x['m']=='원격 오류' for x in p.ls('ginjo-devlog')['list'])
    # 보내기: 5종류가 파일 하나씩, 공유 입력(share-*)에는 분리 항목이 없음
    with Page('gj',{'sharedItems':[]},seed=SEED) as p:
        p.pg.evaluate("window.__devLive('error','시험 오류')");p.connect_folder();p.view('dev');p.master();p.pg.evaluate("document.querySelector('#kind-box').open=true")
        p.pg.click('#kind-all');p.pg.wait_for_timeout(6000)
        names=[f.split(' ')[0].split('__')[0] for f in p.files() if '__' in f.split(' ')[0]]
        for k in ('devlog','lib','ext','act'):assert k in names,(k,names)
        main=[f for f in p.files() if f.startswith('share-')]
        for f in main:
            o=json.loads(f.split(' ',1)[1])
            bad=[k for k in ('macros','guides','sheets','elist','tsnap','act','extMap','extSrc','devLog') if k in o];assert not bad,bad
        assert not p.errors,p.errors
    return 'ok'
if __name__=='__main__':print(run())
