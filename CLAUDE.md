# work-scripts 작업 규칙 (대화가 압축돼도 여기를 보면 이어갈 수 있음)

> 새 대화를 시작하면 먼저 `이어하기_메모.md`(현재 버전·남은 일)를 읽는다.

@AGENTS.md
> 위 파일은 Claude와 GPT(Codex)가 함께 쓰는 **공동작업 규칙**(분업·교차검토)이다. Orca에서 둘이 함께 작업할 때는 아래 순서보다 AGENTS.md의 브랜치 규칙이 우선한다. 이 PC의 Claude 표기는 **Claude**, 브랜치는 `claude/<작업ID>-<설명>`.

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
4. 시험: `python3 tests/run_all.py` (전부 PASS여야 함). 새 기능은 `tests/test_*.py`에 시험을 추가한다. 시험 자료는 이름을 가린 `tests/fixtures/daily_sanitized.json` (실제 데일리로 새로 만들려면 `tests/make_fixture.py`, 실명 원본은 저장소에 올리지 않음). 화면 시험은 `tests/lib.py`의 `Page`(https://test.local로 서비스, 가짜 공유 폴더 포함) 사용. `state`는 IIFE 안이라 DOM으로 확인.
   정리: `python3 도구/미사용_함수_찾기.py` → 사용처 없는 함수가 0개여야 한다(생기면 지우고 시험).
5. 커밋(마지막에 Co-Authored-By·Claude-Session 줄) → `git pull --rebase origin main` → push
   (단, Orca 공동작업 중이면 자기 브랜치에만 커밋하고 `main` 병합·push는 사용자가 정한다 — AGENTS.md)
6. 두 템플릿을 PC 폴더(C:\Users\yek56\Desktop\투입률\...\템플릿)에 복사
7. 사용자에게: SharePoint 템플릿 덮어쓰기 → 3번 플로우 재실행 → 화면 맨 아래 버전 확인

## 공유 구조 (중요)
- 공유 입력(`현재 입력`) 한도 6만자. 큰 자료는 종류별 파일(`kindWrite(종류)` → 공유데이터 폴더 `종류__*.json` → 플로우 B가 GinjoShared `k_종류` 항목에 담음 → 3번 플로우가 `sharedItems`로 HTML에 주입 → `KIND_HANDLERS`).
- 지금 분리된 종류: devlog, lib(macros·guides·sheets·elist), ext, act, tsnap. 설정 `KIND_SPLIT`(긴조 true, 인앱귀책 false: 분리 플로우가 없어 기존 방식).
- 재직 리스트·품의상신은 별도 항목(`sharedRoster`/`sharedAppr`)이며 초기화는 `clr` 표시(tombstone)로 전파.
- 팀장이 만지면 안 되는 도구는 개발 테스트 로그(비밀번호) 화면 안에 둔다.

## 장기 운영 규칙 (1~3년 쓰는 최종본 기준)
- 공유 입력(`현재 입력`, 6만자)은 "오늘 상태"만. 커지는 자료는 `KSPLIT`(lib·ext·act·tsnap)처럼 종류별 파일로 옮긴다. 새 종류 = `KSPLIT`에 한 줄 + 병합 함수(`mergeXxx(input)`) 재사용.
- 화면이 폴더에서 직접 읽는다(`kindPull`, 45초마다): `공유데이터`의 종류별 최신 파일, `재직리스트`·`품의상신` 최신 파일. 플로우(B·3번)는 보조 경로. 폴더 권한은 사용자가 공유 칩을 한 번 눌러야 복구된다.
- 폴더 파일은 `kindPrune`이 종류마다 최신 8개만 남기고 이틀 지난 것을 하루 한 번 정리한다.
- 종류별 파일은 한 번에 하나씩 100초 간격(`KQ`)으로 쓴다(폴더 트리거가 동시에 들어온 파일을 놓치기 때문). 자동 전송은 조용히(`quiet`), 버튼은 안내를 띄운다.
- 새 버전은 `ver` 종류 파일로 알려 오래된 화면에 새로고침 안내가 뜬다. 버전은 푸터 `html만 YYYYMMDD.N`.
- 상태 점검(개발 화면): 공유 입력 크기, 브라우저 저장 용량(약 5,000,000자), 종류별 수신, 화면 사용 통계(30일). 주의는 개발 로그에도 남는다.
- 날짜별 로컬 키(`ginjo-rt-`, `ginjo-ot-`, `ginjo-changes-` 등)는 저장 함수가 오래된 것을 스스로 지운다. 새 날짜별 키를 만들면 같은 방식으로 정리한다.
- 인앱귀책은 `KIND_SPLIT=false`(build.py가 치환). 폴더 직접 읽기로 플로우 없이 켤 수 있는지는 긴조에서 안정화된 뒤 결정.

## 사용자
- 한국어, Asia/Seoul. 비전문가에게 쉬운 말로, 화면 위치(어느 메뉴 → 어느 칸)까지 구체적으로 안내.
