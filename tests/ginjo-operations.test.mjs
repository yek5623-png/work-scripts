import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import test from 'node:test';
import {createContext, runInContext, Script} from 'node:vm';

const template=readFileSync(new URL('../긴급조치_투입률/템플릿/긴조웹_템플릿.txt',import.meta.url),'utf8');
function slice(start,end) {
 const from=template.indexOf(start),to=template.indexOf(end,from+start.length);
 assert(from>=0&&to>from,'template functions reorganized; update fixture boundaries');
 return template.slice(from,to);
}
test('긴급조치 인라인 JS 구문',()=>{
 const scripts=[...template.matchAll(/<script\b[^>]*>([\s\S]*?)<\/script>/g)];
 assert(scripts.length>1);
 for(const [,source] of scripts) new Script(source);
 assert.equal((template.match(/__GINJO_DAILY_BASE64__/g)||[]).length,1);
});
test('원본별 기준·게시·계산 시각 및 마지막 자료',()=>{
 const c=createContext({});
 runInContext(slice('function freshnessTime(', 'function renderSourceFreshness('),c);
 const now=Date.parse('2026-12-06T05:20:00+09:00');
 assert.equal(c.freshnessTime(now),now);
 for(const x of ['2026-12-06','bad',0]) assert.equal(c.freshnessTime(x),null);
 const m={statusMode:'shared',shared:c.freshnessRecord({savedAt:now-1000},'2026-12-06T05:20:00+09:00'),roster:null,approval:c.freshnessRecord({at:now-2000},null),poll:'새로 읽지 못함'};
 const rows=Object.fromEntries(c.freshnessRows({daily:{capturedAt:'2026-12-06T05:00:00+09:00'},result:{at:'2026-12-06T05:15:00+09:00'}},m,now));
 assert.match(rows.데일리,/10분 초과/); assert.match(rows['상태 원문'],/공유 원문 기준/);
 assert.match(rows['공유 입력'],/공유 항목 반영.*저장 기준/);
 assert.match(rows['재직 리스트'],/공개된 자료 없음/); assert.match(rows.품의상신,/게시 시각 없음.*저장 기준/);
 assert.match(rows['자동 확인'],/기존에 읽은 자료/);
 assert.equal(Object.fromEntries(c.freshnessRows({demo:true},m,now)).데일리,'샘플');
});
test('새 로그 종류와 구버전 오류·공유 로그 유지',()=>{
 const c=createContext({});
 runInContext(slice('function devLogKind(', 'function devLogAdd('),c);
 assert.deepEqual(['normal','daily','warning','share','error',null].map(c.devLogLabel),['정상','주의','주의','공유 실패','오류','오류']);
 const db={clr:0,list:[]};
 Object.assign(c,{devLoad:()=>db,devSave:()=>{},state:{view:'people'},DEV_LIMIT:300});
 runInContext(slice('function mergeDevLog(', 'function devFmt('),c);
 c.mergeDevLog({devLog:{clr:0,rows:['error','share','normal','warning'].map((k,i)=>[String(i),i+1,'',k,'','',''])}});
 assert.deepEqual(Array.from(db.list,x=>x.k),['warning','normal','share','error']);
 assert.match(template,/devLogAdd\('normal',message\)/);
 assert.match(template,/if\(kind!=='share'&&kind!=='normal'\)/);
});
function client() {
 let roster={at:0,rows:[]},approval={rows:[]};
 const c=createContext({document:{activeElement:null},state:{view:'people'},roLoad:()=>roster,roSave:x=>{roster=x;},apLoad:()=>approval,apSave:x=>{approval=x;},apKey:r=>r.slice(0,3).join('|'),apToday:()=> '2026-12-05',apShift:()=> '2025-10-31'});
 runInContext(slice('function mergeRoster(', 'async function roShare(')+slice('function mergeAppr(', 'function apRender('),c);
 return {writeRoster:x=>c.mergeRoster({roster:x}),writeApproval:x=>c.mergeAppr({appr:x}),roster:()=>roster,approval:()=>approval};
}
test('동시 저장 모형: 재직 스냅샷과 품의 행별 병합의 차이',()=>{
 const a=client(),b=client(),fresh=client();
 const row=(id,shift)=>[id,'','','',shift,'','','',''];
 const r1={at:10,rows:[row('fake-a','A'),row('fake-b','base')]},r2={at:11,rows:[row('fake-a','base'),row('fake-b','B')]};
 a.writeRoster(r1);a.writeRoster(r2);b.writeRoster(r2);b.writeRoster(r1);
 assert.deepEqual(Array.from(a.roster().rows,x=>x.s),['base','B']);
 assert.deepEqual(Array.from(b.roster().rows,x=>x.s),['base','B']);
 const app=(id,ts)=>['2026-12-05',id,'반차',1,'',ts,'',0];
 const a1={rows:[app('fake-a',10)]},a2={rows:[app('fake-b',11)]};
 a.writeApproval(a1);a.writeApproval(a2);b.writeApproval(a2);b.writeApproval(a1);
 assert.equal(a.approval().rows.length,2);assert.equal(b.approval().rows.length,2);
 // A fresh client cannot infer an unseen row if the flow serves only one snapshot.
 fresh.writeApproval(a2);assert.equal(fresh.approval().rows.length,1);
});

test('내 팀 미처리 표시: 다른 팀은 제외하고 기존 확인 상태가 반영됨',()=>{
 const c=createContext({});
 runInContext(slice('function workAckAt(', 'function renderOwnWork('),c);
 const team={l:'팀A',edu:['가상 항목'],nb:[{days:2}]};
 const notices=[{ack:{팀B:123}},{ack:{팀A:456}},{ack:{팀A:0}},{ack:{},del:1}];
 const before=c.workItemsForTeam(team,{days:3},notices);
 assert.deepEqual(Array.from(before,x=>x.kind+':'+x.count),['elist:1','newbie:1','notice:2']);
 assert.equal(c.workItemsForTeam({l:'팀A',edu:[],nb:[]},null,[{ack:{팀A:1}}]).length,0);
 assert.equal(c.workItemsForTeam({l:'팀 미확인'},null,[]).length,0);
});
test('선임 집계: 시간 경계, 자료 범위, 이름 없이 반환',()=>{
 const c=createContext({});
 runInContext(slice('function workAckAt(', 'function renderOwnWork('),c);
 const teams=[{l:'팀A',edu:['가상 값을 내보내면 안 됨'],nb:[{days:5,n:'가상 비공개'}]},{l:'팀B',edu:[],nb:[]},{l:'배정없음',edu:[],nb:[]}];
 const notices=[{ack:{팀A:100,팀B:199},t:'가상 제목'},{ack:{팀A:200}},{ack:{팀A:150},del:1}];
 const rows=c.workTeamOverview(teams,{days:4},notices,100,200);
 assert.deepEqual(JSON.parse(JSON.stringify(rows)),[{label:'팀 1',open:2,oldest:5,closed:1},{label:'팀 2',open:1,oldest:null,closed:1}]);
 assert.doesNotMatch(JSON.stringify(rows),/팀A|팀B|가상/);
 assert.equal(c.workTeamOverview(teams,null,notices,200,100)[0].closed,null);
});
