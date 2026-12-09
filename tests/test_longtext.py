"""인수인계·IM 내용 칸: 길면 접어 보여 주고 클릭하면 펼침, 나가면 다시 접힘"""
from lib import *
LONG='긴 내용입니다 '*60
def run():
    with Page('gj') as p:
        pg=p.pg
        for view,add,fill in (('handover','#ho-add','#ho-body textarea'),('im','#im-add','#im-body textarea[data-f=t]')):
            p.view(view);pg.click(add);pg.wait_for_timeout(300)
            pg.fill(fill,LONG);pg.wait_for_timeout(200)
            h_open=pg.evaluate("(s)=>document.querySelector(s).offsetHeight",fill);assert h_open>90,(view,h_open)
            pg.click('h2:visible');pg.wait_for_timeout(300)
            h_clip=pg.evaluate("(s)=>document.querySelector(s).offsetHeight",fill)
            assert h_clip<=80 and pg.evaluate("(s)=>document.querySelector(s).classList.contains('ho-clip')",fill),(view,h_clip)
            pg.click(fill);pg.wait_for_timeout(300)
            assert pg.evaluate("(s)=>document.querySelector(s).offsetHeight",fill)>90,view
            short='짧음'
            pg.fill(fill,short);pg.click('h2:visible');pg.wait_for_timeout(300)
            assert not pg.evaluate("(s)=>document.querySelector(s).classList.contains('ho-clip')",fill),view
        assert not p.errors,p.errors
    return 'ok'
if __name__=='__main__':print(run())
