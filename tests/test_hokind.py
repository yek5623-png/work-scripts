"""인수인계도 IM처럼 종류 파일(ho)로 공유: 줄이 많아도(7천자 넘어도) 전부 보내고, 받으면 반영"""
from lib import *
import json
NOW=1796600000000
def run():
    rows=[['h%d'%i,'2026-12-07','분류','','내용 '+'가'*400+str(i),'직원A','l1:O',0,NOW+i,0,NOW+i] for i in range(40)]
    with Page('gj',{'sharedItems':[{'k':'k_ho','p':json.dumps({'v':1,'at':NOW,'handover':rows[:3]},ensure_ascii=False)}]}) as p:
        pg=p.pg
        assert len(p.ls('ginjo-handover'))==3,len(p.ls('ginjo-handover'))
        pg.evaluate("localStorage.setItem('ginjo-handover',JSON.stringify(%s))"%json.dumps([{'i':r[0],'d':r[1],'c':r[2],'l':r[3],'t':r[4],'f':r[5],'k':{'l1':'O'},'h':0,'a':r[8],'x':0,'ct':r[10]} for r in rows]))
        p.connect_folder();pg.evaluate("window.__kqGap=300");p.view('handover');pg.click('#ho-final');pg.wait_for_timeout(6000)
        names=[f.split(' ')[0].split('__')[0] for f in p.files() if '__' in f.split(' ')[0]];assert 'ho' in names,names
        fs=[f for f in p.files() if str(f).split(' ')[0].startswith('ho__')];assert fs,p.files()
        assert str(fs[-1]).count('"h')>=40 or str(fs[-1]).count('h39')>=1,str(fs[-1])[:300]
        assert not p.errors,p.errors
    return 'ok'
if __name__=='__main__':print(run())
