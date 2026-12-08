"""SOP 한 장 정리: 사진 등록 → 검색 → 누르면 사진, 같은 이름 다시 등록하면 교체."""
from lib import *
FS="""()=>{const files=new Map();const dir={kind:'directory',name:'SOP',async *entries(){for(const k of [...files.keys()])yield [k,{kind:'file'}]},getFileHandle:async n=>({getFile:async()=>files.get(n),createWritable:async()=>{let b;return {write:async c=>{b=c},close:async()=>{files.set(n,b)}}}}),removeEntry:async n=>{files.delete(n)}};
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
        pg.on('dialog',lambda d:d.accept());pg.click('[data-sopdel]');pg.wait_for_timeout(400)
        assert pg.evaluate('window.__sop.size')==0
    return 'ok'
if __name__=='__main__':print(run())
