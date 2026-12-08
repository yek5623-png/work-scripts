"""인앱귀책 IM이관·인수인계: 팀장은 인앱+귀책 데일리에서만. 저장돼 있던 다른 이름은 안 보임."""
import copy
from lib import *
def run():
    # 시험 자료의 사번(ID022)은 화면이 사번으로 인식하지 않아 K 사번으로 바꿔 넣습니다
    d=daily()
    for bl in d['blocks']:
        if bl['address'].startswith('C6:'):
            for r in bl['values']:
                if str(r[0]).startswith('ID'):r[0]='K'+r[0][2:]
    g=copy.deepcopy(d)
    for bl in g['blocks']:
        if bl['address'].startswith('I6:'):
            for r in bl['values']:
                if str(r[0]).startswith('직원'):r[0]='귀책'+r[0]
    enc=lambda x:base64.b64encode(json.dumps(x,ensure_ascii=False).encode()).decode()
    p=Page('ia',extra={'blocks':d['blocks']},seed={'ginjo-ho-leaders':{'at':1,'list':[{'id':'l1','name':'옛긴조팀장','del':False}]}})
    p.body=p.body.replace('"dataGwijaek":"'+enc(d)+'"','"dataGwijaek":"'+enc(g)+'"')
    with p:
        pg=p.pg;pg.wait_for_timeout(2500);pg.click('.sw[data-head=common]');pg.wait_for_timeout(800)
        get="(k)=>{const f=[...document.querySelectorAll('iframe')].find(f=>f.title.startsWith(k));return f.contentWindow.__leaderNames()}"
        ia,gj=pg.evaluate(get,'인앱'),pg.evaluate(get,'귀책')
        assert ia and gj and set(ia)!=set(gj),(ia,gj)
        pg.evaluate("document.querySelector('.grp[data-app=common] button[data-view=im]').click()");pg.wait_for_timeout(800)
        t=pg.evaluate("[...document.querySelectorAll('iframe')].find(f=>!f.hidden).contentDocument.getElementById('im-view').innerText")
        assert all(n in t for n in ia+gj) and '옛긴조팀장' not in t and not p.errors,(ia,gj,t[:600],p.errors)
    return 'ok'
if __name__=='__main__':print(run())
