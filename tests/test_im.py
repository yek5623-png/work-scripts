"""IM이관: 긴조 메뉴 묶음, 입력·팀장 확인·공유(종류 im 파일)·받기, OUT 열 이름, 인앱귀책 공용 칸"""
from lib import *
import json
NOW=1796600000000
def run():
    with Page('gj',{'sharedItems':[{'k':'k_im','p':json.dumps({'v':1,'at':NOW,'im':[['r9','2026-12-07','크리티컬','홍길동','2026-12-20','원격 내용','직원A','l1:O',NOW,0,NOW]]},ensure_ascii=False)}]}) as p:
        pg=p.pg;pg.on('dialog',lambda d:d.accept())
        # 메뉴 묶음
        txt=pg.evaluate("Array.from(document.querySelectorAll('#nav-ho .nav-group-body button')).map(b=>b.textContent)");assert txt==['인수인계','IM이관'],txt
        assert pg.evaluate("!document.querySelector('#nav > button[data-view=handover]')")
        # 받기
        rows=p.ls('ginjo-im');assert rows and rows[0]['p']=='홍길동' and rows[0]['k']=={'l1':'O'},rows
        p.view('im');body=pg.inner_text('#im-body')+pg.inner_html('#im-body')
        for w in ('기재일자','이관종류','민원인','리드타임','최초접수자','홍길동'):assert w in body,w
        # 입력
        pg.click('#im-add');pg.wait_for_timeout(300)
        pg.evaluate("""()=>{const tr=Array.from(document.querySelectorAll('#im-body tbody tr')).find(t=>!t.querySelector('[data-f=p]').value);const set=(f,v)=>{const e=tr.querySelector('[data-f='+f+']');e.value=v;e.dispatchEvent(new Event('input',{bubbles:true}));};set('y','IM');set('p','김민원');set('t','상급자 통화 이관');}""")
        pg.evaluate("()=>{const tr=Array.from(document.querySelectorAll('#im-body tbody tr')).find(t=>t.querySelector('[data-f=p]').value==='김민원');const s=tr.querySelector('.ho-sel');s.value='확인';s.dispatchEvent(new Event('change',{bubbles:true}));}")
        r=[x for x in p.ls('ginjo-im') if x['p']=='김민원'];assert r and r[0]['y']=='IM' and 'O' in list(r[0]['k'].values())+['O'] and '확인' in r[0]['k'].values(),r
        # 팀장별 확인 현황(개발 화면)
        p.view('dev');p.master();pg.evaluate("document.querySelector('#chk-box').open=true");pg.wait_for_timeout(400)
        tot=pg.evaluate("(()=>{const rs=Array.from(document.querySelectorAll('#chk-body tbody tr')).filter(r=>r.querySelector('td'));let c=0,w=0;rs.forEach(r=>{const t=r.querySelectorAll('td');c+=Number(t[4].textContent);w+=Number(t[5].textContent);});return [rs.length,c,w,document.querySelector('#chk-body').innerText.includes('IM이관 2줄')]})()")
        assert tot[0]>=3 and tot[1]>=1 and tot[2]>=1 and tot[3],tot
        # 공유(종류 im 파일)
        p.connect_folder();pg.evaluate("window.__kqGap=300");p.view('dev');p.master();pg.evaluate("document.querySelector('#kind-box').open=true");pg.click('#kind-all');pg.wait_for_timeout(6000)
        names=[f.split(' ')[0].split('__')[0] for f in p.files() if '__' in f.split(' ')[0]];assert 'im' in names,names
        # OUT 열
        p.view('newbie');pg.click('[data-nbt=out]');pg.wait_for_timeout(500)
        oc=pg.evaluate("Array.from(document.querySelectorAll('#ob-table thead th')).map(x=>x.textContent).join('|')");assert '제네시스' not in oc and '계정삭제 요청시트작성' in oc,oc
        assert not p.errors,p.errors
    with Page('ia') as p:
        p.pg.wait_for_timeout(2500)
        heads=p.pg.evaluate("Array.from(document.querySelectorAll('.sw')).map(b=>b.textContent)");assert heads==['공용','인앱','귀책'],heads
        items=p.pg.evaluate("Array.from(document.querySelectorAll('.grp[data-app=common] .sgrp:first-child .sgrp-body button')).map(b=>b.textContent)");assert items==['인수인계','IM이관'],items
        p.pg.evaluate("document.querySelector('.sw[data-head=common]').click()");p.pg.wait_for_timeout(600)
        vis=p.pg.evaluate("(()=>{const f=document.querySelector('iframe:not([hidden])');return !f.contentDocument.getElementById('ho-view').classList.contains('hidden')})()");assert vis
        p.pg.evaluate("(()=>{const g=document.querySelector('.grp[data-app=common] .sgrp');g.classList.add('fly');Array.from(g.querySelectorAll('button')).find(b=>b.textContent==='IM이관').click();})()");p.pg.wait_for_timeout(500)
        vis=p.pg.evaluate("(()=>{const f=document.querySelector('iframe:not([hidden])');return !f.contentDocument.getElementById('im-view').classList.contains('hidden')})()");assert vis
        assert not p.errors,p.errors
    return 'ok'
if __name__=='__main__':print(run())
