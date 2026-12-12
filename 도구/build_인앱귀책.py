#!/usr/bin/env python3
# 긴조웹_템플릿.txt(저장소 원본) -> 인앱귀책웹_템플릿.txt 변환 도구
import json, re, sys, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # 저장소 위치 기준(어느 PC에서든)
SRC = os.path.join(ROOT, '긴급조치_투입률', '템플릿', '긴조웹_템플릿.txt')
SRC_TS = os.path.join(ROOT, '긴급조치_투입률', '데일리', '데일리_읽기_스크립트.ts')
OUT_DIR = os.path.join(ROOT, '인앱귀책_투입률')
VERSION = '20261212.134'
LABEL = 'v1.34'  # v1.01부터 화면 표시용 (끝자리 101=1.01, 102=1.02 …)

LAST_ROW = 180   # 데일리에서 읽는 마지막 행 (사번·이름·시프트 등)

def extend_rows(text, label):
    n = 0
    def sub(pat, repl):
        nonlocal n
        text2, c = re.subn(pat, repl, text)
        n += c
        return text2
    text = sub(r'([A-Z]{1,2}6:[A-Z]{1,2})140\b', r'\g<1>%d' % LAST_ROW)
    text = sub(r'r<=140\b', 'r<=%d' % LAST_ROW)
    text = sub(r"\?140:29", '?%d:29' % LAST_ROW)
    text = sub(r'row<=140\b', 'row<=%d' % LAST_ROW)
    text = sub(r'\[3,18,140\]', '[3,18,%d]' % LAST_ROW)
    text = sub(r',(6,\d+),135,', lambda m: ',%s,%d,' % (m.group(1), LAST_ROW - 5))
    text = sub(r'schedule\.length>135', 'schedule.length>%d' % (LAST_ROW - 5))
    print('행 확장(%s): %d곳' % (label, n))
    return text

def read(p):
    with open(p, encoding='utf-8', newline='') as f:
        return f.read().replace('\r\n', '\n')

def rep(text, old, new, count=1):
    n = text.count(old)
    if n != count:
        raise SystemExit('치환 실패(%d회 발견, %d회 기대): %r' % (n, count, old[:80]))
    return text.replace(old, new)

# ---------------------------------------------------------------- 1. 데일리 읽기 스크립트
def make_daily_ts():
    ts = read(SRC_TS)
    ts = rep(ts, '// 데일리 원본을 수정하지 않고 읽기만 합니다.\n',
             '// [__NAME__] 데일리 읽기 스크립트 (인앱귀책 투입률)\n'
             '// 데일리 원본을 수정하지 않고 읽기만 합니다.\n')
    ts = rep(ts, 'function main(\n',
             '// ★ 이 데일리 엑셀의 시트 이름 앞부분입니다. 예: "__PREFIX__ 11(23)" 시트면 "__PREFIX__"\n'
             'const 시트머리말 = "__PREFIX__";\n'
             '// 위 이름의 시트가 없으면 예전 이름("긴급 11(23)")도 찾아봅니다. 필요 없으면 ""로 비워 두세요.\n'
             'const 예전머리말 = "긴급";\n\n'
             'function main(\n')
    ts = rep(ts,
             '  const name = sheetName(at.date);\n  const sheet = workbook.getWorksheet(name);\n\n  if (!sheet) {\n    throw new Error("원본에 " + name + " 시트가 없습니다. 원본 월 파일 선택을 확인하세요.");\n  }\n',
             '  const name = findSheetName(workbook, at.date);\n  const sheet = workbook.getWorksheet(name);\n\n  if (!sheet) {\n    throw new Error("원본에 " + sheetName(at.date) + " 시트가 없습니다. 원본 월 파일 선택을 확인하세요.");\n  }\n')
    ts = rep(ts,
             '    const name = sheetName(date);\n    const sheet = workbook.getWorksheet(name);\n',
             '    const name = findSheetName(workbook, date);\n    const sheet = workbook.getWorksheet(name);\n')
    ts = rep(ts,
             'function sheetName(date: string): string {\n  return "긴급 " + date.slice(5, 7) + "(" + Number(date.slice(8, 10)) + ")";\n}\n',
             'function sheetName(date: string): string {\n  return 시트머리말 + " " + date.slice(5, 7) + "(" + Number(date.slice(8, 10)) + ")";\n}\n\n'
             '// 시트머리말 시트를 먼저 찾고, 없으면 예전머리말 시트를 찾습니다. (시트 이름만 돌려줍니다)\n'
             'function findSheetName(workbook: ExcelScript.Workbook, date: string): string {\n'
             '  const name = sheetName(date);\n'
             '  if (workbook.getWorksheet(name)) return name;\n'
             '  if (예전머리말) {\n'
             '    const oldName = 예전머리말 + " " + date.slice(5, 7) + "(" + Number(date.slice(8, 10)) + ")";\n'
             '    if (workbook.getWorksheet(oldName)) return oldName;\n'
             '  }\n'
             '  return name;\n'
             '}\n')
    # ---- 재정비(20261124.1): 일부 실패가 전체 갱신을 멈추지 않게, 점검용 정보 추가
    ts = rep(ts, 'const 예전머리말 = "긴급";\n',
             'const 예전머리말 = "긴급";\n'
             '// 오늘 시트에 엑셀 오류 셀(#N/A 등)이 있을 때: true면 그 칸만 빈칸으로 두고 계속 진행하며 warnings에 기록합니다.\n'
             '// false면 예전처럼 실행을 멈춥니다. (멈추면 데일리.json이 갱신되지 않습니다)\n'
             'const 오류셀허용 = true;\n'
             '// 이 스크립트 버전입니다. 데일리.json 안의 scriptVersion 으로 어떤 스크립트가 돌았는지 확인할 수 있습니다.\n'
             'const 스크립트버전 = "20261124.1";\n')
    ts = rep(ts,
             '  const today = readBlocks(sheet);\n  if (today.bad.length > 0) {\n    throw new Error(name + "!" + today.bad.join(", ") + "에 엑셀 오류가 있습니다.");\n  }\n',
             '  const startedAt = Date.now();\n'
             '  const warnings: string[] = [];\n'
             '  const today = readBlocks(sheet);\n'
             '  if (today.bad.length > 0) {\n'
             '    if (!오류셀허용) {\n'
             '      throw new Error(name + "!" + today.bad.join(", ") + "에 엑셀 오류가 있습니다.");\n'
             '    }\n'
             '    for (const b of today.blocks) {\n'
             '      b.values = b.values.map(row => row.map(v => (isErr(v) ? "" : v)));\n'
             '    }\n'
             '    warnings.push(name + "!" + today.bad.join(", ") + " 엑셀 오류 칸을 빈칸으로 처리했습니다.");\n'
             '  }\n')
    ts = rep(ts,
             '  const r = readForecast(workbook, at.date);\n  const forecast = r.forecast;\n',
             '  // 향후 예상을 읽다가 실패해도 오늘 데일리 갱신은 계속합니다.\n'
             '  let r: { forecast: ForecastItem[]; next: FullDay | undefined } = { forecast: [], next: undefined };\n'
             '  try {\n'
             '    r = readForecast(workbook, at.date);\n'
             '  } catch (error) {\n'
             '    warnings.push("향후 예상을 읽지 못했습니다: " + String(error));\n'
             '  }\n'
             '  const forecast = r.forecast;\n')
    ts = rep(ts,
             '    sourceSheet: name,\n    blocks: today.blocks,\n    forecast: forecast,\n    next: next\n  });\n',
             '    sourceSheet: name,\n    blocks: today.blocks,\n    forecast: forecast,\n    next: next,\n'
             '    scriptVersion: 스크립트버전,\n'
             '    readMs: Date.now() - startedAt,\n'
             '    lastRow: lastFilledRow(today.blocks[0].values),\n'
             '    warnings: warnings\n  });\n')
    ts = rep(ts, 'function sheetName(date: string): string {\n',
             '// 사번(C열)이 있는 마지막 행 번호입니다. (점검용)\n'
             'function lastFilledRow(values: Cell[][]): number {\n'
             '  let last = 0;\n'
             '  for (let i = 0; i < values.length; i++) {\n'
             '    const v = String(values[i][0] ?? "").trim();\n'
             '    if (v && v !== "-") last = i + 6;\n'
             '  }\n'
             '  return last;\n'
             '}\n\nfunction sheetName(date: string): string {\n')
    return extend_rows(ts, 'TS')

# ---------------------------------------------------------------- 2. 앱 본문(안쪽 화면)
def make_inner():
    t = read(SRC)
    i = t.index('<html lang="ko">')
    t = t[i:]

    # 설정 / 리소스: 쓰지 않는 엑셀 연결형 자료(RESOURCES의 daily 외)는 빼고 껍데기가 주는 설정을 씁니다.
    a = t.index('const APP_CONFIG=')
    r = t.index('const RESOURCES=')
    # RESOURCES 객체 끝 찾기
    start = r + len('const RESOURCES=')
    d = 0; ins = False; esc = False; end = None
    for j in range(start, len(t)):
        c = t[j]
        if ins:
            if esc: esc = False
            elif c == '\\': esc = True
            elif c == '"': ins = False
            continue
        if c == '"': ins = True
        elif c == '{': d += 1
        elif c == '}':
            d -= 1
            if d == 0:
                end = j + 1; break
    assert t[end] == ';', t[end:end+20]
    t = t[:a] + 'const APP_CONFIG=window.__CFG;const RESOURCES={"daily":APP_CONFIG.dailyScript};' + t[end+1:]

    # 저장소 분리(껍데기가 이름표를 붙여 줍니다)
    shim = ('<script>window.__CFG=__CFG_JSON__;(function(){try{var C=window.__CFG,P=C.ns+":",SH={"ginjo-theme":1,"ginjo-zoom":1,"ginjo-me":1,"ginjo-me-lock":1,"ginjo-ho-leaders":1,"ginjo-devpw":1,"ginjo-my":1};'
            'function wrap(S,share){var k=function(n){n=String(n);return share&&SH[n]?n:P+n};'
            'function keys(){var o=[];for(var i=0;i<S.length;i++){var x=S.key(i);if(x&&x.indexOf(P)===0)o.push(x.slice(P.length));}return o;}'
            'return {getItem:function(n){return S.getItem(k(n))},setItem:function(n,v){S.setItem(k(n),String(v))},'
            'removeItem:function(n){S.removeItem(k(n))},key:function(i){return keys()[i]===undefined?null:keys()[i]},'
            'get length(){return keys().length},clear:function(){keys().forEach(function(n){S.removeItem(P+n)})}};}'
            'Object.defineProperty(window,"localStorage",{value:wrap(window.localStorage,true),configurable:true});'
            'Object.defineProperty(window,"sessionStorage",{value:wrap(window.sessionStorage,false),configurable:true});'
            '}catch(e){}})();</script>')
    assert t.index('<head><meta charset="utf-8">') < 200
    t = t.replace('<head><meta charset="utf-8">', '<head><meta charset="utf-8">' + shim, 1)

    t, _n = re.subn(r'<details id="lab-box".*?</details>', '', t, count=1, flags=re.S)  # 실험실(v.70)은 긴조만
    assert _n == 1
    t = rep(t, "indexedDB.open('ginjo-share',1)", "indexedDB.open('ginjo-share-'+APP_CONFIG.ns,1)")

    # 1분마다 새 데일리 읽기: 껍데기 페이지에서 가져옵니다
    t = rep(t, 'async function autoFetch(){\n',
            'async function autoFetch(){return await parent.__shellFetch(APP_CONFIG.dataKey);}\nasync function __autoFetchOld(){\n')

    # 수동 대시보드 덮어쓰기(껍데기 템플릿 기준)
    t = rep(t, "toast('① 템플릿 파일을 고르세요 (긴조_수동용.html 또는 ginjo_template_….txt)');",
            "toast('① 템플릿 파일을 고르세요 (인앱귀책웹_템플릿.txt)');")
    t = rep(t, """const key='"embeddedData":"__GINJO_'+'DAILY_BASE64__"';""",
            "const key=parent.__shellKey(APP_CONFIG.dataKey);")
    t = rep(t, "데일리가 들어가기 전 템플릿(긴조_수동용.html 또는 ginjo_template_….txt)을 고르세요.",
            "데일리가 들어가기 전 템플릿(인앱귀책웹_템플릿.txt)을 고르세요.")
    t = rep(t, """const html=tpl.replace(key,'"embeddedData":"'+manualB64(JSON.stringify(pub))+'"');""",
            "const html=parent.__shellPublish(tpl,APP_CONFIG.dataKey,manualB64(JSON.stringify(pub)));")
    t = rep(t, "suggestedName:'긴조 대시보드.html'", "suggestedName:APP_CONFIG.name+' 대시보드.html'")

    # 화면 문구 (인앱/귀책 이름 반영)
    t = rep(t, "throw Error('긴조 데일리 JSON 파일이 아닙니다.');", "throw Error(APP_CONFIG.name+' 데일리 JSON 파일이 아닙니다.');")
    t = rep(t, "throw Error('긴조 데일리·상태출력 결과·연결 설정 JSON이 아닙니다.');",
            "throw Error(APP_CONFIG.name+' 데일리·상태출력 결과·연결 설정 JSON이 아닙니다.');")
    t = rep(t, "{description:'긴조 JSON',", "{description:APP_CONFIG.name+' JSON',")
    t = rep(t, "download(`긴조_${r.date}_", "download(`${APP_CONFIG.name}_${r.date}_")
    t = rep(t, "투입률 공유드립니다. · [긴급조치]`;", "투입률 공유드립니다. · [${APP_CONFIG.full}]`;")
    t = rep(t, "'\\n\\n[긴급조치]\\n'", "'\\n\\n['+APP_CONFIG.full+']\\n'")
    t = rep(t, "const out=['[긴급조치 OT모집]'];", "const out=['['+APP_CONFIG.full+' OT모집]'];")
    t = rep(t, "'[긴급조치 OT모집]\\n\\n모집이 필요한 날이 없습니다.'", "'['+APP_CONFIG.full+' OT모집]\\n\\n모집이 필요한 날이 없습니다.'")
    t = rep(t, "throw Error('긴조 백업 파일이 아닙니다.');", "throw Error(APP_CONFIG.name+' 백업 파일이 아닙니다.');")
    t = rep(t, "devCopy('[긴조 로그 · 최근 '", "devCopy('['+APP_CONFIG.name+' 로그 · 최근 '")
    t = rep(t, "download('긴조_백업_'+", "download(APP_CONFIG.name+'_백업_'+")

    t = rep(t, "const V98_PAGES=true;", "const V98_PAGES=false;")  # v.98: 메뉴 구조 편집·엑셀 페이지는 긴조만 (재직 리스트 엑셀 첨부는 v1.22부터 인앱귀책에도)
    t = rep(t, "indexedDB.open('ginjo-bb',1)", "indexedDB.open('ginjo-bb-'+APP_CONFIG.ns,1)")
    t = rep(t, '<span>GINJO DESK %s / html만 %s</span>' % (LABEL, VERSION), '<span>인앱귀책 투입률 %s / html만 %s</span>' % (LABEL, VERSION))


    # 화면 바꿀 때 껍데기에 알림
    t = rep(t, "state.view=view;state.filter='전체';",
            "state.view=view;state.filter='전체';try{parent.__shellView&&parent.__shellView(APP_CONFIG.key,view);}catch(e){}")

    t = rep(t, "if(APP_CONFIG.embedded){loadEmbedded();", "window.__setView=setView;if(APP_CONFIG.embedded){loadEmbedded();")

    # 안쪽 사이드바는 숨기고(껍데기 사이드바 사용) 메뉴 정리
    t = rep(t, '<b>긴급조치</b>운영 메뉴', '<b>투입률</b>운영 메뉴')
    t = rep(t, '<button data-view="macro">매크로 검색</button>', '')
    # ---- 자동 새로고침: 안쪽 화면은 srcdoc(about:)라서 자기 주소로는 열기 방식을 알 수 없습니다. 바깥 껍데기의 주소를 봅니다.
    t = rep(t, "if(location.protocol==='https:'||location.protocol==='http:'){AUTO.mode='fetch'",
            "const PROTO=(()=>{try{return parent.location.protocol;}catch(e){return location.protocol;}})();\n if(PROTO==='https:'||PROTO==='http:'){AUTO.mode='fetch'")
    t = rep(t, "else if(location.protocol==='file:'){AUTO.mode='reload'", "else if(PROTO==='file:'){AUTO.mode='reload'")
    # 파일로 열었을 때: 안쪽 화면만이 아니라 바깥 전체를 다시 읽습니다. (두 화면 모두 입력 중이 아닐 때만)
    t = rep(t, "autoPersistUI();location.reload();",
            "if(parent&&parent.__shellReload){parent.__shellReload();}else{autoPersistUI();location.reload();}")
    # 두 화면(인앱/귀책)이 같은 키를 덮어쓰지 않게 이름을 나눕니다.
    t = rep(t, "sessionStorage.setItem('ginjo-ui',", "sessionStorage.setItem('ginjo-ui-'+APP_CONFIG.ns,")
    t = rep(t, "sessionStorage.getItem('ginjo-ui')", "sessionStorage.getItem('ginjo-ui-'+APP_CONFIG.ns)")
    t = rep(t, "sessionStorage.removeItem('ginjo-ui')", "sessionStorage.removeItem('ginjo-ui-'+APP_CONFIG.ns)", 2)
    t = rep(t, "function autoBusy(){",
            "window.__autoCanReload=function(){if((state.view==='sop'||state.view==='dev')&&!(window.frameElement&&window.frameElement.hidden))return false;return !(autoBusy()||Date.now()-AUTO.lastInput<20000);};\nwindow.__autoPersist=function(){autoPersistUI();};\nfunction autoBusy(){")
    # ---- 귀책: 15명 이하 별도 투입률 표(이슈 #7). 인원 2→.53/10 … 15→.89/1.15, 15명 초과는 기본 .95/1.05
    t = rep(t, "const index=Array.from({length:14},(_,i)=>i+1).findIndex(n=>goal<=n);",
            "const index=Array.from({length:14},(_,i)=>i+(APP_CONFIG.key==='gwijaek'?2:1)).findIndex(n=>goal<=n);")
    # ---- 교육 인원: 오늘 데일리에 팀장이 있는 사람만 (다른 팀장 소속·고정 팀장 빈 카드 제외)
    t = rep(t, "const row=find(p.id),k=p.id.toLowerCase(),",
            "const row=find(p.id);if(!row||!String(row.leader||'').trim())continue;const k=p.id.toLowerCase(),")
    t = rep(t, "if(!groups.get('배정없음')?.length)groups.delete('배정없음');",
            "for(const [gn,gv] of [...groups])if(!gv.length)groups.delete(gn);\n if(!groups.get('배정없음')?.length)groups.delete('배정없음');")
    t = rep(t, "오늘 데일리에 없는 인원은 붙여넣을 때 확인된 팀장으로 유지됩니다. 05:00이 지나도 유지되고, 달이 바뀌면 비워집니다.",
            "오늘 데일리에 없거나 데일리에 팀장이 없는 인원은 표시하지 않습니다. 05:00이 지나도 붙여넣은 교육시간은 유지되고, 달이 바뀌면 비워집니다.")
    # 데일리 갱신 멈춤 경고: 5분 → 10분 이상 멈췄을 때부터 표시 (인앱귀책 전용)
    t = rep(t, 'if(age>=5)items.unshift(', 'if(age>=10)items.unshift(')
    t = rep(t, '<button data-view="ext">외부 팀즈</button>', '<!-- <button data-view="ext">외부 팀즈</button> -->')
    # 첫 </style> 앞에 규칙 추가
    k = t.index('</style><script>try{if(localStorage')
    t = t[:k] + '.slim-side{display:none!important}html:not(.wl-on) #ro-wl{display:none!important}html:not(.wl-on) #ro-staff{display:none!important}html:not(.wl-on) #wl-bar{display:none!important}html:not(.wl-on) #wl-none{display:none!important}.app{display:block!important}.rtduty-card{display:none!important}#links-box{display:none!important}@media(min-width:1100px){#dashboard .cards{grid-template-columns:repeat(3,minmax(0,1fr))!important;gap:18px!important}#dashboard .workspace{grid-template-columns:300px minmax(0,1fr)!important;gap:18px!important}}' + t[k:]

    # ---- IN / OUT(IN 표): 인앱귀책은 '17000/17001 권한 신청' 열을 화면에서 숨기고(자료 칸 순서는 그대로),
    #      '3주 후 인센 프로모션 설명'은 '5일 후 …'로 이름만 바꿈
    t = rep(t, "'3주 후 인센 프로모션 설명'];", "'5일 후 인센 프로모션 설명'];\nconst NB_HIDE=[1,8];/* 인앱귀책: 숨길 열 번호(메일 발송, 17000/17001 권한 신청) */\nfunction nbC(c){return String(c||'').split('').map((x,i)=>NB_HIDE.includes(i)?'O':x).join('');}")
    t = rep(t, "NB_COLS.map((c,i)=>{if(i>=12)return", "NB_COLS.map((c,i)=>{if(NB_HIDE.includes(i))return '';if(i>=12)return")
    t = rep(t, "NB_COLS.map((c,k)=>{const x=r.c[k]", "NB_COLS.map((c,k)=>{if(NB_HIDE.includes(k))return '';const x=r.c[k]")
    t = rep(t, "Array(13).fill(3.4)", "Array(13-NB_HIDE.length).fill(3.4)")
    t = rep(t, '<td colspan="21" class="tiny"', '<td colspan="20" class="tiny"')
    t = rep(t, "!(hide&&!/[-X]/.test(r.c))", "!(hide&&!/[-X]/.test(nbC(r.c)))")
    t = rep(t, "(/^O+$/.test(r.c)?' done':'')", "(/^O+$/.test(nbC(r.c))?' done':'')")
    t = rep(t, "o.tr.classList.toggle('done',/^O+$/.test(r.c))", "o.tr.classList.toggle('done',/^O+$/.test(nbC(r.c)))")
    t = rep(t, "for(let k=0;k<13;k++)if(r.c[k]!=='O')miss.push(NB_COLS[k]);", "for(let k=0;k<13;k++)if(!NB_HIDE.includes(k)&&r.c[k]!=='O')miss.push(NB_COLS[k]);")

    # 숨긴 열만큼 비고 칸을 넓힘
    t = rep(t, "Array(13-NB_HIDE.length).fill(3.4),[12.7,3.6]", "Array(13-NB_HIDE.length).fill(3.4),[12.7+3.4*NB_HIDE.length,3.6]")
    # 행정 메일 발송 열은 (숨긴) 메일 발송 열의 색(nb-g2)을 씀
    t = rep(t, "const NB_CLS=['nb-g1','nb-g2','nb-g1','nb-g1','nb-iv','nb-iv',", "const NB_CLS=['nb-g1','nb-g2','nb-g1','nb-g1','nb-iv','nb-g2',")
    # 남은 한글 이름 점검
    left = [m.group(0) for m in re.finditer(r'.{0,30}(긴조|긴급조치).{0,30}', t)]
    if left:
        print('※ 안쪽 본문에 남은 이름:', left[:10])
    return extend_rows(t, '본문')

# ---------------------------------------------------------------- 3. 껍데기(사이드바 + 2개 화면)
SHELL_CSS = r"""
:root{color-scheme:light;--side:#f7f4e4;--line:#e6dcc0;--ink:#5f4f36;--mut:#8f7d5f;--hover:#efe8cf;--act:#e3d6ae;--accent:#2f6fd6;--bg:#f3ede2}
html.dark{color-scheme:dark;--side:#151c26;--line:#27323f;--ink:#e0e8f1;--mut:#a3b1c2;--hover:#1e2a3a;--act:#2a3b50;--bg:#0b1017}
*{box-sizing:border-box}html,body{height:100%;margin:0;background:var(--bg)}
body{display:grid;grid-template-columns:max-content minmax(0,1fr);font-family:system-ui,-apple-system,"Segoe UI","Malgun Gothic","Apple SD Gothic Neo",sans-serif;color:var(--ink)}
.side{background:var(--side);border-right:1px solid var(--line);height:100vh;overflow-x:hidden;overflow-y:auto;padding:14px 8px 14px;display:flex;flex-direction:column;gap:8px;position:relative;z-index:5}
.title{font-size:11px;color:var(--mut);padding:0 8px 6px;line-height:1.5}.title b{display:block;font-size:15px;color:var(--ink);font-weight:800;letter-spacing:.02em}
.grp{border:1px solid var(--line);border-radius:10px;overflow:hidden}
.grp-head{width:100%;display:flex;justify-content:space-between;align-items:center;padding:10px 10px;border:0;background:transparent;color:var(--ink);font:inherit;font-size:13px;font-weight:800;cursor:pointer;text-align:left}
.grp-head small{display:block;font-size:10px;font-weight:600;color:var(--mut);margin-top:2px}.grp-head i{font-style:normal;font-size:11px;color:var(--mut);transition:transform .15s}
.grp:hover .grp-head,.grp:focus-within .grp-head{background:var(--hover)}.grp.cur .grp-head{background:var(--act)}.grp-head{border-radius:10px}
.grp-body{display:none;padding:2px 4px 6px;gap:2px;flex-direction:column}.grp.cur .grp-body,.grp:hover .grp-body,.grp:focus-within .grp-body{display:flex}.grp:hover .grp-head i,.grp.cur .grp-head i{transform:rotate(90deg)}.side-foot{margin-top:auto;border-top:1px solid var(--line);padding-top:8px}.side-foot button{width:100%;border:0;background:transparent;color:var(--mut);font:inherit;font-size:11px;text-align:left;padding:7px 8px;border-radius:6px;cursor:pointer}.side-foot button:hover{background:var(--hover)}.side-foot button.act{background:var(--act);color:var(--ink);font-weight:800}
.grp-body button{display:flex;justify-content:space-between;align-items:center;gap:4px;border:0;background:transparent;color:var(--ink);font:inherit;font-size:12px;text-align:left;padding:7px 8px;border-radius:6px;cursor:pointer}
.grp-body button:hover{background:var(--hover)}.grp-body button.act{background:var(--act);font-weight:800}
.sgrp{display:flex;flex-direction:column}.sgrp-head{display:flex!important;justify-content:space-between;font-weight:800!important}.sgrp-head i{font-style:normal;flex:none;width:16px;text-align:center;line-height:1;font-size:16px;color:var(--mut)}.sgrp.has-act .sgrp-head,.sgrp.fly .sgrp-head,.sgrp.pin .sgrp-head{background:var(--act)}.sgrp.pin .sgrp-head i::after{content:' 📌';font-size:9px}.sgrp-body{display:none;position:fixed;z-index:60;flex-direction:column;gap:2px;padding:6px;min-width:150px;background:var(--side);border:1px solid var(--line);border-radius:10px;box-shadow:6px 6px 16px rgba(10,25,45,.28)}.sgrp.fly .sgrp-body,.sgrp.pin .sgrp-body{display:flex}.sgrp-body button{white-space:nowrap}
.grp-body hr{border:0;border-top:1px solid var(--line);margin:4px 6px}
.badge{min-width:16px;padding:0 5px;border-radius:999px;background:#b54340;color:#fff;font-size:10px;font-weight:800;line-height:16px;text-align:center}.badge:empty{display:none}
.frames{position:relative;height:100vh;min-width:0}.frames iframe{position:absolute;inset:0;width:100%;height:100%;border:0;background:var(--bg)}.frames iframe[hidden]{display:none}
.boot{position:absolute;inset:0;display:grid;place-items:center;color:var(--mut);font-size:13px;pointer-events:none}

.side{min-width:156px}.side button,.title{white-space:nowrap}
.switch{display:grid;grid-template-columns:1fr 1fr;gap:4px;padding:4px;border:1px solid var(--line);border-radius:12px;background:var(--hover)}.sw[data-head=common]{grid-column:1/-1}
.sw{border:0;background:var(--side);color:var(--ink);font:inherit;font-size:12.5px;font-weight:800;height:34px;padding:0 10px;border-radius:8px;cursor:pointer;box-shadow:0 1px 2px rgba(60,45,20,.14)}
.sw:hover{filter:brightness(.97)}.sw.on{background:var(--accent);color:#fff}
.swname{font-size:10.5px;color:var(--mut);text-align:center;margin:-2px 0 2px}
.grp{display:none;border:0;border-radius:0;overflow:visible}.grp.cur{display:block}
.grp .grp-body,.grp:hover .grp-body,.grp:focus-within .grp-body{display:flex;padding:0 2px}
.grp-body button{padding:6px 8px}
.side-foot button[data-menubtn]{margin-bottom:6px}
#nm-panel{position:fixed;top:0;bottom:0;width:380px;overflow:auto;z-index:90;background:var(--side);color:var(--ink);border-right:1px solid var(--line);box-shadow:12px 0 28px rgba(10,25,45,.22);padding:14px;font-size:12.5px}
#nm-panel h4{margin:14px 0 4px;font-size:13px}#nm-panel p{margin:0 0 6px;font-size:11px;color:var(--mut)}#nm-panel .nm-top{display:flex;gap:6px;align-items:center}#nm-panel .nm-top b{flex:1;font-size:15px}
#nm-panel button{font:inherit;cursor:pointer;border:1px solid var(--line);background:var(--bg);color:inherit;border-radius:6px;padding:4px 9px}
.nm-list{display:grid;gap:4px;min-height:34px;padding:6px;border:1px dashed var(--mut);border-radius:8px}.nm-list[data-list=all]{grid-template-columns:1fr 1fr}
.nm-row{display:flex;align-items:center;gap:6px;padding:5px 8px;border:1px solid var(--line);border-radius:6px;background:var(--bg);cursor:grab}.nm-row span{flex:1}.nm-row.nm-fix{opacity:.55;cursor:default}.nm-row.nm-over{box-shadow:0 -3px 0 var(--accent)}
"""

SHELL_JS = r"""
'use strict';
/* ===== 데이터 자리: Power Automate가 아래 두 값을 각각 바꿔 넣습니다 (인앱 / 귀책) ===== */
const SHELL_DATA={"dataInapp":"__INAPP_DAILY_BASE64__","dataGwijaek":"__GWIJAEK_DAILY_BASE64__"};
/* ===== 두 화면 설정 ===== */
const APPS=[
 {key:'inapp',ns:'ia',name:'인앱',full:'인앱전담',dataKey:'dataInapp',ph:'INAPP'},
 {key:'gwijaek',ns:'gj',name:'귀책',full:'귀책전담',dataKey:'dataGwijaek',ph:'GWIJAEK'},
 {key:'common',ns:'cm',name:'공용',full:'인앱·귀책 공용',dataKey:'dataInapp',ph:'COMMON',defView:'handover'}/* 공용: 인수인계·IM이관 (데일리 자료는 인앱 것을 같이 씀) */
];
const COMMON_MENU=[{g:'인수인계',items:[['handover','인수인계'],['im','IM이관']]},/* 숨김: {g:'시트 바로가기',links:1},['sop','SOP 한 장 정리'], */null,{g:'관리',items:[['settings','연결·저장']]}];
function defView(k){const a=APPS.find(x=>x.key===k);return (a&&a.defView)||'people';}
const MENU=[
 ['people','현황'],['att','근태 이슈','inapp'],['issues','문제 예상 인원'],['ot','OT 현황'],/* ['handover','인수인계'], */ ['forecast','10일 예상'],['macro','매크로 모음'],/* 숨김: {g:'시트 바로가기',links:1}, */
 {g:'재직 관련',items:[['roster','재직 리스트'],['leave','장기 휴무 인원'],['newbie','IN / OUT'],['tsnap','월별 팀 구성'],['approve','품의상신'],['elist','교육 리스트']]},/* 숨김: ['sop','SOP 한 장 정리'], */
 /* ['rt','실시간 배정'], */['edu','교육 인원'],['ext','외부 팀즈','inapp'],['lchk','팀장 업무표 및 체크리스트','inapp'],['lchk','팀장 체크리스트','gwijaek'],null,{g:'관리',items:[['daily','데일리 수정'],['settings','연결·저장'],['@last','↺ 마지막 데일리']]}
];
const DAILY_TS=__DAILY_TS__;
const INNER=document.getElementById('inner-src').textContent.split('<'+'\\/script').join('<'+'/script');
const $=s=>document.querySelector(s);
const side=$('#side'),frames=$('#frames');
const state={cur:APPS[0].key,view:{},ready:{},frame:{},groups:{}};
try{const s0=JSON.parse(sessionStorage.getItem('shell-ui')||'null');sessionStorage.removeItem('shell-ui');if(s0){if(APPS.some(x=>x.key===s0.cur))state.cur=s0.cur;Object.assign(state.view,s0.view||{});}}catch(e){}

function esc(s){return String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));}
function appOf(key){return APPS.find(a=>a.key===key);}

/* ---- 안쪽 화면 만들기 ---- */
function makeFrame(app){
 const cfg={mode:'web',dailyUrl:'',statusUrl:'',embedded:true,sharedEnabled:true,embeddedData:SHELL_DATA[app.dataKey],sharedFormURL:'',
  key:app.key,ns:app.ns,name:app.name,full:app.full,dataKey:app.dataKey,
  dailyScript:DAILY_TS.split('__PREFIX__').join(app.name).split('__NAME__').join(app.name)};
 const json=JSON.stringify(cfg).replace(/</g,'\\u003c');
 const html=INNER.replace('__CFG_JSON__',()=>json).replace('<title>투입 현황</title>','<title>'+app.name+' 투입 현황</title>');
 const f=document.createElement('iframe');f.title=app.name+' 화면';f.hidden=app.key!==state.cur;
 f.addEventListener('load',()=>{state.ready[app.key]=true;try{const h=f.contentDocument.querySelector('header h1');if(h&&!h.dataset.n){h.dataset.n='1';h.textContent=app.name+' '+h.textContent;}}catch(e){}const v=state.view[app.key];if(v&&v!=='people')call(app.key,v);});
 f.srcdoc=html;frames.appendChild(f);state.frame[app.key]=f;
}
function call(key,view){
 const f=state.frame[key],w=f&&f.contentWindow;if(!w)return;
 try{
  if(view==='@last'){const b=w.document.getElementById('nav-last-daily');if(b)b.click();return;}
  if(typeof w.__setView==='function')w.__setView(view);
 }catch(e){console.error(e);}
}

/* ---- 사이드바 ---- */
const LK_EMPTY='<button type="button" disabled>등록된 링크 없음 (개발 테스트 로그에서 등록)</button>';
window.__shellLinks=function(key,list){const box=side.querySelector('[data-lkbox="'+key+'"]');if(box)box.innerHTML=list.length?list.map(x=>'<button type="button" data-url="'+esc(x[1])+'">'+esc(x[0])+' ↗</button>').join(''):LK_EMPTY;};
window.__shellImOpen=function(){try{return state.frame.common.contentWindow.__imOpen()||0;}catch(e){return 0;}};
window.__shellLs=function(){var t=0;try{for(var i=0;i<localStorage.length;i++){var k=localStorage.key(i);t+=k.length+(localStorage.getItem(k)||'').length;}}catch(e){}return t;};
/* 재직 리스트 자동 전달: 인앱 화면에 저장된 재직 리스트를 귀책 화면의 '다른 팀(검색 전용)'에 넣고, 귀책도 인앱에 넣습니다(더 새로운 것만) */
window.__shellRosterSync=function(){var n=0;try{var S=window.localStorage,get=function(k){try{return JSON.parse(S.getItem(k)||'null');}catch(e){return null;}};
 [['ia','gj','인앱'],['gj','ia','귀책']].forEach(function(p){var r=get(p[0]+':ginjo-roster');if(!r||!Array.isArray(r.rows)||!r.rows.length)return;
  var x=get(p[1]+':ginjo-roster-x');if(!x||typeof x!=='object'||!x.g||typeof x.g!=='object')x={g:{}};var cur=x.g[p[2]];if(cur&&(Number(cur.at)||0)>=(Number(r.at)||0))return;
  x.g[p[2]]={at:Number(r.at)||Date.now(),rows:r.rows.map(function(q){return [q.c||'',q.t||'',q.k||'',q.n||'',q.s||'',q.l||'',q.p||''];})};S.setItem(p[1]+':ginjo-roster-x',JSON.stringify(x));n++;});}catch(e){}return n;};
try{setTimeout(window.__shellRosterSync,6000);setInterval(window.__shellRosterSync,20000);}catch(e){}
window.__shellHoDue=function(){try{return state.frame.common.contentWindow.__hoDue();}catch(e){return {n:0,sig:''};}};
window.__repairFrames=function(){const nm={inapp:'인앱',gwijaek:'귀책',common:'공용'},out=[];for(const k of ['inapp','gwijaek','common']){try{const w=state.frame[k].contentWindow;if(w&&w.__repairExec)out.push({name:nm[k],win:w});}catch(e){}}return out;};
window.__shellLeaders=function(){const out=[];for(const k of ['inapp','gwijaek']){try{for(const n of state.frame[k].contentWindow.__leaderNames())if(!out.includes(n))out.push(n);}catch(e){}}return out;};
function buildSide(){
 let h='<div class="title"><b>투입률</b>운영 메뉴</div><div class="switch">';
 for(const a of [APPS[2],APPS[0],APPS[1]])h+='<button type="button" class="sw" data-head="'+a.key+'" title="'+esc(a.full)+'">'+esc(a.name)+'</button>';
 h+='</div><div class="swname" id="swname"></div>';
 for(const a of APPS){
  h+='<div class="grp" data-app="'+a.key+'"><div class="grp-body">';
  for(const m of (a.key==='common'?COMMON_MENU:MENU)){
   if(!m){h+='<hr>';continue;}
   if(m.g){h+='<div class="sgrp" data-sg="'+a.key+'"><button type="button" class="sgrp-head" data-sghead="1"><span>'+esc(m.g)+'</span><i>▸</i></button><div class="sgrp-body"'+(m.links?' data-lkbox="'+a.key+'"':'')+'>';
    if(m.links)h+=LK_EMPTY;
    for(const x of m.items||[])h+='<button type="button" data-app="'+a.key+'" data-view="'+x[0]+'">'+esc(x[1])+'</button>';
    h+='</div></div>';continue;}
   if(m[2]&&m[2]!==a.key)continue;
   const label=m[0]==='people'?a.name+'현황':m[1];
   h+='<button type="button" data-app="'+a.key+'" data-view="'+m[0]+'">'+esc(label)+(m[0]==='issues'?'<span class="badge" data-badge="'+a.key+'"></span>':'')+'</button>';
  }
  h+='</div></div>';
 }
 h+='<div class="side-foot"><button type="button" data-menubtn="1">메뉴 순서</button><button type="button" data-devbtn="1">개발 테스트 로그</button></div>';
 side.innerHTML=h;
}
function paint(){
 side.querySelectorAll('.grp').forEach(g=>{g.classList.toggle('cur',g.dataset.app===state.cur);});
 side.querySelectorAll('.sw').forEach(b=>b.classList.toggle('on',b.dataset.head===state.cur));{const n=side.querySelector('#swname'),ap=appOf(state.cur);if(n&&ap)n.textContent=ap.full;}
 if(document.getElementById('nm-panel'))myPanelRender();
 const dv=side.querySelector('[data-devbtn]');if(dv)dv.classList.toggle('act',state.view[state.cur]==='dev');
 side.querySelectorAll('.grp-body button[data-view]').forEach(b=>{b.classList.toggle('act',b.dataset.app===state.cur&&b.dataset.view===(state.view[state.cur]||defView(state.cur))&&b.dataset.view!=='@last'&&state.view[state.cur]!=='dev');});
 side.querySelectorAll('.sgrp').forEach(g=>g.classList.toggle('has-act',!!g.querySelector('button.act')));
 for(const a of APPS)state.frame[a.key]&&(state.frame[a.key].hidden=a.key!==state.cur);
}
/* ---- 개인 메뉴(○○ 메뉴)와 사이드바 순서: 긴조와 같은 저장(ginjo-my)을 씀. f=담은 메뉴, so=사이드바 순서(이 화면용) ---- */
function myAll(){try{const v=JSON.parse(localStorage.getItem('ginjo-my')||'null');return v&&typeof v==='object'&&!Array.isArray(v)?v:{};}catch(e){return {};}}
function myWho(){try{return (localStorage.getItem('ginjo-me')||'').trim();}catch(e){return '';}}
function myCur(){const x=myAll()[myWho()]||{};return {f:Array.isArray(x.f)?x.f:[],o:Array.isArray(x.o)?x.o:[],so:Array.isArray(x.so)?x.so:[],at:Number(x.at)||0};}
function myTitle(){const n=myWho();return (n.length>=3?n.slice(1):n)+' 메뉴';}
function myLabel(b){const c=b.cloneNode(true);c.querySelectorAll('.badge').forEach(x=>x.remove());return c.textContent.replace(/\s+/g,' ').trim();}
function mySave(x){
 const v=myAll();x.at=Math.max(Date.now(),(x.at||0)+1);v[myWho()]=x;
 try{localStorage.setItem('ginjo-my',JSON.stringify(v));}catch(e){return;}
 for(const a of APPS){try{state.frame[a.key].contentWindow.__myShare();}catch(e){}}
 myPaint();
}
function myBody(){return side.querySelector('.grp[data-app="'+state.cur+'"] .grp-body');}
/* 위에서부터 움직일 수 있는 칸(현황은 맨 위 고정, 구분선 아래 관리는 맨 아래 고정) */
function myTop(body){
 const out=[];let fixed=false;
 for(const c of body.children){
  if(c.tagName==='HR'){fixed=true;continue;}
  if(fixed||c.dataset.my)continue;
  if(c.matches('button[data-view]'))out.push({e:c,id:'v:'+c.dataset.view,name:myLabel(c)});
  else if(c.classList.contains('sgrp'))out.push({e:c,id:'g:'+c.querySelector('.sgrp-head span').textContent.trim(),name:c.querySelector('.sgrp-head span').textContent.trim()});
 }
 return out;
}
function myOrdered(body){const top=myTop(body),so=myCur().so,fix=top.filter(t=>t.id==='v:people'),rest=top.filter(t=>t.id!=='v:people');if(so.length)rest.sort((a,b)=>{const i=so.indexOf(a.id),j=so.indexOf(b.id);return (i<0?999:i)-(j<0?999:j);});return [...fix,...rest];}
function myItems(body){const m=new Map();body.querySelectorAll('button[data-view]').forEach(b=>{const k=b.dataset.view;if(['daily','settings','dev','@last'].includes(k)||b.closest('.sgrp[data-my]'))return;if(b.closest('hr~*'))return;if(!m.has(k))m.set(k,b);});return m;}
function myPaint(){
 const who=myWho(),cur=myCur();
 side.querySelectorAll('.sgrp[data-my]').forEach(g=>g.remove());
 for(const a of APPS){
  if(a.key==='common')continue;
  const body=side.querySelector('.grp[data-app="'+a.key+'"] .grp-body');if(!body)continue;
  for(const c of body.children)c.style.order='';
  if(who){
   const items=myItems(body),g=document.createElement('div');g.className='sgrp';g.dataset.sg=a.key;g.dataset.my='1';
   const list=cur.f.filter(k=>items.has(k)).map(k=>'<button type="button" data-app="'+a.key+'" data-view="'+k+'">'+esc(myLabel(items.get(k)))+'</button>').join('');
   g.innerHTML='<button type="button" class="sgrp-head" data-sghead="1"><span>'+esc(myTitle())+'</span><i>▸</i></button><div class="sgrp-body">'+(list||'<button type="button" disabled>메뉴 순서에서 담아 주세요</button>')+'</div>';
   body.insertBefore(g,body.querySelector(':scope>.sgrp'));
  }
  if(cur.so.length){const ord=myOrdered(body);ord.forEach((t,i)=>{t.e.style.order=String(i);});if(who){const g=body.querySelector(':scope>.sgrp[data-my]');if(g&&!ord.some(t=>t.e===g))g.style.order='0';}}
  let fixed=false;for(const c of body.children){if(c.tagName==='HR')fixed=true;if(fixed&&cur.so.length)c.style.order='900';}
 }
 paint();
}
function myPanelRender(){
 const p=document.getElementById('nm-panel');if(!p)return;
 const body=myBody(),who=myWho(),cur=myCur();
 if(!body){p.innerHTML='<div class="nm-top"><b>메뉴 순서</b><button type="button" data-nm="close">완료</button></div><p>공용 화면에는 개인 메뉴가 없습니다. 인앱이나 귀책을 선택해 주세요.</p>';return;}
 const items=myItems(body),row=(k,name,btn,cls)=>'<div class="nm-row'+(cls||'')+'" draggable="'+(cls?'false':'true')+'" data-k="'+esc(k)+'"><span>'+esc(name)+'</span>'+btn+'</div>';
 const ord=cur.so.length?myOrdered(body):[...myTop(body).filter(t=>t.id==='v:people'),...myTop(body).filter(t=>t.id!=='v:people')];
 p.innerHTML='<div class="nm-top"><b>메뉴 순서</b><button type="button" data-nm="reset">처음 순서로</button><button type="button" data-nm="close">완료</button></div>'
  +(who?'<h4>'+esc(myTitle())+'</h4><p>아래 전체 메뉴에서 끌어다 놓거나 + 를 누르세요. 원래 자리에도 그대로 있습니다.</p><div class="nm-list" data-list="f">'+cur.f.filter(k=>items.has(k)).map(k=>row(k,myLabel(items.get(k)),'<button type="button" data-nm="del">빼기</button>')).join('')+'</div>'
   +'<h4>전체 메뉴</h4><div class="nm-list" data-list="all">'+[...items].map(([k,b])=>row(k,myLabel(b),cur.f.includes(k)?'<small>담음</small>':'<button type="button" data-nm="add">+</button>')).join('')+'</div>'
   :'<p>오른쪽 위에서 작업자(내 이름)를 고르면 개인 메뉴를 만들 수 있습니다.</p>')
  +'<h4>사이드바 순서</h4><p>끌어서 옮기세요. 현황은 맨 위, 구분선 아래 관리 메뉴는 맨 아래 고정입니다.</p><div class="nm-list" data-list="o">'+ord.map(t=>row(t.id,t.name,'',t.id==='v:people'?' nm-fix':'')).join('')+'</div>';
}
function myMove(list,k,before){const a=list.filter(x=>x!==k),i=a.indexOf(before);a.splice(i<0?a.length:i,0,k);return a;}
function myPanelToggle(){
 const old=document.getElementById('nm-panel');if(old){old.remove();return;}
 const p=document.createElement('div');p.id='nm-panel';p.style.left=side.getBoundingClientRect().right+'px';document.body.appendChild(p);
 let drag=null;const clear=()=>p.querySelectorAll('.nm-over').forEach(x=>x.classList.remove('nm-over'));
 p.addEventListener('click',e=>{const b=e.target.closest('[data-nm]');if(!b)return;const a=b.dataset.nm,k=b.closest('.nm-row')?b.closest('.nm-row').dataset.k:'',x=myCur();
  if(a==='close'){p.remove();return;}
  if(a==='reset'){x.so=[];mySave(x);return;}
  x.f=a==='add'?x.f.filter(y=>y!==k).concat(k):x.f.filter(y=>y!==k);mySave(x);});
 p.addEventListener('dragstart',e=>{const r=e.target.closest&&e.target.closest('.nm-row');if(!r)return;drag={k:r.dataset.k,from:r.parentElement.dataset.list};e.dataTransfer.effectAllowed='copyMove';try{e.dataTransfer.setData('text/plain',drag.k);}catch(x){}});
 p.addEventListener('dragover',e=>{const l=e.target.closest&&e.target.closest('[data-list]');if(!drag||!l)return;const to=l.dataset.list;if(!((to==='f'&&drag.from!=='o')||(to==='o'&&drag.from==='o')))return;e.preventDefault();clear();const r=e.target.closest('.nm-row:not(.nm-fix)');if(r)r.classList.add('nm-over');});
 p.addEventListener('drop',e=>{const l=e.target.closest&&e.target.closest('[data-list]');if(!drag||!l)return;e.preventDefault();const r=e.target.closest('.nm-row'),before=r?r.dataset.k:'',x=myCur();
  if(l.dataset.list==='f')x.f=myMove(x.f,drag.k,before);
  else{if(before==='v:people'){clear();return;}x.so=myMove(myOrdered(myBody()).map(t=>t.id),drag.k,before);}
  drag=null;mySave(x);});
 p.addEventListener('dragend',()=>{drag=null;clear();});
 myPanelRender();
}
let mySig='';
function go(key,view){
 state.cur=key;if(view!=='@last')state.view[key]=view;paint();call(key,view);
}
side.addEventListener('click',e=>{
 const sg=e.target.closest('[data-sghead]');if(sg){const g=sg.parentNode;g.classList.toggle('pin');flyPlace(g);return;}
 const u=e.target.closest('button[data-url]');if(u){window.open(u.dataset.url,'_blank','noopener,noreferrer');return;}
 const head=e.target.closest('[data-head]');
 if(e.target.closest('[data-menubtn]')){myPanelToggle();return;}
 if(e.target.closest('[data-devbtn]')){go(state.cur,'dev');return;}
 if(head){const k=head.dataset.head;go(k,state.view[k]&&state.view[k]!=='dev'?state.view[k]:defView(k));return;}
 const b=e.target.closest('button[data-view]');if(b){go(b.dataset.app,b.dataset.view);side.querySelectorAll('.sgrp.pin,.sgrp.fly').forEach(g=>g.classList.remove('pin','fly'));}
});
/* 재직 관련: 마우스를 올리면 아래로 늘어나지 않고 오른쪽 옆에 메뉴가 열림(클릭하면 고정📌) */
function flyPlace(g){const h=g.querySelector('.sgrp-head'),b=g.querySelector('.sgrp-body');if(!h||!b)return;const r=h.getBoundingClientRect();b.style.left=(r.right-2)+'px';const top=Math.max(8,Math.min(r.top-6,innerHeight-b.offsetHeight-8));b.style.top=top+'px';}
side.addEventListener('mouseover',e=>{const g=e.target.closest('.sgrp');if(!g||g.classList.contains('fly'))return;side.querySelectorAll('.sgrp.fly').forEach(x=>x.classList.remove('fly'));g.classList.add('fly');flyPlace(g);});
side.addEventListener('mouseout',e=>{const g=e.target.closest('.sgrp');if(!g)return;const to=e.relatedTarget;if(to&&g.contains(to))return;g.classList.remove('fly');});
/* 안쪽 화면에서 화면이 바뀌면(버튼 등) 사이드바 표시를 맞춥니다 */
window.__shellView=function(key,view){state.view[key]=view;paint();};
/* 파일로 열었을 때 자동 새로고침: 두 화면 모두 입력 중이 아닐 때만 입력 내용을 보관하고 전체를 다시 읽습니다 */
window.__shellReload=function(){
 const ws=APPS.map(a=>state.frame[a.key]&&state.frame[a.key].contentWindow);
 for(const w of ws){try{if(!w||(w.__autoCanReload&&!w.__autoCanReload()))return;}catch(e){return;}}
 try{for(const w of ws){if(w.__autoPersist)w.__autoPersist();}sessionStorage.setItem('shell-ui',JSON.stringify({cur:state.cur,view:state.view}));}catch(e){}
 location.reload();
};

/* ---- Power Automate 연동 ---- */
/* 1분마다 같은 파일의 최신 내장 데일리를 가져옵니다 */
window.__shellFetch=async function(dataKey){
 const url=new URL(location.href);url.hash='';url.searchParams.set('_ginjo',String(Date.now()));
 const controller=new AbortController(),timeout=setTimeout(()=>controller.abort(),20000);
 try{
  const response=await fetch(url.href,{cache:'no-store',credentials:'include',signal:controller.signal});
  if(!response.ok)throw Error('HTTP '+response.status);
  const text=await response.text();
  const found=new RegExp('"'+dataKey+'":"([A-Za-z0-9+/=]+)"').exec(text);
  if(!found)throw Error('새 파일에서 내장 데일리를 찾지 못했습니다(로그인 화면이 반환됐을 수 있습니다).');
  return found[1];
 }finally{clearTimeout(timeout);}
};
/* 수동 덮어쓰기용: 템플릿에서 찾을 자리 문구 / 데일리 넣어 만든 HTML */
function ph(app){return '"'+app.dataKey+'":"__'+app.ph+'_'+'DAILY_BASE64__"';}
window.__shellKey=function(dataKey){return ph(APPS.find(a=>a.dataKey===dataKey));};
window.__shellPublish=function(tpl,dataKey,b64){
 let out=tpl;
 for(const a of APPS){
  const key=ph(a);if(!out.includes(key))continue;
  const cur=a.dataKey===dataKey?b64:SHELL_DATA[a.dataKey];
  if(cur&&!String(cur).startsWith('__'))out=out.split(key).join('"'+a.dataKey+'":"'+cur+'"');
 }
 return out;
};

/* ---- 제목·배지·테마 동기화 ---- */
function sync(){
 try{
  const cur=state.frame[state.cur];let t=cur&&cur.contentDocument?cur.contentDocument.title:'';
  for(const a of APPS){if(a.key===state.cur)continue;const o=state.frame[a.key]&&state.frame[a.key].contentDocument;
   if(o&&/^[⚠🔔]/.test(o.title))t='['+a.name+'] '+o.title.split('·')[0].trim()+'  |  '+t;}
  if(t&&document.title!==t)document.title=t;
  for(const a of APPS){const d=state.frame[a.key]&&state.frame[a.key].contentDocument,el=d&&d.getElementById('issues-count'),b=side.querySelector('[data-badge="'+a.key+'"]');if(b&&el&&b.textContent!==el.textContent)b.textContent=el.textContent;}
 }catch(e){}
}
function applyTheme(){
 let dark=false;try{dark=localStorage.getItem('ginjo-theme')==='dark';}catch(e){}
 document.documentElement.classList.toggle('dark',dark);
 for(const a of APPS){try{const d=state.frame[a.key]&&state.frame[a.key].contentDocument;if(d&&d.documentElement.classList.contains('dark')!==dark&&d.readyState!=='loading'){/* 안쪽 화면이 직접 바꾼 경우는 그대로 둡니다 */}}catch(e){}}
}
window.addEventListener('storage',e=>{if(e.key==='ginjo-theme'){applyTheme();for(const a of APPS){try{state.frame[a.key].contentDocument.documentElement.classList.toggle('dark',localStorage.getItem('ginjo-theme')==='dark');}catch(x){}}}});

buildSide();applyTheme();
for(const a of APPS)makeFrame(a);
state.view[state.cur]='people';paint();
setInterval(sync,1500);sync();
function mySync(){const s=localStorage.getItem('ginjo-my')+'|'+myWho();if(s!==mySig){mySig=s;myPaint();}}
setInterval(mySync,1500);mySync();
"""

def make_shell(inner, ts):
    inner_enc = inner.replace('</script', '<\\/script')
    daily_ts = json.dumps(ts, ensure_ascii=False).replace('<', '\\u003c')
    js = SHELL_JS.replace('__DAILY_TS__', daily_ts)
    header = (
        '<!doctype html>\n'
        '<!-- INAPP_GWIJAEK_TEMPLATE_SOURCE / %s\n'
        '적용 대상: Power Automate의 Read_template가 읽는 인앱귀책웹_템플릿.txt 원본.\n'
        '이 파일 하나가 인앱 화면과 귀책 화면을 모두 담습니다. (안쪽에 각각의 전체 화면이 들어 있습니다)\n'
        '데이터 자리: 아래 SHELL_DATA 의 두 자리(인앱용, 귀책용)를 Power Automate가 각각 바꿔 넣습니다. 이 자리 문구는 파일 안에서 한 번씩만 써야 합니다.\n'
        '화면 코드는 <script type="text/plain" id="inner-src"> 안쪽에 있습니다. 거기서 </script> 글자는 <\\/script> 로 적혀 있습니다. 고칠 때 그대로 지켜주세요.\n'
        '%s: 긴조웹_템플릿.txt(20261118.75 + 개발 테스트 로그)에서 분리. 인앱/귀책 2개 화면, 사이드바 묶음, 매크로 검색 제거, 외부 팀즈 주석, 마감업무 묶음 제거,\n'
        '        입력·저장값(브라우저 저장소·공유 저장 연결)을 인앱/귀책에 따로 보관.\n'
        '-->\n' % (VERSION, VERSION))
    html = (header +
        '<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        '<meta http-equiv="Content-Security-Policy" content="default-src \'none\';script-src \'unsafe-inline\';style-src \'unsafe-inline\';img-src data:;connect-src \'self\';frame-src about: data:;base-uri \'none\';form-action \'none\'">'
        '<meta name="ginjo-build" content="%s"><title>투입률</title>'
        '<style>%s</style>'
        '<script>try{if(localStorage.getItem("ginjo-theme")==="dark")document.documentElement.classList.add("dark");}catch(e){}</script>'
        '</head><body><aside class="side" id="side"></aside><main class="frames" id="frames"></main>\n'
        '<script type="text/plain" id="inner-src">%s</script>\n'
        '<script>%s</script></body></html>\n') % (VERSION, SHELL_CSS.strip(), inner_enc, js)
    return html

def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8', newline='') as f:
        f.write(text.replace('\n', '\r\n'))

def main():
    ts = make_daily_ts()
    inner = make_inner()
    shell = make_shell(inner, ts)
    write(OUT_DIR + '/템플릿/인앱귀책웹_템플릿.txt', shell)
    for name, full in (('인앱', '인앱전담'), ('귀책', '귀책전담')):
        write(OUT_DIR + '/데일리/%s_데일리_읽기_스크립트.ts' % name,
              ts.replace('__PREFIX__', name).replace('__NAME__', name))
    print('완료', len(shell), '자')

main()
