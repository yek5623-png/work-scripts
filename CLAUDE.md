# work-scripts 작업 규칙 (대화가 압축돼도 여기를 보면 이어갈 수 있음)

## 구성
- 긴조 화면 원본: `긴급조치_투입률/템플릿/긴조웹_템플릿.txt` (CRLF, 단일 HTML 템플릿)
- 인앱귀책 화면: 위 원본에서 `도구/build_인앱귀책.py`로 생성 → `인앱귀책_투입률/템플릿/인앱귀책웹_템플릿.txt`. 직접 고치지 않는다.
  (실제 작업용 사본: /home/claude/work/build.py. 같은 파일이므로 둘 다 갱신)
- 데일리 읽기 스크립트: `긴급조치_투입률/데일리/데일리_읽기_스크립트.ts` (Office Scripts)
- 플로우(Power Automate)는 저장소에 없음. 설명 문서: `긴급조치_투입률/*플로우설정.txt`, `공유데이터_식모음.txt`

## 변경할 때 순서
1. 긴조 원본 수정 (인앱귀책도 같이 반영되는 게 기본. 사용자가 "긴조만"이라고 하면 build.py에서 제외)
2. 버전 올리기: build.py의 VERSION과 푸터 문자열 `html만 20261201.N` (긴조 원본 안 푸터도) 같이
3. `python3 build.py` → 인앱귀책 템플릿 생성
4. Playwright로 시험 (file:// 대신 `pg.route('https://test.local/**')`로 서비스, `sessionStorage 'ginjo-devun'='1'`로 개발 화면 열기, `state`는 IIFE 안이라 DOM으로 확인)
5. 커밋(마지막에 Co-Authored-By·Claude-Session 줄) → `git pull --rebase origin main` → push
6. 두 템플릿을 PC 폴더(C:\Users\yek56\Desktop\투입률\...\템플릿)에 복사
7. 사용자에게: SharePoint 템플릿 덮어쓰기 → 3번 플로우 재실행 → 화면 맨 아래 버전 확인

## 공유 구조 (중요)
- 공유 입력(`현재 입력`) 한도 6만자. 큰 자료는 종류별 파일(`kindWrite(종류)` → 공유데이터 폴더 `종류__*.json` → 플로우 B가 GinjoShared `k_종류` 항목에 담음 → 3번 플로우가 `sharedItems`로 HTML에 주입 → `KIND_HANDLERS`).
- 지금 분리된 종류: devlog, lib(macros·guides·sheets·elist), ext, act, tsnap. 설정 `KIND_SPLIT`(긴조 true, 인앱귀책 false: 분리 플로우가 없어 기존 방식).
- 재직 리스트·품의상신은 별도 항목(`sharedRoster`/`sharedAppr`)이며 초기화는 `clr` 표시(tombstone)로 전파.
- 팀장이 만지면 안 되는 도구는 개발 테스트 로그(비밀번호) 화면 안에 둔다.

## 사용자
- 한국어, Asia/Seoul. 비전문가에게 쉬운 말로, 화면 위치(어느 메뉴 → 어느 칸)까지 구체적으로 안내.
