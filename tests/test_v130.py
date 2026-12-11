import sys; sys.path.insert(0,'tests') if 'tests' not in sys.path else None
from lib import *
def run():
    with Page('gj') as p:
        pg=p.pg;pg.wait_for_timeout(1500)
        assert pg.query_selector('#nav-my') is None
        pg.evaluate("()=>{localStorage.setItem('ginjo-me','가나다');window.__navMy()}")
        assert pg.inner_text('#nav-my-head') if pg.query_selector('#nav-my-head') else pg.inner_text('#nav-my .nav-group-head span')=='나다 메뉴'
        pg.click('#nav-edit');pg.wait_for_selector('#nm-panel')
        for k in ('roster','handover','lchk','srep'): pg.click('#nm-panel [data-list=all] [data-k=%s] [data-nm=add]'%k)
        keys=lambda:pg.eval_on_selector_all('#nav-my [data-my]','e=>e.map(x=>x.dataset.my)')
        assert keys()==['roster','handover','lchk','srep'],keys()
        assert pg.query_selector('#nav>button[data-view=roster]'),'원래 메뉴는 그대로'
        pg.drag_and_drop('#nm-panel [data-list=f] [data-k=srep]','#nm-panel [data-list=f] [data-k=roster]');assert keys()[0]=='srep',keys()
        pg.drag_and_drop('#nm-panel [data-list=all] [data-k=forecast]','#nm-panel [data-list=f]');assert 'forecast' in keys(),keys()
        pg.click('#nm-panel [data-list=f] [data-k=forecast] [data-nm=del]');assert 'forecast' not in keys()
        top=lambda i:pg.evaluate("s=>document.querySelector(s).getBoundingClientRect().top",i)
        pg.drag_and_drop('#nm-panel [data-list=o] [data-k="g:nav-my"]','#nm-panel [data-list=o] [data-k="v:issues"]')
        assert top('#nav [data-view=people]')<top('#nav-my')<top('#nav [data-view=issues]'),'순서'
        assert top('#nav-close')>top('#nav-links') and top('#nav-edit')>top('#nav-close')
        pg.drag_and_drop('#nm-panel [data-list=o] [data-k="g:nav-my"]','#nm-panel [data-list=o] [data-k="v:people"]')
        assert top('#nav [data-view=people]')<top('#nav-my'),'현황 고정'
        pg.click('#nm-panel [data-nm=close]');assert pg.query_selector('#nm-panel') is None
        pg.click('#nav-my .nav-group-head');pg.click('#nav-my [data-my=handover]');assert pg.is_visible('#ho-view')
        pg.evaluate("()=>{localStorage.setItem('ginjo-me','라마바');window.__navMy()}")
        assert pg.inner_text('#nav-my .nav-group-head span')=='마바 메뉴' and keys()==[''],keys()
        assert not p.errors,p.errors
