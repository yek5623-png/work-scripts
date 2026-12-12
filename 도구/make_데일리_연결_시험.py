"""템플릿의 xlsx 읽기 코드를 그대로 떼어 와서 단독 시험 페이지(도구/데일리_연결_시험.html)를 만듭니다. 파일은 어디에도 올리지 않습니다."""
import io,re,glob,os
root=os.path.join(os.path.dirname(__file__),'..')
t=io.open(glob.glob(os.path.join(root,'*','템플릿','긴조웹_템플릿.txt'))[0],encoding='utf-8').read().replace('\r\n','\n')
a=t.index('const XLSX_LIM=');b=t.index('async function xlsxRoster')
core=t[a:b]
page='''<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><title>데일리 엑셀 연결 시험</title>
<style>body{font:14px/1.6 sans-serif;margin:20px;max-width:1100px}button{padding:8px 14px;margin:0 6px 6px 0}table{border-collapse:collapse;font-size:12px}td,th{border:1px solid #bbb;padding:2px 6px;white-space:nowrap}#st{margin:10px 0;padding:8px;background:#eef}#log td{font-size:12px}.ok{color:#0a6}.bad{color:#c22}</style></head><body>
<h2>데일리 엑셀 연결 시험</h2>
<p>① 아래 버튼으로 OneDrive에 동기화된 데일리 엑셀을 고르세요. ② 읽는 데 몇 초 걸리는지, 탭과 앞쪽 내용이 제대로 보이는지 보세요. ③ 켜 둔 채로 원본을 고치면 1분마다 자동으로 다시 읽어 변경 시각이 바뀌는지 기록합니다. 파일은 어디에도 올리지 않고 이 창 안에서만 읽습니다.</p>
<button id="pick">엑셀 파일 고르기</button><button id="again" disabled>지금 다시 읽기</button><label><input type="checkbox" id="auto" checked> 1분마다 자동 확인</label>
<div id="st">아직 파일을 고르지 않았습니다.</div>
<label>탭 <select id="sh"></select></label>
<div id="prev" style="margin:10px 0;overflow:auto;max-height:340px"></div>
<h3>읽기 기록</h3><table id="log"><thead><tr><th>시각</th><th>파일 수정 시각</th><th>크기</th><th>읽는 데 걸린 시간</th><th>탭 수</th><th>결과</th></tr></thead><tbody></tbody></table>
<script>
'''+core+'''
var H=null,sheetName=null,lastMod=0;
function $(i){return document.getElementById(i);}
function hm(t){var d=new Date(t);return d.toLocaleTimeString('ko-KR',{hour12:false});}
function logRow(c){var tr=document.createElement('tr');c.forEach(function(x,i){var td=document.createElement('td');td.textContent=x;if(i===5)td.className=/^읽음/.test(x)?'ok':'bad';tr.appendChild(td);});$('log').tBodies[0].insertBefore(tr,$('log').tBodies[0].firstChild);}
async function readNow(why){
 if(!H)return;var t0=performance.now(),f;
 try{var perm=await H.queryPermission({mode:'read'});if(perm!=='granted'&&why==='click')perm=await H.requestPermission({mode:'read'});
  if(perm!=='granted'){$('st').textContent='허용이 필요합니다. “지금 다시 읽기”를 눌러 주세요.';return;}
  f=await H.getFile();
  var x=await xlsxRead(f,{sheet:sheetName||undefined});
  var ms=Math.round(performance.now()-t0),changed=f.lastModified!==lastMod;lastMod=f.lastModified;
  var sel=$('sh');if(!sel.options.length||why==='pick'){sel.innerHTML='';x.sheets.forEach(function(n){var o=document.createElement('option');o.value=n;o.textContent=n;sel.appendChild(o);});}
  sheetName=x.sheet;sel.value=x.sheet;
  $('st').textContent='연결됨: '+f.name+' · '+(f.size/1024/1024).toFixed(2)+'MB · 파일 수정 '+hm(f.lastModified)+' · 읽는 데 '+(ms/1000).toFixed(1)+'초 · 탭 '+x.sheets.length+'개 · 선택 탭 '+x.sheet+' ('+x.rows.length+'행)';
  var tb=document.createElement('table');x.rows.slice(0,14).forEach(function(r){var tr=document.createElement('tr');r.slice(0,24).forEach(function(c){var td=document.createElement('td');td.textContent=String(c).slice(0,18);tr.appendChild(td);});tb.appendChild(tr);});
  $('prev').textContent='';$('prev').appendChild(tb);
  logRow([hm(Date.now()),hm(f.lastModified),(f.size/1024).toFixed(0)+'KB',(ms/1000).toFixed(1)+'초',x.sheets.length,'읽음'+(why==='auto'?(changed?' · 파일이 바뀐 것을 감지':' · 변화 없음'):'')]);
 }catch(e){logRow([hm(Date.now()),'','','','','실패: '+String(e&&e.message||e).slice(0,80)]);$('st').textContent='읽지 못했습니다: '+String(e&&e.message||e);}
}
$('pick').onclick=async function(){try{var r=await showOpenFilePicker({multiple:false,types:[{description:'엑셀',accept:{'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet':['.xlsx','.xlsm'],'application/vnd.ms-excel.sheet.binary.macroEnabled.12':['.xlsb']}}]});H=r[0];sheetName=null;lastMod=0;$('again').disabled=false;await readNow('pick');}catch(e){}};
$('again').onclick=function(){readNow('click');};
$('sh').onchange=function(e){sheetName=e.target.value;readNow('click');};
setInterval(function(){if(H&&$('auto').checked)readNow('auto');},60000);
</script></body></html>'''
io.open(os.path.join(os.path.dirname(__file__),'데일리_연결_시험.html'),'w',encoding='utf-8',newline='\n').write(page)
print('ok',len(page))
