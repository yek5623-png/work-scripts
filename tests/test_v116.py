"""v1.17 팀장 체크리스트(한 화면): 일괄·단일 항목, 휴무일 닫힘, 저장·공유, 인앱·귀책 메뉴 (이름은 모두 가짜)"""
from lib import *
from test_v111 import blocks
import json,os,re,glob

def run():
    with Page('gj',{'sharedItems':[],'blocks':blocks()}) as p:
        pg=p.pg;pg.on('dialog',lambda d:d.accept());p.connect_folder()
        m=pg.evaluate("(()=>{const d=new Date();return d.toISOString().slice(0,7)})()")
        p.view('lchk');m=pg.input_value('#lc-date')[:7]
        assert not pg.is_visible('#lc-add') and pg.is_visible('#lc-lock'),'일반 팀장은 항목 추가 불가'
        src=open(glob.glob(os.path.join(os.path.dirname(__file__),'..','*','템플릿','긴조웹_템플릿.txt'))[0],encoding='utf-8').read()
        senior=re.search(r"HO_LEAD=\['([^']+)'",src).group(1)
        pg.evaluate("n=>localStorage.setItem('ginjo-me',n)",senior)
        wls={'at':1,'ds':[m+'-01',m+'-02',m+'-03'],'rows':[['cssp-x1','K1','가상팀장갑','가상팀','휴무|8|연차'],['cssp-x2','K2','가상팀장을','가상팀','8|8|8']]}
        pg.evaluate("v=>localStorage.setItem('ginjo-wls',v)",json.dumps(wls,ensure_ascii=False))
        p.view('people');p.view('lchk')
        cols=lambda:pg.locator('#lc-wrap thead th').all_inner_texts()
        pg.fill('#lc-all','공지 확인');pg.click('#lc-all-form button')
        pg.select_option('#lc-one-who','가상팀장을');pg.fill('#lc-one','개별 면담');pg.click('#lc-one-form button')
        assert cols()[1:3]==['가상팀장갑','가상팀장을'],cols()
        box=lambda t,n:pg.locator('#lc-wrap input[aria-label="%s %s"]'%(n,t))
        day=lambda d:(pg.fill('#lc-date',m+'-'+d),pg.dispatch_event('#lc-date','change'))
        day('01');assert box('공지 확인','가상팀장갑').count()==0 and box('공지 확인','가상팀장을').count()==1,'휴무는 닫힘'
        assert '휴무' in cols()[1]
        day('02');box('공지 확인','가상팀장갑').check()
        assert not box('공지 확인','가상팀장을').is_checked() and box('개별 면담','가상팀장갑').count()==0 and box('개별 면담','가상팀장을').count()==1
        day('01');assert not box('공지 확인','가상팀장을').is_checked(),'날짜별로 따로'
        day('02');assert box('공지 확인','가상팀장갑').is_checked()
        assert pg.evaluate("document.querySelectorAll('#lc-wrap tbody tr:not(.lc-sep)').length")==2
        # v1.25: CP 는 팀장 칸에 나오고, 선임은 항목별로 대상을 뺄 수 있음
        cp=re.search(r"HO_CP=\['([^']+)'",src).group(1)
        assert cp in cols(),cols()
        pg.locator('#lc-wrap [data-lc-pick]').first.click();pg.locator('#lc-wrap input[data-ex="가상팀장을"]').uncheck()
        assert box('공지 확인','가상팀장을').count()==0 and box('공지 확인','가상팀장갑').count()==1 and '제외' in pg.inner_text('#lc-wrap')
        pg.locator('#lc-wrap input[data-ex="가상팀장을"]').check();assert box('공지 확인','가상팀장을').count()==1
        for _ in range(8):pg.clock.run_for(10000);pg.wait_for_timeout(100)
        f=p.files();assert any(x.startswith('lci__') and '공지 확인' in x for x in f) and any(x.startswith('lcc__') for x in f),'공유 파일 없음'
        pg.locator('#lc-wrap [data-lc-del]').nth(1).click();assert pg.locator('#lc-wrap [data-lc-del]').count()==1
        assert not p.errors,p.errors
    other={'v':1,'at':1,'lci':[{'i':'z1','t':'받은 항목','ld':'','at':5}]}
    with Page('gj',{'sharedItems':[{'k':'k_lci','p':json.dumps(other,ensure_ascii=False)}],'blocks':blocks()}) as p:
        p.view('lchk');assert '받은 항목' in p.pg.inner_text('#lc-wrap')
        assert not p.errors,p.errors
    b=blocks()
    for x in b:
        if x['address']=='I6:K140':x['values'][1]=['가상팀장을/이경윤',1,'']
    with Page('gj',{'sharedItems':[],'blocks':b}) as p:
        p.connect_folder();p.view('lchk')
        assert p.pg.locator('#lc-one-who option').all_inner_texts()[:2]==['가상팀장갑','가상팀장을']
    with Page('ia') as p:
        pg=p.pg;pg.wait_for_timeout(2500)
        menu=lambda k:pg.evaluate("k=>[...document.querySelectorAll('#side .grp[data-app='+k+'] button[data-view]')].map(b=>b.textContent)",k)
        assert menu('inapp')[menu('inapp').index('외부 팀즈')+1]=='팀장 업무표 및 체크리스트' and menu('gwijaek')[menu('gwijaek').index('교육 인원')+1]=='팀장 체크리스트','메뉴 위치'
        assert '팀장 업무표 및 체크리스트' in menu('inapp') and '팀장 체크리스트' in menu('gwijaek') and '팀장 체크리스트' not in menu('common'),(menu('inapp'),menu('gwijaek'))
        for app in ('inapp','gwijaek'):
            pg.evaluate("a=>document.querySelector('#side .grp[data-app='+a+'] button[data-view=lchk]').click()",app);pg.wait_for_timeout(2000)
        assert not p.errors,p.errors
    return 'ok'
if __name__=='__main__':print(run())
