"""v1.32 재직 리스트/월력 전환 버튼, 타팀 엑셀 고르기(마스터 아니어도), 팀장 스케줄 엑셀(월 탭), 업무 분배 보고 자동 (이름은 모두 가짜)"""
from lib import *
import os,tempfile,json,datetime,re,glob
MO=PM=0
from xlsx_maker import make

D=1;V1=[];
def sched():
    global V1
    s0=max(1,D-5);days=list(range(s0,s0+7));ix=D-s0
    v1=['대휴','10.21','필휴','오전반차','대휴','필휴','대휴'];v1[ix]='7';v1[ix-1]='7';v1[0 if ix>1 else 6]='10.21'
    v2=['9','12','연차','12','9','12','9'];v2[ix]='9';v2[ix-1]='9'
    V1=v1
    c={'A1':'스케줄','A3':'이름'}
    for i,d in enumerate(days):c['BCDEFGH'[i]+'3']='%d월 %d일'%(MO,d);c['BCDEFGH'[i]+'4']=v1[i];c['BCDEFGH'[i]+'5']=v2[i]
    c.update({'A4':'가상갑(독산)','A5':'가상을 D(부산)','A6':'가상병(부산)'})
    for i in range(7):c['BCDEFGH'[i]+'6']='10.21'
    return make([('%d월스케줄'%PM,{'A1':'x'}),('%d월스케줄'%MO,c),('Sheet1',{'A1':'y'})])

def run():
    with Page('gj') as p:
        pg=p.pg;p.view('roster')
        global MO,PM,D;D=int(pg.evaluate("new Date(Date.now()+9*3600000).toISOString().slice(8,10)"));MO=int(pg.evaluate("new Date(Date.now()+9*3600000).toISOString().slice(5,7)"));PM=MO-1 or 12
        assert pg.is_visible('#ro-mode') and pg.is_visible('#ro-x-xlsx') is False  # 접힌 상자 안
        pg.evaluate("document.getElementById('ro-x-box').open=true");assert pg.is_visible('#ro-x-xlsx'),'타팀 엑셀 고르기는 누구나'
        pg.evaluate("document.getElementById('sc-box').open=true")
        x=os.path.join(tempfile.mkdtemp(),'스케줄.xlsx');open(x,'wb').write(sched())
        pg.set_input_files('#sc-xlsx-in',x);pg.wait_for_timeout(1500)
        assert pg.input_value('#sc-sheet')=='%d월스케줄'%MO,pg.input_value('#sc-sheet')
        assert pg.is_visible('#sc-save'),pg.inner_text('#sc-note')
        assert '팀장 3명' in pg.inner_text('#sc-note'),pg.inner_text('#sc-note')
        pg.click('#sc-save');pg.wait_for_timeout(500)
        w=p.ls('ginjo-wls');assert len(w['ds'])==7 and [r[2] for r in w['rows']]==['가상갑','가상을 D','가상병'],w
        assert w['rows'][0][4]=='|'.join(V1),w['rows'][0]
        # 전환: 처음엔 재직 리스트, 월력을 누르면 월력(팀장 스케줄)만
        assert pg.evaluate("document.getElementById('ro-view').classList.contains('m-list')")
        assert not pg.is_visible('#ro-staff')
        pg.click('#ro-mode [data-mode=cal]');pg.wait_for_timeout(300)
        assert pg.is_visible('#ro-wl') is False
        pg.click('#ro-mode [data-mode=sch]');pg.wait_for_timeout(300)
        cols=pg.inner_text('#sc-cols')
        assert '7~16' in cols and '9~18' in cols and '10~14' in cols and '21~1' in cols,cols  # 10.21 = 4시간씩 두 번
        assert pg.is_visible('#ro-staff') and '팀장 스케줄 · %d월'%MO in pg.inner_text('#ro-staff h3')
        assert '10·21' in pg.inner_text('#ro-staff') and not pg.is_visible('#ro-list')
        assert pg.locator('#sc-bars .sb-row').count()==3 and pg.locator('#sc-bars .sb-b').count()==4,'막대: 3명, 김보형형은 두 토막'
        ax=pg.locator('#sc-bars .sb-ax span').all_inner_texts();assert ax[:3]==['7','8','9'] and '0' in ax,ax  # 1시간 단위
        pg.evaluate("n=>localStorage.setItem('ginjo-me',n)",re.search(r"HO_LEAD=\['([^']+)'",open(glob.glob(os.path.join(os.path.dirname(__file__),'..','*','템플릿','긴조웹_템플릿.txt'))[0],encoding='utf-8').read()).group(1))
        pg.click('#ro-mode [data-mode=cal]');pg.click('#ro-mode [data-mode=sch]');pg.evaluate("document.getElementById('sc-team').open=true")
        pg.select_option('[data-sct="가상갑"]','b');pg.wait_for_timeout(300)
        pg.select_option('[data-sct="가상을 D"]','g');pg.select_option('[data-sct="가상병"]','x');pg.wait_for_timeout(300)
        heads=pg.locator('#sc-cols .sc-col h4').all_inner_texts();assert heads[0].startswith('긴급조치 팀장 1명') and heads[1].startswith('인앱 전담 팀장 1명'),heads
        assert pg.locator('#sc-bars .sb-row').count()==2 and '가상병' not in pg.inner_text('#ro-staff'),'제외는 빠짐'
        txt=pg.inner_text('#sc-open-text')
        assert re.fullmatch(r'\[\d+/\d+\] \(9-18\)가상을 D, \(7-16\)가상갑',txt),txt  # 긴급조치 → 인앱, (시작-끝)이름
        pg.evaluate("navigator.clipboard.writeText=async t=>{window.__cp=t}");pg.click('#sc-copy');assert pg.evaluate('window.__cp')==txt
        order=pg.locator('#sc-bars .sb-n').all_inner_texts();assert order==['가상을 D','가상갑'],order  # 긴급조치가 먼저
        pg.click('#ro-mode [data-mode=list]');pg.wait_for_timeout(300)
        assert not pg.is_visible('#ro-staff') and pg.get_attribute('#ro-mode [data-mode=list]','aria-pressed')=='true'
        assert not p.errors,p.errors
    with Page('ia') as p:
        pg=p.pg;pg.wait_for_timeout(2500)
        pg.evaluate("document.querySelector('#side .grp[data-app=inapp] button[data-view=lchk]').click()");pg.wait_for_timeout(2500)
        f=next(f for f in pg.frames[1:] if f.locator('#wp-box').count() and f.locator('#lc-title').is_visible())
        d=f.input_value('#lc-date')
        # 업무 분배 보고: 지금 시각(정각) 줄
        slot=f.evaluate("()=>{const n=new Date(),h=n.getHours();return (h+(h*60+n.getMinutes()<330?24:0)-5)*2;}")
        f.evaluate("([d,i])=>{const c={};c['s'+i+'_0']=['가상갑',1];c['s'+i+'_2']=['가상갑',1];c['s'+i+'_1']=['가상을(정)',1];c['s'+i+'_4']=['공통',1];c['s'+i+'_6']=['공통',1];const v=JSON.parse(localStorage.getItem('ginjo-wp')||'{\"d\":{}}');v.d[d]=c;localStorage.setItem('ginjo-wp',JSON.stringify(v));}",[d,slot])
        f.click('[data-lc-move="1"]');f.click('[data-lc-move="-1"]');pg.wait_for_timeout(300)
        hh=f.evaluate("()=>String(new Date().getHours()).padStart(2,'0')")
        assert f.inner_text('#wp-rep-h')=='['+hh+'시 업무분배]',f.inner_text('#wp-rep-h')
        rep=f.locator('#wp-rep li').all_inner_texts()
        assert rep==['가상갑 - 투입률 확인·보고 / 포상불, 음상불','가상을 - 보기뷰 모니터링','공통 업무 - 귀책 질의 / 이전사'],rep
        w=f.evaluate("()=>[getComputedStyle(document.querySelector('#wp-table td')).width,document.querySelector('#wp-table').offsetWidth]")
        assert float(w[0][:-2])>=110,w
        assert not p.errors,p.errors
    return run_link()
if __name__=='__main__':print(run())

def run_link():
    """v1.37 동기화된 엑셀 파일 연결 → 읽기 (브라우저 안 임시 파일 핸들로 흉내)"""
    import base64
    with Page('gj') as p:
        pg=p.pg;p.view('roster')
        global MO,PM,D;D=int(pg.evaluate("new Date(Date.now()+9*3600000).toISOString().slice(8,10)"));MO=int(pg.evaluate("new Date(Date.now()+9*3600000).toISOString().slice(5,7)"));PM=MO-1 or 12
        b64=base64.b64encode(sched()).decode()
        pg.evaluate("document.getElementById('sc-box').open=true")
        pg.evaluate("""async b=>{const d=await navigator.storage.getDirectory(),fh=await d.getFileHandle('스케줄.xlsx',{create:true}),w=await fh.createWritable();await w.write(Uint8Array.from(atob(b),c=>c.charCodeAt(0)));await w.close();window.showOpenFilePicker=async()=>[fh];}""",b64)
        assert pg.is_visible('#sc-link') and not pg.is_visible('#sc-now')
        pg.click('#sc-link');pg.wait_for_timeout(2500)
        w=p.ls('ginjo-wls');assert [r[2] for r in w['rows']]==['가상갑','가상을 D','가상병'],(w,pg.inner_text('#sc-link-state'))
        assert '연결됨: 스케줄.xlsx' in pg.inner_text('#sc-link-state') and pg.is_visible('#sc-now') and not pg.is_visible('#sc-link')
        pg.evaluate("localStorage.removeItem('ginjo-wls')");pg.click('#sc-now');pg.wait_for_timeout(2000)
        assert len(p.ls('ginjo-wls')['rows'])==3,'지금 읽기'
        pg.click('#sc-unlink');pg.wait_for_timeout(500);assert pg.is_visible('#sc-link')
        assert not p.errors,p.errors
    return 'ok'
