"""v.69: 정기 보관 — 폴더 연결 후 「보관/1개월」「보관/3개월」에 파일 저장"""
from lib import *
def run():
    with Page('gj') as p:
        pg=p.pg;pg.on('dialog',lambda d:d.accept())
        p.connect_folder();p.view('dev');p.master(mode='dev')
        pg.evaluate("document.querySelector('#arc-box').open=true");pg.wait_for_timeout(300)
        pg.click('#arv-now');pg.wait_for_timeout(1500)
        names=[f for f in p.files() if '보관' in str(f)]
        assert len(names)>=2,p.files()
        j=''.join(map(str,names));assert '"kind":"1m"' in j and '"kind":"3m"' in j and '"roster"' in j,names
        assert not p.errors,p.errors
    return 'ok'
if __name__=='__main__':print(run())
