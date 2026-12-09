"""진단 복사: 이름·사번을 가리고, 인앱귀책도 종류 분리를 켜서 종류별 파일을 보낸다."""
from lib import *
def run():
    log={'clr':0,'list':[{'i':'a1','a':1796700000000,'w':'홍길동','k':'error','v':'people','b':'','m':'시험 오류 cssp-abc12 K12345 https://x.y/z 김가나'}]}
    with Page('gj',seed={'ginjo-devlog':log,'ginjo-roster':{'at':1,'rows':[['김가나']]}}) as p:
        pg=p.pg;p.view('dev');p.master();pg.context.grant_permissions(['clipboard-read','clipboard-write'],origin='https://test.local')
        pg.evaluate("document.getElementById('repair-copy').click()");pg.wait_for_timeout(600)
        t=pg.evaluate("navigator.clipboard.readText()")
        assert '[진단 묶음]' in t and '시험 오류' in t and '종류 분리 켬' in t,t
        assert all(x not in t for x in ['abc12','K12345','x.y','김가나','홍길동']) and not p.errors,(t,p.errors)
    with Page('ia') as p:
        assert 'const KIND_SPLIT=true;' in p.body
        p.pg.wait_for_timeout(2000);assert not p.errors,p.errors
    return 'ok'
if __name__=='__main__':print(run())
