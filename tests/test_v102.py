"""v1.02: 메뉴 구조 편집 창 디자인(이름 한 줄, 오른쪽 위 X), 마스터 메뉴 → 개발 테스트 로그로 돌아가기,
작업자 목록에서 '실장'·'선임' 삭제, 내 팀장 칸이 O인 인수인계는 그 팀장 화면에만 공지처럼, 열림 속도 초 표시"""
from lib import *
import time

def run():
    with Page('gj') as p:
        pg=p.pg
        # 작업자 목록: '실장'·'선임' 없음
        opts=pg.evaluate("[...document.querySelectorAll('#actor-sel option')].map(o=>o.value)")
        assert '실장' not in opts and '선임' not in opts,opts
        # 인수인계: 팀장 두 명 중 한 명만 O
        (a_id,a_nm),(b_id,b_nm)=('la','김진아'),('lb','홍예은')
        pg.evaluate("localStorage.setItem('ginjo-ho-leaders',JSON.stringify({at:1,list:[{id:'la',name:'김진아',del:false},{id:'lb',name:'홍예은',del:false}]}))")
        now=int(time.time()*1000)
        rows=[{'i':'r1','d':'2026-12-10','c':'현황','l':'','t':'OT 인원 다시 확인 부탁','f':'','k':{a_id:'O',b_id:'확인'},'h':0,'a':now,'x':0,'ct':now},
              {'i':'r2','d':'2026-12-10','c':'교육','l':'','t':'신규 교육 자료','f':'','k':{a_id:'확인'},'h':0,'a':now,'x':0,'ct':now-1}]
        pg.evaluate("([r,me])=>{localStorage.setItem('ginjo-handover',JSON.stringify(r));localStorage.setItem('ginjo-me',me);}",[rows,a_nm])
        pg.reload();pg.wait_for_timeout(2500)
        t=pg.inner_text('#nt-bar');assert '인수인계' in t and '1건' in t and 'OT 인원' in t,t
        # 다른 팀장(O 없음)에게는 안 보임
        pg.evaluate("me=>localStorage.setItem('ginjo-me',me)",b_nm);pg.reload();pg.wait_for_timeout(2500)
        assert '인수인계' not in pg.inner_text('#nt-bar'),pg.inner_text('#nt-bar')
        pg.evaluate("me=>localStorage.setItem('ginjo-me',me)",a_nm);pg.reload();pg.wait_for_timeout(2500)
        pg.click('#nt-bar [data-ho-go]');pg.wait_for_timeout(400)
        assert pg.is_visible('#ho-view'),'인수인계 화면으로 이동'
        # 확인으로 바꾸면 바로 사라짐
        pg.select_option('#ho-body tr[data-id=r1] select.ho-sel[data-k="%s"]'%a_id,'확인');pg.wait_for_timeout(300)
        assert '인수인계' not in pg.inner_text('#nt-bar'),pg.inner_text('#nt-bar')
        # 마스터 메뉴 → 돌아가기
        p.view('dev');p.master()
        assert pg.evaluate("document.getElementById('dev-view').classList.contains('master')")
        assert '돌아가기' in pg.inner_text('#dev-mode-sw'),pg.inner_text('#dev-mode-sw')
        pg.click('#dev-mode-sw');pg.wait_for_timeout(300)
        assert not pg.evaluate("document.getElementById('dev-view').classList.contains('master')")
        assert pg.inner_text('#dev-view h2')=='개발 테스트 로그'
        p.mode('master');assert pg.evaluate("document.getElementById('dev-view').classList.contains('master')")
        # 메뉴 구조 편집 창: 이름이 한 줄, 오른쪽 위 X
        p.mode('master');pg.click('[data-dv=nav-struct-box]');pg.wait_for_timeout(200);pg.click('#nav-struct-edit');pg.wait_for_timeout(300)
        hs=pg.evaluate("[...document.querySelectorAll('#nav-struct-list .nse-name')].map(s=>s.getBoundingClientRect().height)")
        assert hs and max(hs)<30,hs
        x=pg.evaluate("(()=>{const d=document.getElementById('nav-struct-dlg').getBoundingClientRect(),b=document.getElementById('nav-struct-x').getBoundingClientRect();return [b.right>d.right-60,b.top<d.top+60]})()")
        assert all(x),x
        assert pg.evaluate("document.querySelector('#nav-struct-list select[data-item-move]').options[0].textContent")=='옮기기…'
        pg.click('#nav-struct-x');pg.wait_for_timeout(200)
        assert not pg.evaluate("document.getElementById('nav-struct-dlg').open")
        # 열림 속도: 초로 표시
        p.mode('master');pg.click('[data-dv=size-box]');pg.wait_for_timeout(300)
        t=pg.inner_text('#size-body');assert '초' in t and 'ms' in t,t
        assert not p.errors,p.errors
    return 'ok'
if __name__=='__main__':print(run())
