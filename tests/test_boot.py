from lib import *
def run(which):
    with Page(which) as p:
        assert not p.errors,p.errors
        if which=='gj':
            ver=p.pg.evaluate("(document.querySelector('footer')||document.body).innerText.match(/20\\d{6}\\.\\d+/)?.[0]")
            assert ver,'버전 표시 없음'
            for v in ('people','issues','roster','approve','dev'):
                p.view(v);assert not p.errors,(v,p.errors)
        else:
            ver='(인앱귀책 껍데기 열림)';p.pg.wait_for_timeout(2500);assert not p.errors,p.errors
    return ver
if __name__=='__main__':
    for w in ('gj','ia'):print(w,run(w))
