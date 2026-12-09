"""폴더 권한이 풀려 있으면 화면을 열 때 안내 막대가 뜨고, 아무 곳이나 누르면 허용 요청 → 복구"""
from lib import *
FAKE="""()=>{window.__perm='granted';window.__asked=0;window.__files=[];const mk=(n)=>({kind:'directory',name:n,queryPermission:async()=>window.__perm,requestPermission:async()=>{window.__asked++;window.__perm='granted';return 'granted'},getDirectoryHandle:async(x)=>mk(x),getFileHandle:async(nm)=>({createWritable:async()=>{let b='';return {write:async(c)=>{b+=c},close:async()=>{window.__files.push(nm+' '+b)},abort:async()=>{}}}})});window.showDirectoryPicker=async()=>mk('root');}"""
def run():
    with Page('gj') as p:
        pg=p.pg
        assert not pg.is_visible('#pg-bar')
        pg.evaluate(FAKE);pg.click('#shared-folder-btn',force=True);pg.wait_for_timeout(500)
        assert not pg.is_visible('#pg-bar')
        pg.evaluate("window.__perm='prompt'");pg.evaluate("document.dispatchEvent(new Event('visibilitychange'))");pg.wait_for_timeout(1500)
        assert pg.is_visible('#pg-bar'),'안내 막대가 떠야 함'
        assert pg.evaluate("window.__asked")==0
        pg.mouse.click(300,300);pg.wait_for_timeout(800)
        assert pg.evaluate("window.__asked")==1 and not pg.is_visible('#pg-bar') and not p.errors,(pg.evaluate("window.__asked"),p.errors)
    return 'ok'
if __name__=='__main__':print(run())
