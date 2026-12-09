"""시험 공통 도구. 시험은 파일을 직접 열지 않고 https://test.local 주소로 서비스해(브라우저 저장소가 동작하도록) 실행합니다."""
import base64,json,os,sys,datetime,re,hashlib
from playwright.sync_api import sync_playwright
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'..'))
TEMPLATES={'gj':os.path.join(ROOT,'긴급조치_투입률','템플릿','긴조웹_템플릿.txt'),'ia':os.path.join(ROOT,'인앱귀책_투입률','템플릿','인앱귀책웹_템플릿.txt')}
_bp=open(os.path.join(ROOT,'도구','build_인앱귀책.py'),encoding='utf-8').read()
CUR_VER=re.search(r"VERSION = '([^']+)'",_bp).group(1);CUR_LABEL=re.search(r"LABEL = '([^']+)'",_bp).group(1)  # 지금 버전(시험이 버전마다 안 고쳐지게)
FIX=os.path.join(os.path.dirname(__file__),'fixtures','daily_sanitized.json')
def run_repair(pg,sec=120):
    pg.evaluate("document.querySelector('#repair-box').open=true");pg.click('#repair-run')
    for _ in range(sec*2):
        if pg.evaluate("document.querySelector('#repair-note').textContent.startsWith('끝')"):return
        pg.wait_for_timeout(500)
    raise AssertionError('수리가 끝나지 않음')
def daily():return json.load(open(FIX,encoding='utf-8'))
def html(which='gj',extra=None):
    d=daily();d.update(extra or {})
    t=open(TEMPLATES[which],encoding='utf-8').read()
    b=base64.b64encode(json.dumps(d,ensure_ascii=False).encode()).decode()
    keys=['__GINJO_DAILY_BASE64__'] if which=='gj' else ['__INAPP_DAILY_BASE64__','__GWIJAEK_DAILY_BASE64__']
    for k in keys:
        assert k in t,k
        t=t.replace(k,b)
    t,n=re.subn(r"MASTER_H='[0-9a-f]{64}'","MASTER_H='"+hashlib.sha256(b'gj|test-master').hexdigest()+"'",t)
    assert n==1,'마스터 해시 자리'
    return t
FAKE_FOLDER="""()=>{window.__files=[];const mk=(n)=>({kind:'directory',name:n,queryPermission:async()=>'granted',requestPermission:async()=>'granted',getDirectoryHandle:async(x)=>mk(x),getFileHandle:async(nm)=>({createWritable:async()=>{let buf='';return {write:async(c)=>{buf+=c},close:async()=>{window.__files.push(nm+' '+buf)},abort:async()=>{}}}})});window.showDirectoryPicker=async()=>mk('root');}"""
class Page:
    def __init__(self,which='gj',extra=None,clock=True,kq_gap=300,seed=None):
        self.which=which;self.body=html(which,extra);self.errors=[];self.seed=seed or {};self.clock=clock;self.kq_gap=kq_gap
    def __enter__(self):
        self.pw=sync_playwright().start();self.br=self.pw.chromium.launch()
        ctx=self.br.new_context(viewport={'width':1500,'height':950});self.pg=ctx.new_page()
        self.pg.route('https://test.local/**',lambda r:r.fulfill(status=200,content_type='text/html; charset=utf-8',body=self.body))
        self.pg.on('pageerror',lambda x:self.errors.append(str(x)))
        self.pg.add_init_script('window.__kqGap=%d'%self.kq_gap)
        if self.clock:
            d=daily();cap=datetime.datetime.fromisoformat(d['capturedAt'].replace('Z','+00:00'))
            self.pg.clock.install(time=cap+datetime.timedelta(minutes=2))
        self.pg.goto('https://test.local/a.html')
        self.pg.evaluate("sessionStorage.setItem('ginjo-devun','1')")
        if self.seed:
            self.pg.evaluate("s=>{for(const [k,v] of Object.entries(s))localStorage.setItem(k,JSON.stringify(v));}",self.seed);self.pg.reload()
        self.pg.wait_for_timeout(1500)
        return self
    def __exit__(self,*a):
        self.br.close();self.pw.stop()
    def connect_folder(self):
        self.pg.evaluate(FAKE_FOLDER);self.pg.click('#shared-folder-btn',force=True);self.pg.wait_for_timeout(400)
    def files(self):return self.pg.evaluate('window.__files')
    def view(self,name):
        self.pg.evaluate("v=>document.querySelector('[data-view='+v+']').click()",name);self.pg.wait_for_timeout(400)
    def master(self,frame=None,mode='master'):
        """개발 화면에서 마스터 권한 켜기(시험용 비밀번호). v1.01: 비밀번호 뒤 고르는 창에서 mode('master'|'dev') 선택"""
        t=frame or self.pg
        t.evaluate("m=>{for(const c of 'MASTER')document.body.dispatchEvent(new KeyboardEvent('keydown',{code:'Key'+c,bubbles:true}));document.getElementById('master-input').value='test-master';document.getElementById('master-ok').click();const b=document.querySelector('#master-pick [data-m=\"'+m+'\"]');if(b)b.click();}",mode)
        self.pg.wait_for_timeout(400)
    def mode(self,m):
        """v1.01: 마스터 메뉴('master') / 개발 테스트 로그('dev') 전환"""
        self.pg.evaluate("m=>{const v=document.getElementById('dev-view'),b=document.getElementById('dev-mode-sw');if(b&&v.classList.contains('master')!==(m==='master'))b.click();}",m);self.pg.wait_for_timeout(200)
    def ls(self,key):return self.pg.evaluate("k=>JSON.parse(localStorage.getItem(k)||'null')",key)
