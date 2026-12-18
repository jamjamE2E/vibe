# CLAUDE.md

이 저장소에서 작업할 때 Claude Code가 참고하는 안내서입니다.

## 프로젝트 개요
**공부일지**: 하루 공부를 기록하는 단일 페이지 웹 앱.
- 공부한 것 기록 (과목 / 내용 / 메모)
- 할 일 체크리스트 (못 끝낸 일은 다음 날로 넘기기)
- 뽀모도로 타이머 (집중 25 / 짧은 휴식 5 / 긴 휴식 15분, 4세트마다 긴 휴식)
- 순공시간: 집중 타이머가 돈 시간이 자동으로 쌓임 + 직접 추가, 과목별 합계, 최근 7일 그래프
- JSON 내보내기/가져오기

## 구조
- `index.html`: 앱 전체 (HTML + `<style>` + `<script>`). 빌드 도구와 외부 라이브러리 없음 (Google Fonts만 사용)
- 서버도 없음. 데이터는 전부 브라우저 `localStorage`에 저장

## localStorage 키
| 키 | 내용 |
|---|---|
| `studylog:v1` | `{ days: { "YYYY-MM-DD": { logs:[{id,subject,text,memo}], todos:[{id,text,done}], sessions:[{id,subject,start,seconds,manual?}] } }, settings:{focus,short,long} }` |
| `studylog:timer` | 타이머 상태 `{ mode, cycle, running, endAt, remaining, segStart }`. 새로고침해도 이어짐 |
| `studylog:subject` | 타이머에서 마지막으로 고른 과목 |

데이터 형식을 바꾸면 키 버전을 올리고(`v2`) 이전 데이터를 옮기는 코드를 추가할 것.

## 동작 규칙
- 타이머는 `endAt`(끝나는 시각) 기준으로 계산해서 탭이 백그라운드여도 정확함
- 집중 시간은 일시정지/리셋/건너뛰기/완료 때 `bank()`가 `sessions`에 기록. 30초 미만은 버림
- 세션은 **시작한 날짜**에 기록됨

## 실행
`index.html`을 브라우저로 열면 끝. 타이머를 테스트할 때는 시간 설정에서 집중을 1분으로 바꾸기.

## 코딩 규칙
- 파일 하나(`index.html`)를 유지하고 의존성은 추가하지 않기
- UI 문구는 한국어
- 사용자 입력은 `esc()`로 이스케이프한 뒤 `innerHTML`에 넣기
- 색은 CSS 변수(`--teal`, `--rule` 등)와 `light-dark()`를 써서 다크 모드 유지
