"""SOP 한 장 정리: 사진 등록 → 검색 → 누르면 사진, 같은 이름 다시 등록하면 교체."""
from lib import *
FS="""()=>{const files=new Map();const dir={kind:'directory',name:'SOP',async *entries(){for(const k of [...files.keys()])yield [k,{kind:'file'}]},getFileHandle:async n=>({getFile:async()=>new Blob([files.get(n)]),createWritable:async()=>{let b;return {write:async c=>{b=c},close:async()=>{files.set(n,b)}}}}),removeEntry:async n=>{files.delete(n)}};
const root={kind:'directory',name:'root',queryPermission:async()=>'granted',requestPermission:async()=>'granted',getDirectoryHandle:async()=>dir};window.showDirectoryPicker=async()=>root;window.__sop=files;}"""
PNG={'name':'a.png','mimeType':'image/png','buffer':base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==')}
def run():
    with Page() as p:
        pg=p.pg;p.connect_folder() if False else None
        pg.evaluate(FS);pg.evaluate("document.getElementById('shared-folder-btn').click()");pg.wait_for_timeout(400)
        pg.click('#nav-sop button');pg.wait_for_timeout(300);pg.click('#sop-add-box summary')
        for i in range(2):
            pg.fill('#sop-name','논푸드');pg.set_input_files('#sop-file',PNG);pg.click('#sop-add');pg.wait_for_timeout(500)
        assert pg.evaluate('window.__sop.size')==1
        pg.fill('#sop-q','없는말');assert not pg.query_selector('[data-sop]')
        pg.fill('#sop-q','논푸');pg.click('[data-sop]');pg.wait_for_timeout(300)
        assert pg.evaluate("document.querySelector('#sop-show img').naturalWidth")==1 and not p.errors,p.errors
        assert pg.evaluate("(()=>{const a=document.querySelector('#sop-show img').getBoundingClientRect(),b=document.getElementById('sop-show').getBoundingClientRect();return a.width>b.width*0.9&&Math.abs((a.left-b.left)-(b.right-a.right))<3})()")
        pg.click('#sop-ed-open');pg.fill('#sop-ed-name','논푸드 새이름');pg.click('[data-sopsave]');pg.wait_for_timeout(600)
        assert pg.evaluate("[...window.__sop.keys()].map(k=>k.split('__')[0])")==['논푸드 새이름']
        assert pg.inner_text('#sop-show h3')=='논푸드 새이름'
        pg.clock.run_for(200000);assert '새로고침' not in pg.title() and pg.query_selector('#sop-show img') and not p.errors,p.errors
        pg.on('dialog',lambda d:d.accept());pg.click('[data-sopdel]');pg.wait_for_timeout(400)
        assert not pg.evaluate("[...window.__sop.keys()].filter(k=>!k.endsWith('.json'))")
    return 'ok'
if __name__=='__main__':print(run())
