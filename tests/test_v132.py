"""v1.32 재직 리스트/월력 전환 버튼, 타팀 엑셀 고르기(마스터 아니어도), 팀장 스케줄 엑셀(월 탭), 업무 분배 보고 자동 (이름은 모두 가짜)"""
from lib import *
import os,tempfile,json,datetime
MO=PM=0
from xlsx_maker import make

def sched():
    global MO,PM
    c={'A1':'스케줄','A3':'이름'}
    for i,d in enumerate(range(4,10)):c['BCDEFG'[i]+'3']='%d월 %d일'%(MO,d)
    c.update({'A4':'가상갑(독산)','B4':'7','C4':'대휴','D4':'10.21','E4':'필휴','F4':'오전반차','G4':'9',
              'A5':'가상을 D(부산)','B5':'9','C5':'9','D5':'연차','E5':'12','F5':'12','G5':'12','A6':'','B6':'5','C6':'5'})
    return make([('%d월스케줄'%PM,{'A1':'x'}),('%d월스케줄'%MO,c),('Sheet1',{'A1':'y'})])

def run():
    with Page('gj') as p:
        pg=p.pg;p.view('roster')
        global MO,PM;MO=int(pg.evaluate("new Date(Date.now()+9*3600000).toISOString().slice(5,7)"));PM=MO-1 or 12
        assert pg.is_visible('#ro-mode') and pg.is_visible('#ro-x-xlsx') is False  # 접힌 상자 안
        pg.evaluate("document.getElementById('ro-x-box').open=true");assert pg.is_visible('#ro-x-xlsx'),'타팀 엑셀 고르기는 누구나'
        pg.evaluate("document.getElementById('sc-box').open=true")
        x=os.path.join(tempfile.mkdtemp(),'스케줄.xlsx');open(x,'wb').write(sched())
        pg.set_input_files('#sc-xlsx-in',x);pg.wait_for_timeout(1500)
        assert pg.input_value('#sc-sheet')=='%d월스케줄'%MO,pg.input_value('#sc-sheet')
        assert pg.is_visible('#sc-save'),pg.inner_text('#sc-note')
        assert '팀장 2명' in pg.inner_text('#sc-note'),pg.inner_text('#sc-note')
        pg.click('#sc-save');pg.wait_for_timeout(500)
        w=p.ls('ginjo-wls');assert len(w['ds'])==6 and [r[2] for r in w['rows']]==['가상갑','가상을'],w
        assert w['rows'][0][4]=='7|대휴|10.21|필휴|오전반차|9',w['rows'][0]
        # 전환: 처음엔 재직 리스트, 월력을 누르면 월력(팀장 스케줄)만
        assert pg.evaluate("document.getElementById('ro-view').classList.contains('m-list')")
        assert not pg.is_visible('#ro-staff')
        pg.click('#ro-mode [data-mode=cal]');pg.wait_for_timeout(300)
        assert pg.is_visible('#ro-wl') is False and pg.is_visible('#ro-sub')
        pg.click('#ro-sub [data-sub=sch]');pg.wait_for_timeout(300)
        assert pg.is_visible('#ro-staff') and '팀장 스케줄 · %d월'%MO in pg.inner_text('#ro-staff h3')
        assert '10.21' in pg.inner_text('#ro-staff') and not pg.is_visible('#ro-list')
        pg.click('#ro-mode [data-mode=list]');pg.wait_for_timeout(300)
        assert not pg.is_visible('#ro-staff') and pg.get_attribute('#ro-mode [data-mode=list]','aria-pressed')=='true'
        assert not p.errors,p.errors
    with Page('ia') as p:
        pg=p.pg;pg.wait_for_timeout(2500)
        pg.evaluate("document.querySelector('#side .grp[data-app=inapp] button[data-view=lchk]').click()");pg.wait_for_timeout(2500)
        f=next(f for f in pg.frames[1:] if f.locator('#wp-box').count() and f.locator('#lc-title').is_visible())
        d=f.input_value('#lc-date')
        # 근무 팀장: 스케줄 숫자가 근무 시간보다 우선, 필휴는 빠짐
        f.evaluate("d=>{localStorage.setItem('ginjo-ls',JSON.stringify({'가상주':['07-16',1],'가상야':['15-24',1],'가상휴':['09-18',1]}));localStorage.setItem('ginjo-wls',JSON.stringify({at:1,ds:[d],rows:[['','','가상주','팀장','9'],['','','가상휴','팀장','필휴'],['','','가상야','팀장','20.21']]}))}",d)
        # 업무 분배 보고: 지금 시각(정각) 줄
        slot=f.evaluate("()=>{const n=new Date(),h=n.getHours();return (h+(h*60+n.getMinutes()<330?24:0)-5)*2;}")
        f.evaluate("([d,i])=>{const c={};c['s'+i+'_0']=['가상갑',1];c['s'+i+'_2']=['가상갑',1];c['s'+i+'_1']=['가상을(정)',1];c['s'+i+'_4']=['공통',1];c['s'+i+'_6']=['공통',1];const v=JSON.parse(localStorage.getItem('ginjo-wp')||'{\"d\":{}}');v.d[d]=c;localStorage.setItem('ginjo-wp',JSON.stringify(v));}",[d,slot])
        f.click('[data-lc-move="1"]');f.click('[data-lc-move="-1"]');pg.wait_for_timeout(300)
        lead=f.inner_text('#wp-lead');assert '가상주(9-)' not in lead and '가상주(9시)' in lead and '가상휴' not in lead,lead
        assert '가상야(20-21)' in lead,lead
        hh=f.evaluate("()=>String(new Date().getHours()).padStart(2,'0')")
        assert f.inner_text('#wp-rep-h')=='['+hh+'시 업무분배]',f.inner_text('#wp-rep-h')
        rep=f.locator('#wp-rep li').all_inner_texts()
        assert rep==['가상갑 - 투입률 확인·보고 / 포상불, 음상불','가상을 - 보기뷰 모니터링','공통 업무 - 귀책 질의 / 이전사'],rep
        w=f.evaluate("()=>[getComputedStyle(document.querySelector('#wp-table td')).width,document.querySelector('#wp-table').offsetWidth]")
        assert float(w[0][:-2])>=110,w
        assert not p.errors,p.errors
    return 'ok'
if __name__=='__main__':print(run())
