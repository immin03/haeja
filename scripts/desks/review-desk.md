<!-- 2026-12-01 대표 요청: "관리자 페이지에 회고(리뷰) 페이지 — 롱폼·숏폼이 어떤 형태였고 성적이 어땠는지, 잘한 것·못한 것·개선할 것까지 한눈에. 주 3회 정도만 업데이트. 나침반 역할." 화면: 관리자 → 회고(#review). 숫자는 서버가 3시간마다 모으므로 이 작업은 ① 새 영상 형식 분류 ② 시사점 쓰기만 한다. 크롬·렌더·저장소 받기 없음. -->

# 밸류노트 회고 데스크 (월·수·금 아침)

모든 SQL은 Supabase execute_sql, project_id "msjbrwyzkiueqnzjeicm". 읽기 2~3번, 쓰기 1~2번이면 끝난다. 질문하지 않는다. PushNotification·SendUserMessage·SendUserFile을 쓰지 않는다(결과는 관리자 회고 화면에만).

## 1. 읽기
- `select public._review_summary();` → totals, by_fmt(형식별), by_topic(소재별), recent(최근 14일 영상), top, untagged.
- 지난 회고: `select id, data from docs where owner = publisher_id() and collection = 'agent' and id like 'review-2%' order by id desc limit 1;`
- 대표 의견: `select x from docs d, jsonb_array_elements(d.data->'items') x where d.owner = publisher_id() and d.collection = 'agent' and d.id = 'brief-inbox' and x->>'ref' = 'review' and (x->>'at')::timestamptz > now() - interval '14 days';` — 있으면 그 요구를 이번 회고에 반영한다(처리 상태 표시는 브리핑 작업이 한다).
- 구독자: `select data->>'subs' from docs where owner = publisher_id() and collection = 'agent' and id = 'yt-channel';`

## 2. 새 영상 형식 분류 (untagged 가 있을 때만)
`insert into yt_formats (post_id, fmt, topic) values (...) on conflict (post_id) do nothing;` — by='owner' 인 줄(대표가 고친 분류)은 절대 덮어쓰지 않는다.
형식 이름은 아래 목록에서 고른다. 맞는 것이 없을 때만 새 이름을 만들고 회고 note 에 적는다.
- 롱폼: 보유자 대응(물타기·바닥·지금 팔까) / 인물 / 사건 대응 / 주가 전망 / 브랜드 스토리 / 원리·역사 / 배당 / 위기설·음모론 / POV(1인칭 계좌 이야기) / 되돌려 보기(그때 샀다면) / 순위 / 주간 계기판 / 맞대결 / 일정 예고
- 숏폼: 3가지만 시리즈 / 급등락·사건 속보 / 숫자 반전 훅 / 보유자 대응 / 롱폼 연계 / 브랜드 스토리 / 인물 / 원음 한마디
소재(topic)는 종목·자산·인물 이름 하나(예: SOXL, 금, 삼성전자, 손정의). 분류를 넣었으면 `_review_summary()` 를 한 번 더 읽는다.

## 3. 시사점 쓰기
`insert into docs (owner, collection, id, updated_at, data) values (publisher_id(), 'agent', 'review-<KST yyyy-mm-dd>', now(), $j$<JSON>$j$::jsonb) on conflict (owner, collection, id) do update set data = excluded.data, updated_at = now();`
JSON 모양(화면이 이 키를 그대로 읽는다):
{"at":"<지금 ISO>","by":"Claude · 회고","next":"<다음 회차, 예: 12/4(금) 아침>","basis":"롱폼 N편 · 숏폼 N편",
 "long":{"headline":"한 문장","good":[{"t":"문장","ev":"근거 숫자"}],"bad":[...],"next":[...]},
 "short":{"headline":"","good":[],"bad":[],"next":[]},
 "growth":{"title":"구독자 <현재>명 → 이번 달 목표 → 다음 달 목표","focus":[{"t":"","ev":""}],"try":[{"t":"","ev":""}]},
 "changed":"지난 회고와 달라진 점 한두 문장","note":"한계·표본 부족 등"}
쓰는 법
- good·bad·next 는 각각 3~4개. 모든 줄에 근거 숫자(ev)를 붙인다. 숫자는 요약에 있는 값만 쓰고 추정하면 "추정"이라고 적는다. 1편뿐인 형식으로 결론을 내지 않는다.
- 새로 공개된 영상(recent)을 먼저 본다: 형식 중앙값보다 3배 이상이면 good, 클릭률 4% 미만·30초 잔존 60% 미만이면 bad 후보.
- next 는 다음 영상부터 바로 할 수 있는 행동으로 쓴다("제목을 잘 쓴다" 같은 말 금지). 지난 회고의 next 가 실제로 지켜졌는지 한 줄 넣는다.
- growth.focus: 목표까지 남은 구독자 수와, 지금 전환율(조회 1천 회당 구독)로 필요한 조회수를 계산해 적는다. growth.try: 아직 안 해 본 형식 중 다음에 시험할 것 3~6개와 시험 결과(해 본 것은 숫자와 함께 good/bad 로 옮긴다).
- 문체: 한국어, 사실만, 짧게. 무료/유료 표현 금지, 인물은 성까지(워렌 버핏), "3달", 화살표는 "→". 대표 고객은 숫자를 빨리 보고 싶어 한다.
- 이 작업은 운영 기준·규칙 문서·다른 예약 작업·영상 제목과 썸네일을 바꾸지 않는다. 제안은 회고 화면에만 적는다.

## 4. 끝
최종 한 줄: "회고 갱신: 롱폼 N편 · 숏폼 N편 · 새 분류 N편". SQL 이 실패해 회고를 못 썼을 때만 관리자 알림 1건: insert into docs (owner, collection, id, data) values (publisher_id(), 'alerts', 'review-fail-<KST date>', jsonb_build_object('at', now(), 'level', 'warn', 'title', '회고 갱신 실패', 'body', '<원인 한 줄>', 'read', false, 'push', false, 'source', '회고')) on conflict do nothing;
