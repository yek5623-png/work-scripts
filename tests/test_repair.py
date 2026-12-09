"""만능 수리: 마스터 화면에서 실행 → 폴더·쓰기읽기·대기열·저장소 손상 수리·받기·다시 보내기 결과 표시, 로그·진단에 남음"""
from lib import *
import json
RW="""()=>{window.__files=[];const mkDir=(n)=>({kind:'directory',name:n,queryPermission:async()=>'granted',requestPermission:async()=>'granted',getDirectoryHandle:async(x)=>mkDir(x),
 async *entries(){for(const f of window.__files){const nm=f.split(' ')[0];yield [nm,{kind:'file'}];}},
 getFileHandle:async(nm)=>({getFile:async()=>{const f=window.__files.find(x=>x.split(' ')[0]===nm)||'';const t=f.slice(nm.length+1);return {size:t.length,text:async()=>t};},createWritable:async()=>{let buf='';return {write:async(c)=>{buf+=c},close:async()=>{window.__files.push(nm+' '+buf)},abort:async()=>{}}}}),
 removeEntry:async()=>{}});window.showDirectoryPicker=async()=>mkDir('root');}"""
def wait_done(pg,sec):
    for _ in range(sec*2):
        if pg.evaluate("document.querySelector('#repair-note').textContent.startsWith('끝')"):return
        pg.wait_for_timeout(500)
    raise AssertionError('수리가 끝나지 않음: '+pg.inner_text('#repair-note'))
def run():
    with Page('gj') as p:
        pg=p.pg;pg.on('dialog',lambda d:d.accept())
        pg.evaluate(RW);pg.click('#shared-folder-btn',force=True);pg.wait_for_timeout(500)
        pg.evaluate("window.__kqGap=300;localStorage.setItem('ginjo-handover','{깨진')")
        p.view('dev');p.master();pg.evaluate("document.querySelector('#repair-box').open=true");pg.wait_for_timeout(300)
        assert pg.is_visible('#repair-run')
        pg.click('#repair-run');wait_done(pg,120)
        body=pg.inner_text('#repair-body')
        for w in ('공유 폴더 연결·읽기쓰기 권한 정상','파일 쓰기 → 다시 읽기 정상','깨진 저장 자료 1개','전송 대기열 정상'):assert w in body,(w,body)
        assert pg.evaluate("localStorage.getItem('ginjo-handover')")!='{깨진'
        names=[f.split(' ')[0].split('__')[0] for f in p.files() if '__' in f.split(' ')[0]];assert 'test' in names,names
        assert pg.evaluate("!!localStorage.getItem('ginjo-repair-last')")
        assert not p.errors,p.errors
    with Page('gj') as p:  # 폴더 없음 → 못 고침으로 알려 줌
        p.view('dev');p.master();p.pg.evaluate("document.querySelector('#repair-box').open=true");p.pg.click('#repair-run')
        wait_done(p.pg,60)
        assert '연결돼 있지 않습니다' in p.pg.inner_text('#repair-body')
        assert not p.errors,p.errors
    return 'ok'
if __name__=='__main__':print(run())
