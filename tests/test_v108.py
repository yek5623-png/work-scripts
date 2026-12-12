"""v1.08 월력 검색(이름·사번, 상담사+팀장)과 금일 출근자만 보기 (이름은 모두 가짜)"""
from lib import *
import datetime

def run():
    with Page('gj') as p:
        pg=p.pg;p.view('roster');pg.evaluate("document.querySelector('#ro-mode [data-mode=cal]').click()")
        assert pg.evaluate("document.querySelector('#wl-bar').classList.contains('hidden')"),'자료 없으면 검색 줄 숨김'
        # 업무일이 어느 쪽이든 되도록 브라우저 오늘 앞뒤 사흘에 같은 값
        today=datetime.date.fromisoformat(pg.evaluate("new Date(Date.now()+9*3600000).toISOString().slice(0,10)"))
        ds=[(today+datetime.timedelta(i)).isoformat() for i in (-1,0,1)]
        if len({d[:7] for d in ds})>1:ds=[d for d in ds if d[:7]==today.isoformat()[:7]]
        def rows(spec):return [[c,k,n,l,'|'.join([v]*len(ds))] for c,k,n,l,v in spec]
        pg.evaluate("([a,b])=>{localStorage.setItem('ginjo-wl',JSON.stringify(a));localStorage.setItem('ginjo-wls',JSON.stringify(b));document.querySelector('#ro-team').dispatchEvent(new Event('change'));}",
            [{'at':1,'ds':ds,'rows':rows([('cssp-aa1','K111','가상일','팀장갑','1'),('cssp-bb2','K222','가상이','팀장갑','휴무'),('cssp-cc3','K333','가상삼','팀장갑','반차1')])},
             {'at':1,'ds':ds,'rows':rows([('cssp-zz9','K999','가상장','실장','8'),('cssp-yy8','K888','가상팀','실장','연차')])}])
        names=lambda i:pg.evaluate("i=>[...document.querySelectorAll(i+':not(.hidden) tbody tr:not(.wl-team) td:first-child')].map(x=>x.textContent)",i)
        assert names('#ro-wl')==['가상삼','가상이','가상일'] and names('#ro-staff')==['가상장','가상팀'],(names('#ro-wl'),names('#ro-staff'))
        text=pg.inner_text('#ro-wl tbody');assert '출근' in text and '휴무' in text and '반차1' in text,text
        pg.fill('#wl-q','가상이');assert names('#ro-wl')==['가상이'] and names('#ro-staff')==[]
        pg.fill('#wl-q','K999');assert names('#ro-wl')==[] and names('#ro-staff')==['가상장']
        pg.fill('#wl-q','cssp-aa');assert names('#ro-wl')==['가상일']
        pg.fill('#wl-q','없는사람');assert pg.is_visible('#wl-none') and names('#ro-wl')==[]
        pg.fill('#wl-q','');pg.click('#wl-today')
        assert names('#ro-wl')==['가상삼','가상일'] and names('#ro-staff')==['가상장'],(names('#ro-wl'),names('#ro-staff'))
        assert pg.get_attribute('#wl-today','aria-pressed')=='true'
        pg.click('#wl-today');assert len(names('#ro-wl'))==3
        assert not p.errors,p.errors
    assert 'html:not(.wl-on) #wl-bar{display:none!important}' in html('ia')
    return 'ok'
if __name__=='__main__':print(run())
