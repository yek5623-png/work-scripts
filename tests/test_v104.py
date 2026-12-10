"""v1.04: 시프트별 인원 점검 — 반차는 원래 시프트에서 빼고 '-' 줄(실제 근무한 절반)로 셈 (데일리 엑셀 BA와 같은 방식)"""
from lib import *

def blocks():
    d=daily()
    B={b['address'].split(':')[0]:b for b in d['blocks']}
    size=len(B['C6']['values'])
    for key,width in (('C6',1),('E6',3),('I6',3),('L6',2),('R6',1)):
        B[key]['values']=[['']*width for _ in range(size)]
    def row(i,cid,name,shift,j,lm=('',''),r=''):
        B['C6']['values'][i]=[cid];B['E6']['values'][i]=[name,'',shift];B['I6']['values'][i]=['팀장' if cid!='-' else '-',j,'']
        B['L6']['values'][i]=list(lm);B['R6']['values'][i]=[r]
    A,H1,H2='NE1100-1530(105)','NE1100-1300(105)','NE1300-1500(105)'
    row(0,'K1001','가',A,'4')
    row(1,'K1002','나',A,'반차2')
    row(2,'K1003','다',A,'휴무')
    row(3,'-','-',H1,'1');row(4,'-','-',H2,'-')
    # 근무 4인데 시프트 전체를 L·M으로 빼고 연차 → 원래 시프트에서 세지 않음
    row(6,'K1004','라','NE0500-1400(209)','8')
    row(7,'K1005','마','NE0500-1400(209)','8',('05:00','14:00'),'연차')
    tab=[['11:00','15:30',A,'',1],['11:00','13:00',H1,'',1],['13:00','15:00',H2,'',0],['05:00','14:00','NE0500-1400(209)','',1]]
    d['blocks'].append({'address':'AW35:BA119','values':tab})
    return d['blocks']

def run():
    with Page('gj',{'blocks':blocks()}) as p:
        p.pg.wait_for_timeout(1500)
        rows=p.pg.evaluate("[...document.querySelectorAll('#sft-body table tbody tr')].map(tr=>[...tr.cells].map(c=>c.textContent.trim()))")
        got={r[0].replace('지금 근무','').strip():r for r in rows}
        for shift,n in (('NE1100-1530(105)','1명'),('NE1100-1300(105)','1명'),('NE0500-1400(209)','1명')):
            r=got[shift];assert r[2]==n and r[3].startswith(n) and r[4]=='일치',(shift,r)
        assert '반차 1' in got['NE1100-1530(105)'][3],got
        assert 'NE1300-1500(105)' not in got,got
        assert not p.errors,p.errors
    return 'ok'
if __name__=='__main__':print(run())
