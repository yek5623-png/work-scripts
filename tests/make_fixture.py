"""실제 데일리 JSON에서 이름·사번을 가짜로 바꾼 시험용 자료를 만듭니다.
사용: python3 make_fixture.py <실제 데일리 JSON 파일>  → fixtures/daily_sanitized.json
(실제 이름이 든 원본은 저장소에 올리지 않습니다.)"""
import json,re,sys,os
src=sys.argv[1]
j=open(src,encoding='utf-8').read();j=re.sub(r'^\s*\d+\t','',j,flags=re.M);d=json.loads(j)
for k in ('sharedInput','sharedRoster','sharedAppr','sharedItems','sharedItemsRaw'):d.pop(k,None)
b={x['address']:x['values'] for x in d['blocks']}
names=set();ids=set()
for r in b['E6:G140']:
    if r[0] not in ('','-'):names.add(str(r[0]))
for r in b['I6:K140']:
    if r[0] not in ('','-'):names.add(str(r[0]))
for r in b['C6:C140']:
    if r[0] not in ('','-'):ids.add(str(r[0]))
txt=json.dumps(d,ensure_ascii=False)
for i,n in enumerate(sorted(names,key=len,reverse=True)):
    txt=txt.replace(json.dumps(n,ensure_ascii=False)[1:-1],'직원%03d'%i)
for i,n in enumerate(sorted(ids,key=len,reverse=True)):
    txt=txt.replace(json.dumps(n,ensure_ascii=False)[1:-1],'ID%03d'%i)
SAFE={'희망','휴무','정상출근','연차','퇴사','난임휴가','보건휴가','출근','오후반차','반차','조기퇴근','조기 퇴근','시트 없음'}
extra=sorted(set(re.findall(r'(?<=")[가-힣]{2,4}(?: [A-Z])?(?=")',txt))-SAFE,key=len,reverse=True)
for i,n in enumerate(extra):txt=txt.replace('"'+n+'"','"기타%03d"'%i)
os.makedirs(os.path.join(os.path.dirname(__file__),'fixtures'),exist_ok=True)
out=os.path.join(os.path.dirname(__file__),'fixtures','daily_sanitized.json')
open(out,'w',encoding='utf-8').write(txt)
left=[n for n in list(names)+extra if len(n)>=2 and '"'+n+'"' in txt]
print('저장:',out,len(txt),'자 · 남은 실명',len(left),left[:5])
