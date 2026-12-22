# day6: 스킬, 서브에이전트, 훅, claude -p 일괄 처리

## 설문 응답 일괄 분류 (`classify_responses.ps1`)

`응답` 폴더의 txt 파일을 `claude -p`로 하나씩 분류·요약해서 CSV 하나로 모은다. Windows PowerShell 5.1 기준.

```powershell
.\classify_responses.ps1 -Limit 3      # 먼저 앞에서 3개만 시험
.\classify_responses.ps1               # 전부 처리 -> 응답_분류.csv
.\classify_responses.ps1 -Folder "D:\설문\응답" -Output 결과.csv
.\classify_responses.ps1 -Categories "만족,불만,건의,기타" -Model sonnet
```

| 옵션          | 기본값                     | 뜻                          |
| ------------- | -------------------------- | --------------------------- |
| `-Folder`     | `.\응답`                   | txt 파일이 있는 폴더        |
| `-Output`     | `.\응답_분류.csv`          | 결과 CSV                    |
| `-Categories` | `칭찬,불만,질문,제안,기타` | 이 중 하나로만 분류         |
| `-Model`      | `haiku`                    | 더 정확하게 하려면 `sonnet` |
| `-Limit`      | `0` (전부)                 | 앞에서 N개만 처리           |

- 결과 열: `파일, 분류, 요약, 상태`. 상태는 `완료`, `빈 파일`, `실패: 이유` 중 하나
- 한 건씩 바로 저장한다. 다시 실행하면 완료된 파일은 건너뛰고 실패한 파일만 다시 처리한다
- CSV는 BOM 있는 UTF-8이라 엑셀에서 한글이 깨지지 않는다
- 정해 둔 분류 밖의 답이 오면 `실패`로 남긴다

**Windows PowerShell 5.1에서 주의할 점** (스크립트에 반영함)

- 외부 프로그램 인자 안의 큰따옴표가 지워진다. 그래서 지시문은 인자가 아니라 표준입력으로 넘긴다
- 파이프로 넘기는 글자의 인코딩(`$OutputEncoding`)을 UTF-8로 바꾸지 않으면 한글이 `?`로 바뀐다

### 검증 (2026-12-22)

- 응답 30개(`응답/01.txt`~`30.txt`)는 실습용으로 만든 가상 설문 응답이다
- 결과: 불만 9, 칭찬 8, 질문 6, 제안 5, 기타 1, 빈 파일 1
- 무작위 3개(03, 27, 29)를 원본과 대조해 모두 맞았다
- 애매한 경우: 17번("헷갈렸어요… 표가 있으면 좋겠습니다")은 `질문`으로 분류됐다. `불만`이나 `제안`이 더 맞다

## IT 뉴스 아침 보고서

- 스킬: `.claude/skills/it-news/SKILL.md` (`/it-news`로 바로 실행)
- 예약 실행: `run_daily.ps1`. 작업 스케줄러 "IT뉴스 아침보고서"가 매일 09:30에 실행하고, 다 만든 보고서를 브라우저로 띄운다
- 결과: `reports/it_news_YYYY-MM-DD.html`, 실행 기록 `run.log`

## 카드뉴스 (`/cardnews 주제`)

- 스킬: `.claude/skills/cardnews/SKILL.md`. 자료조사(researcher) → 핵심 메시지 → 8장 문구 → 팩트체크(fact-checker) → HTML 디자인 → PNG 저장
- 이미지 저장: `cardnews/render.py` (Playwright 필요: `pip install playwright` 후 `python -m playwright install chromium`)
- 결과: `cardnews/YYYY-MM-DD-주제/` (예: `cardnews/2026-12-22-AI-에이전트/card01~08.png`)
- GitHub 이슈로 주문: 저장소의 New issue → "카드뉴스 주문" 양식. 워크플로는 GitHub 규칙상 저장소 최상위 `.github/workflows/cardnews.yml`에 있다

## 서브에이전트 (`.claude/agents/`)

| 이름             | 하는 일                                     | 도구                   |
| ---------------- | ------------------------------------------- | ---------------------- |
| `skill-reviewer` | 스킬을 검토하고 고칠 점을 보고              | Read, Glob, Grep, Bash |
| `code-reviewer`  | 웹앱 코드 리뷰 (보고만, 수정은 메인 Claude) | Read, Glob, Grep       |
| `tester`         | 실제로 실행해서 동작 확인                   | Read, Glob, Grep, Bash |
| `researcher`     | 카드뉴스 자료조사 (출처 붙은 사실 목록)     | WebSearch, WebFetch, Read, Write |
| `fact-checker`   | 카드뉴스 문구를 원문과 대조해 판정          | WebSearch, WebFetch, Read, Write |

## 훅 (`.claude/settings.json`)

| 언제                                       | 하는 일                                                                                |
| ------------------------------------------ | -------------------------------------------------------------------------------------- |
| 파일을 고친 직후 (PostToolUse: Write/Edit) | Prettier로 코드 모양 정리. day6 안의 html·css·js·ts·json·md·yaml만 (`hooks/format.js`) |
| 작업이 끝났을 때 (Stop)                    | 윈도우 알림 "작업 끝" + 소리 (`hooks/notify.ps1`)                                      |
| 확인이 필요할 때 (Notification)            | 윈도우 알림 "확인 필요"                                                                |

`/hooks`에서 확인하거나 끌 수 있다.
