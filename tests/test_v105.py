"""v1.05 인앱귀책 공용: 팀장 이름이 늦게 읽혀도 팀장 칸이 다시 생기고, 비면 이유를 숫자로 보여 줌"""
from lib import *
JS="()=>{const f=[...document.querySelectorAll('iframe')].find(f=>f.title.startsWith('공용'));const d=f.contentDocument;return {cols:[...d.querySelectorAll('#ho-body th.ho-lh')].map(x=>x.textContent),warn:d.getElementById('ho-warn').classList.contains('hidden')?'':d.getElementById('ho-warn').textContent}}"
def blank():
    d=daily()
    for bl in d['blocks']:
        if bl['address'].startswith('I6:'):
            for r in bl['values']:r[0]=''
    return d['blocks']
def run():
    with Page('ia',{'blocks':blank()},clock=False) as p:
        pg=p.pg;pg.wait_for_timeout(2500);pg.click('.sw[data-head=common]');pg.wait_for_timeout(800)
        a=pg.evaluate(JS);assert a['cols']==[] and '팀장 이름을 못 읽었습니다' in a['warn'],a
        pg.evaluate("window.__shellLeaders=()=>['새팀장']");pg.wait_for_timeout(4500)
        b=pg.evaluate(JS);assert b['cols']==['새팀장'] and not b['warn'],b
        assert not p.errors,p.errors
    return 'ok'
if __name__=='__main__':print(run())
