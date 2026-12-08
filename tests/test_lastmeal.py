"""식사는 25~26시가 마지막: 규칙표로 못 채운 사람·규칙표에 늦은 시간이 있어도 26시 이후로 보내지 않음."""
import re,subprocess,lib,os
def run():
    t=open(os.path.join(os.path.dirname(__file__),'..','긴급조치_투입률/템플릿/긴조웹_템플릿.txt'),encoding='utf-8').read().replace('\r\n','\n')
    fn=re.search(r'const LAST_MEAL_START.*?\n}\n',t,re.S).group(0)
    js=fn+"""
const isNameAlreadyInOutputMap=(m,n)=>[...m.values()].some(a=>a.includes(n));
const rows=new Map();for(let h=5;h<=28;h++)rows.set(h,5+h);
const staffs=[],out=new Map();
for(let i=0;i<12;i++)staffs.push({name:'n'+i,startHour:20,mealEndHour:29,mealJudgeWorkHours:8,mealAssigned:false});
assignRemainingMeals(staffs,rows,out);
console.log(Math.max(...staffs.map(s=>s.mealStartHour)),staffs.every(s=>s.mealAssigned));
"""
    r=subprocess.run(['node','-e',js],capture_output=True,text=True)
    assert r.stdout.split()==['25','true'],(r.stdout,r.stderr)
    return 'ok'
if __name__=='__main__':print(run())
