# 자료조사: AI 에이전트
조사일: 2026-12-22

표기 안내
- 성격: `[조사]` 설문·이용 데이터 / `[측정]` 성능 시험 / `[전망]` 예측·계획 / `[사실]` 공식 문서·보도
- `(원문 미확인)`: 원 발표를 직접 열지 못하고 언론 보도나 검색 결과로만 확인한 항목
- 영어 자료의 한국어 표현은 조사자 번역

## 사실 목록

R1. [사실] AI 에이전트는 목표를 이루기 위해 스스로 추론하고 행동하며 상황에 맞춰 조정하는 AI다. 챗봇은 개별 질문에 답하고, 에이전트는 여러 단계의 추론과 행동으로 목표를 추구한다. 예: 챗봇은 계좌 잔액을 알려 주고, 에이전트는 이상 지출을 감지해 먼저 알리거나 이체 같은 작업까지 할 수 있다.
    - 분류: 정의
    - 출처: Microsoft Learn, What is an AI agent?, 2026-07-03 업데이트, https://learn.microsoft.com/en-us/training/modules/develop-ai-enabled-apps-using-github-copilot-sdk/2-what-ai-agent

R2. [사실] 앤트로픽은 정해진 코드 경로대로 움직이는 시스템을 '워크플로', AI가 작업 과정과 도구 사용을 스스로 이끄는 시스템을 '에이전트'로 구분한다.
    - 분류: 정의
    - 출처: Anthropic, Building effective agents, 2024-12-19, https://www.anthropic.com/engineering/building-effective-agents

R3. [사실] 에이전트는 '다음에 할 일 판단 → 도구 호출 등 행동 → 결과 확인'을 반복한다. 목표를 달성하거나 중단 조건에 닿으면 멈춘다. 핵심 능력은 추론·계획, 도구 사용, 기억·맥락 유지, 반복 실행이다.
    - 분류: 작동 방식
    - 출처: Microsoft Learn, What is an AI agent?, 2026-07-03 업데이트, https://learn.microsoft.com/en-us/training/modules/develop-ai-enabled-apps-using-github-copilot-sdk/2-what-ai-agent

R4. [사실] 에이전트가 외부 서비스를 쓰는 방식은 크게 두 가지로 소개된다. API 연동은 서비스 시스템에 직접 명령을 보내고, CUA는 AI가 사람처럼 화면을 보며 클릭·입력한다. 기사는 API가 더 빠르고 저렴하며 안전하고, CUA는 외부 사이트로 확장하기 좋다고 설명한다.
    - 분류: 작동 방식
    - 출처: 전자신문, 네이버·카카오, AI 에이전트 내달 출격…API·CUA 병행해 안전성 강화, 2026-11-23, https://www.etnews.com/20261123000279

R5. [사실] 네이버가 2026년 12월 16일 개인용 AI 에이전트 '버드'를 전용 앱으로 출시했다. 예약 가능 시간 조회, 캘린더 등록, 항공권 가격 추적 등을 한다. 결제·예약 확정·로그인 같은 핵심 단계는 이용자의 최종 승인을 거친다. 대상은 만 19세 이상 본인 인증 회원이며, 친구 초대 방식으로 순차 확대한다.
    - 분류: 배경, 사례
    - 출처: 천지일보, 네이버 '버드' vs 카카오 '카나나'… AI 에이전트 경쟁 본격화, 2026-12-16, https://www.newscj.com/news/articleView.html?idxno=3458072
    - 출처(출시일): 연합뉴스(한민족센터 게재), 'AI 비서' 경쟁 가열…빅테크 상륙 속 네이버 '버드' 내일 출시, 2026-12-15, https://www.koreancenter.or.kr/news/articleView.html?idxno=1454580

R6. [사실] 정부의 대국민 AI 서비스 '모두의 AI'가 2026년 12월 15일 정식 출시됐다. SKT 에이닷올은 공공 증명서 발급과 KTX 승차권 예매를, 카카오 '톡톡박사'는 KTX 조회·예매, 한글 문서 편집, 공공시설 예약 등을 지원한다고 소개됐다(기능은 출시 전날 기사 기준).
    - 분류: 배경, 사례
    - 출처(기능): 지디넷코리아, '모두의 AI' 15일 출시…전화·카톡·TV로 국산 AI 쓴다, 2026-12-14, https://zdnet.co.kr/view/?no=20261214093006
    - 출처(출시): 연합뉴스(한민족센터 게재), 2026-12-15, https://www.koreancenter.or.kr/news/articleView.html?idxno=1454580

R7. [전망] 카카오는 AI 에이전트 '하츠'(옛 이름 '카나나 스페이스')를 내년(2027년) 정식 출시할 예정이다.
    - 분류: 전망
    - 출처: 뉴데일리, 훌쩍 다가온 AI 에이전트 시대, 네카오 과제는 '토큰 값', 2026-12-21, https://biz.newdaily.co.kr/site/data/html/2026/12/21/2026122150147.html

R8. [조사] 오픈AI 기업 고객의 Codex와 ChatGPT 합산 출력 토큰 중 64%가 Codex(코딩 등 작업용 에이전트)에서 나왔다(2026년 6월 기준). 버진 애틀랜틱 엔지니어링 팀은 2주 걸리던 낡은 코드 정리를 30분 만에 끝냈다고 소개됐다. 자사 고객 데이터와 자사 발표 사례다.
    - 분류: 사례, 숫자
    - 출처: OpenAI, 기업의 AI 활용 분석 게시물(How enterprises put AI to work), 2026-08-12, https://openai.com/ko-KR/index/how-enterprises-put-ai-to-work/

R9. [조사] 국내 재직자 중 AI 에이전트를 실제 업무에 적용하고 있는 사람은 17%다. 'AI 에이전트를 이해한다'는 응답은 61%였지만, 정확한 정의(목표 기반 자율 실행형 시스템)를 고른 사람은 전체로 환산하면 약 32%였다. 조사: 2026년 5월, 국내 기업·공공기관 재직자 1,750명.
    - 분류: 숫자
    - 출처: 삼성SDS, 기업 생성형 AI 활용 서베이 2편(AI Agent 인식 및 활용 현황), 2026-08-05, https://www.samsungsds.com/kr/insights/enterprise-genai-usage-survey_part2.html

R10. [조사] 같은 조사에서 AI 에이전트 도입 시 우려 1위는 '사내 정보 및 개인정보 유출'(52%)이었고, 비용 부담이 40%였다(1~3순위 합산). 조사: 2026년 5월, 국내 재직자 1,750명.
    - 분류: 숫자, 한계
    - 출처: 삼성SDS, 위와 같은 자료, 2026-08-05, https://www.samsungsds.com/kr/insights/enterprise-genai-usage-survey_part2.html

R11. [조사] 한 개 이상 부서·기능에서 AI 에이전트를 확대 적용 중인 대기업 비율은 1년 사이 27%에서 40%로 올랐다. 규모가 작은 조직은 22%로 제자리였다. 조사: 맥킨지, 2026년 5월 4일~6월 8일, 97개국 1,719명 온라인 응답. (맥킨지 원문 미확인, 아래 보도로 확인)
    - 분류: 배경, 숫자
    - 출처: IDM, Agent Use Follows Industry Value, Not Hype, 2026-08-27, https://idm.net.au/node/15761
    - 원 보고서: McKinsey, The state of AI in 2026: On the road to ROI, 2026-08, https://www.mckinsey.com/capabilities/quantumblack/our-insights/the-state-of-ai

R12. [조사] 미국 성인의 68%가 주 1회 이상 개인적인 일에 AI 에이전트를 쓴다고 답했다. 반면 절반은 에이전트가 자기 신용카드 정보로 결제하는 것이 불편하다고 했다. 조사: SEON 의뢰·Researchscape 수행, 2026년 10월 2~6일, 미국 성인 2,026명 온라인(±3%p). SEON이 의뢰한 기업 조사다.
    - 분류: 숫자
    - 출처: Stacker(SEON 작성), Survey: Most Americans use AI agents every week, but half won't let one use their credit card, 2026-12-14, https://stacker.com/stories/ai/survey-most-americans-use-ai-agents-every-week-half-wont-let-one-use-their-credit-card

R13. [측정] 실제 컴퓨터 작업을 시험하는 OSWorld에서 AI 에이전트의 성공률은 약 12%에서 66.3%로 올랐다. 사람 기준치는 72.35%다. 보고서는 에이전트가 정형화된 시험에서 여전히 3번 중 1번꼴로 실패한다고 정리했다.
    - 분류: 숫자, 한계
    - 출처: Stanford HAI, The 2026 AI Index Report(Technical Performance), 2026년(페이지에 날짜 표기 없음), https://hai.stanford.edu/ai-index/2026-ai-index-report/technical-performance
    - 출처('3번 중 1번'): https://hai.stanford.edu/ai-index/2026-ai-index-report

R14. [사실] 에이전트는 자율적으로 움직이는 만큼 비용이 더 들고, 작은 오류가 쌓여 커질 수 있다. 앤트로픽은 격리된 환경에서 충분히 시험하고 안전장치를 두라고 권한다.
    - 분류: 한계
    - 출처: Anthropic, Building effective agents, 2024-12-19, https://www.anthropic.com/engineering/building-effective-agents

R15. [사실] '프롬프트 인젝션'은 에이전트가 읽는 내용에 악성 지시를 숨겨 두는 공격이다. 오픈AI가 든 예에서는 부재중 답장을 부탁받은 에이전트가 메일 속 숨은 지시를 따라 CEO에게 사직서를 보낸다. 오픈AI는 이 문제가 완전히 '해결'될 가능성은 낮다고 밝혔다.
    - 분류: 한계
    - 출처: OpenAI, 챗GPT 아틀라스 프롬프트 인젝션 방어 게시물, 2025-12-22, https://openai.com/index/hardening-atlas-against-prompt-injection

R16. [사실] 오픈AI가 권하는 이용자 수칙은 세 가지다. 필요 없으면 로그인하지 않은 상태로 쓰기, 구매·메일 발송 전 확인 요청을 꼼꼼히 보기, 지시는 좁고 구체적으로 하기.
    - 분류: 한계(주의점)
    - 출처: OpenAI, 위와 같은 게시물, 2025-12-22, https://openai.com/index/hardening-atlas-against-prompt-injection

R17. [사실] 미국·호주·캐나다·뉴질랜드·영국의 사이버보안 기관이 함께 낸 지침은 에이전트를 위험이 낮고 민감하지 않은 작업에 쓰고, 민감한 데이터에 제한 없는 접근 권한을 주지 말라고 권한다. 영향이 크거나 되돌리기 어려운 행동은 사람이 승인해야 한다고 본다.
    - 분류: 한계(주의점)
    - 출처: 캐나다 사이버보안센터, Joint guidance on the careful adoption of agentic AI services, 2026-05-01 발표(발표일·참여국은 검색 결과로 확인, 페이지 수정일 2026-12-11), https://cyber.gc.ca/en/news-events/joint-guidance-careful-adoption-agentic-artificial-intelligence-services

R18. [사실] 송경희 개인정보보호위원장은 이용자가 시킨 일에 필요한 범위까지는 동의가 있었다고 볼 수 있지만, 그 범위를 넘어 개인정보에 접근하면 문제가 될 수 있다고 말했다. 개인정보위는 AI 에이전트 가이드라인을 2026년 12월 중 공개할 계획이라고 밝혔다. 조사일까지 공개됐다는 보도는 찾지 못했다.
    - 분류: 한계(주의점), 전망
    - 출처: 뉴시스, 송경희 개보위원장 "예약 맡긴 AI, 최소 정보만 써야"…AI에이전트·안경 지침 나온다, 2026-12-07, https://newsis.com/view/NISX20261207_0003898871

R19. [전망+조사] 기업의 약 4분의 3이 2년 안에 에이전트형 AI를 도입할 계획이라고 답했다. 그런데 에이전트를 관리할 성숙한 체계를 갖췄다는 기업은 21%뿐이었다. 앞의 수치는 '계획', 뒤의 수치는 '현재 상태'다. 조사: 딜로이트, 2025년 8~9월, 24개국 비즈니스·IT 리더 3,235명.
    - 분류: 전망, 한계
    - 출처: Deloitte, State of AI 보고서 보도자료, 2026-01-21, https://www.deloitte.com/us/en/about/press-room/state-of-ai-report-2026.html

R20. [전망] 가트너는 2027년 말까지 에이전트형 AI 프로젝트의 40% 이상이 비용 증가와 불분명한 사업 가치 때문에 취소될 것으로 내다봤다. 기존 챗봇 등을 에이전트로 이름만 바꿔 파는 '에이전트 워싱'도 지적했다. 2025년 6월에 나온 전망이며 실제 결과가 아니다. (가트너 원문 미확인, 로이터 보도로 확인)
    - 분류: 전망, 한계
    - 출처: Reuters(The Star 게재), Over 40% of agentic AI projects will be scrapped by 2027, Gartner says, 2025-06-25, https://www.thestar.com.my/tech/tech-news/2025/06/25/over-40-of-agentic-ai-projects-will-be-scrapped-by-2027-gartner-says

## 서로 다른 주장

1. 얼마나 쓰고 있나: 조사마다 묻는 대상과 기준이 달라 한 그래프에 나란히 비교하면 안 된다.
   - 한국 재직자의 업무 활용 17% (R9, 개인 응답, 2026년 5월)
   - 미국 성인의 주 1회 이상 개인 용도 이용 68% (R12, 개인 응답, 2026년 10월)
   - 한 개 이상 기능에서 확대 적용 중인 대기업 40% (R11, 조직 기준, 2026년 5~6월)
2. OSWorld의 시작 수치: 같은 AI 인덱스 안에서 본문은 '약 12%에서 66.3%로'라고 쓰고, 검색 결과에 나온 차트 설명은 '2024년 약 5%에서 2025년 66.3%로'라고 쓴다. 본문의 12% → 66.3%를 쓰되 시작 연도는 적지 않는 편이 안전하다.
3. 딜로이트 74%: 보도자료는 2년 내 '도입 계획'(약 4분의 3)으로 쓴다. 삼성SDS 글은 이를 '2027년까지 74%가 도입할 것으로 전망'으로 옮겼다. 현재 도입률로 쓰면 안 된다.
4. 카카오 에이전트 출시 시점: 12월 15일 연합뉴스는 '이르면 내주 공개'가 유력하다고 했고, 12월 21일 뉴데일리는 '내년 정식 출시 예정'이라고 했다. 공개와 정식 출시를 구분한 것일 수 있으나 확인하지 못했다. R7은 최신 기사를 따랐다.

## 조사 메모

- 원문을 열지 못한 것: 맥킨지 보고서(웹·PDF 모두 응답 없음), 가트너 보도자료 전체(403), 미국 NSA·호주 사이버보안센터의 공동 지침 페이지(403), AI 인덱스 2장 PDF(본문 추출 실패, 웹 페이지로 대신 확인).
- 가트너의 AI 에이전트 지출 전망은 검색 결과마다 수치가 크게 달랐다(2026년 2,065억 달러와 300억 달러). 집계 범위가 다른 것으로 보이나 원문을 열지 못해 사실 목록에서 뺐다.
- 찾지 못한 것: 국가 통계 수준의 국내 AI 에이전트 이용률, 버드·모두의 AI 출시 후 이용자 수, 대학생·사회초년생만 따로 조사한 에이전트 이용률.
- 기업이 낸 자료(R8 오픈AI, R9·R10 삼성SDS, R12 SEON)는 자사 사업과 관련이 있으므로 카드에 조사 주체를 함께 적는 것이 좋다.
- R2·R14(2024-12), R15·R16(2025-12-22), R20(2025-06)은 1년이 됐거나 넘은 자료다. 개념 설명과 전망 용도로만 넣었다.
- 카드별 추천: 왜 지금 R5·R6·R11 / 정의 R1·R2 / 작동 방식 R3·R4 / 사례 R5·R6·R8 / 숫자 R9·R12·R13 / 한계·주의점 R13·R15·R16·R17·R18 / 전망 R19·R20
