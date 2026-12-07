#!/usr/bin/env python3
"""긴조 원본 템플릿에서 정의만 있고 어디서도 쓰이지 않는 함수를 찾습니다 (정리 후보 목록).
사용: python3 도구/미사용_함수_찾기.py   — 지우기 전에는 반드시 tests/run_all.py로 확인."""
import re,os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
t=open(os.path.join(ROOT,'긴급조치_투입률','템플릿','긴조웹_템플릿.txt'),encoding='utf-8').read()
defs=[(m.group(1),m.start()) for m in re.finditer(r'(?<![\w$.])(?:async\s+)?function\s+\*?([A-Za-z_$][\w$]*)\s*\(',t)]
out=[]
for name,pos in defs:
    n=len(re.findall(r'(?<![\w$])'+re.escape(name)+r'(?![\w$])',t))
    if n<=1:
        line=t.count('\n',0,pos)+1
        end=t.find('\n',pos)
        out.append((line,name,t[pos:end][:90]))
print('정의 %d개 중 사용처가 없는 함수 %d개'%(len(defs),len(out)))
for l,n,sig in out:print('%6d  %-28s %s'%(l,n,sig))
