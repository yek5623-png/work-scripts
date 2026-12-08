"""인수인계·IM이관 최종 저장 버튼: 폴더가 없으면 이유를 알려 주고, 있으면 파일을 쓴다. 민원인은 CS·SS·EDP 선택."""
from lib import *
FILL="""()=>{const e=document.querySelector('#im-body tbody tr[data-id] [data-f=p]');e.value='EDP';e.dispatchEvent(new Event('input',{bubbles:true}));}"""
def run():
    with Page('ia') as p:
        pg=p.pg;pg.wait_for_timeout(2500)
        pg.evaluate("document.querySelector('.sw[data-head=common]').click()");pg.wait_for_timeout(500)
        f=pg.query_selector('iframe[title="공용 화면"]').content_frame()
        f.evaluate("window.__setView('im')");pg.wait_for_timeout(300)
        f.evaluate("document.getElementById('im-add').click()");pg.wait_for_timeout(300)
        assert f.evaluate("[...document.querySelector('#im-body [data-f=p]').options].map(o=>o.value)")==['','CS','SS','EDP']
        f.evaluate(FILL);f.click('#im-final');pg.wait_for_timeout(500)
        assert '연결되지 않았습니다' in f.inner_text('#im-final-note')
        f.evaluate(FAKE_FOLDER);f.evaluate("document.getElementById('shared-folder-btn').click()");pg.wait_for_timeout(500)
        f.click('#im-final');pg.wait_for_timeout(4000)
        assert '저장했습니다' in f.inner_text('#im-final-note'),f.inner_text('#im-final-note')
        assert any(x.startswith('im__') and 'EDP' in x for x in f.evaluate('window.__files'))
        f.evaluate("window.__setView('handover')");pg.wait_for_timeout(300);f.click('#ho-final');pg.wait_for_timeout(4000)
        assert '저장했습니다' in f.inner_text('#ho-final-note'),f.inner_text('#ho-final-note')
        assert not p.errors,p.errors
    with Page('gj') as p:
        p.view('handover');p.connect_folder();p.pg.click('#ho-add');p.pg.fill('#ho-body textarea','시험 인계');p.pg.click('#ho-final');p.pg.wait_for_timeout(2500)
        t=p.pg.inner_text('#ho-final-note');assert '저장했습니다' in t and not p.errors,(t,p.errors)
    return 'ok'
if __name__=='__main__':print(run())
