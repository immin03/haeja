# The Emperor's Diary (EN) — 영어 쇼츠 하루 3편 제작·게시 절차

## ★★ 2026-12-28 대표 결정 — 영어 쇼츠 주 4편 + API 업로드 (이 절이 아래 모든 편수·시각·업로드 방법 표현보다 우선)
- 대표 12/28 01:33 "영어 쇼츠도 똑같은 스타일로" / "쇼츠도 똑같이 규칙 바꾸고". 한국 쇼츠 12/28 규칙(../TEMPLATE.md '★ 현재 게시 규칙'의 12/28 칸)을 영어에도 그대로 적용한다.
- 편성: **주 4편, 미국 동부 일·월·목·금 19:00 = KST 월·화·금·토 09:00 = publish_at `<날짜>T00:00:00Z`(UTC 월·화·금·토)**. 21:47·01:47·08:47 칸은 더 채우지 않는다. 하루 1편 상한(ed_posts_daily_cap)은 그대로.
- 재고 규칙: 공개 전(scheduled_at > now, paused 아님) reel_en 이 **4편 이상이면 새로 만들지 않는다**(12/28 현재 enc40~51 12편 = 1/16분까지 참). 3편 이하일 때만 다음 빈 칸부터 채운다. 한 번 실행에 최대 4편.
- 기획(한국과 동일): 검증된 큰 주제만(사람·무례·가족·나이 듦·돈·후회·미루기), 같은 소재 묶음 14일 금지, 40초 단정형·80초 N가지 우선(history형 4편 중 최대 1편), 첫 3초에 제목 낭독 금지·1.5초 안에 첫 컷 전환, 할 일+엔딩 7초 이하(엔딩 3초 이하), 화면 밝기 평균 70 목표·자막 받침, 소리 −14 LUFS, 표지 그림 30일 재사용 금지. 렌더 도구가 못 하는 항목은 실행 기록에 '미적용'으로 적는다.
- 제목·설명: 제목에 #Shorts 금지. 설명·고정 댓글에 "every day" 를 쓰지 않는다 → "every week" / "four times a week". 한국 채널·번역 언급 금지(독립 채널)는 그대로.
- ★ 업로드는 API 로 한다(크롬 스튜디오 업로드는 12/17부터 멈춰 폐기): `ED_KEY=<app_config ed_yt_long_key> en/yt_up_en.sh <id> docs/emperor/en/<id>_reels.mp4 meta_<id>.json docs/emperor/en/cover_<id>.jpg` — meta = {"title","description"(ed_posts.ig_caption),"tags"(images.yt_tags),"publish_at"}. Supabase 함수 ed-yt-en(youtube_account id=3, 채널 UCRvSvKOjbsEXKY03TCP9I1w 확인 뒤에만 올림). 마지막 줄 `VIDEO_ID=` 를 ed_posts.yt_video_id 에 적는다. 이미 yt_video_id 가 있는 편은 다시 올리지 않는다.
- 매 실행 첫 일: yt_video_id 가 없고 scheduled_at 이 7일 안인 reel_en 을 전부 위 명령으로 올린다(유튜브 API 하루 한도 때문에 한 번에 최대 4편). 실패하면 PushNotification "영어 쇼츠 업로드 실패: <id> <원인>".
- scheduled_at 을 여러 편 한꺼번에 옮길 때는 daily_cap 트리거가 중간 상태를 막는다 → 먼저 전부 +500일로 밀고 나서 새 시각을 넣는다.
- 고정 댓글(yt_comment_status 'pin_pending')은 스튜디오에서만 고정할 수 있어 집 PC 크롬 작업 몫이다. 크롬이 없으면 건너뛴다(업로드를 막지 않는다).

대표 결정: 2026-11-11 15:26 KST "쇼츠 전부 배포해, 일 3회 또는 4회 너가 판단해서, 최대한 사람들 많이 보는 시간대에" → 하루 3편.
첫 편 en05b(JjXKNtvMzsc, 11/11 15:30 공개)가 기준 완성본이다. 글꼴·구성·길이는 이 편과 똑같이 만든다(대표 15:11 "롱폼 스타일과 폰트 맞춰서").
채널: The Emperor's Diary, @EmperorsDiary-en (UCRvSvKOjbsEXKY03TCP9I1w). 독립 채널로 보이게 한다 — 제목·설명·고정 댓글·링크에 한국 채널, 번역판, 한국어판 같은 말을 절대 쓰지 않는다(대표 15:04).

★ 2026-11-13 21:57 대표 "자막이 너무 작게 보여, 텍스트 전부 키워": 영어 쇼츠 글자 크기를 render_ed.py(ED_LANG=en)에서 키움 — 자막 56→72, 위 제목 줄 40→54, 큰 글 84→94, 인용 72→86, 훅 84→98, 표식 34→44. 넘치는 줄은 자동으로 그 줄만 줄인다. 엔딩 화면은 기준(en05b) 그대로(출고 검수 비교 때문).

## ★ 2026-11-27 대표 결정 — 영어 쇼츠 하루 1편 (이 절이 아래 모든 '하루 2편·3편'·칸 표현보다 우선)
- 대표 11/27 13:04 "쇼츠를 하루 한 편으로 줄이는 건 나도 동의해. 영어든 한국어든". 이미 예약된 12/8분(enc30, 미국 동부 12/07)까지는 그대로 나간다.
- 새 칸: **미국 동부 하루 1편, 21:47 KST(동부 07:47)** — 12/08 21:47 부터. 01:47·08:47 칸은 새로 채우지 않는다.
  근거(11/17 이후 공개분 조회 중앙값, KST 칸별): 21:47 = 35회(8편) · 08:47 = 32회(7편) · 01:47 = 13회(3편). 표본이 작아 12/14에 다시 비교.
- 빈 칸 셈: 21:47 칸에 reel_en 행이 없고, 그 미국 동부 날짜에 paused 아닌 reel_en 이 0편일 때만 만든다. DB 트리거 ed_posts_daily_cap(cap 1)과 authentic_check.py(PER_DAY_ONE_FROM: EN 2026-12-08~)가 2번째 편을 거부한다.
- 한 회차에 2편 안팎(녹음 1회에 묶어서) — 예약이 이미 열흘 넘게 앞서 있으므로 더 당기지 않는다.

## 게시 시각 (미국 동부 시청 시간대)
| 칸 | 한국 시각 | 미국 동부 |
|---|---|---|
| 아침 | 21:47 (D) | 07:47 |
| 점심 | 01:47 (D+1) | 11:47 |
| 저녁 | 08:47 (D+1) | 18:47 |
제작 작업이 D 날 낮에 세 편을 만들고, 업로드 작업이 D 날 저녁 전에 세 편을 스튜디오 예약 게시로 올린다.

## ★ 2026-11-23 대표 결정 — 영어 게시 시각 21:47·01:47 (이 절이 아래 모든 시각 표현보다 우선)
- 하루 2편 칸을 **21:47(D)·01:47(D+1) KST = 미국 동부 07:47·11:47(서부 04:47·08:47)** 로 바꾼다. 08:47(동부 18:47) 칸은 새로 채우지 않는다.
- 근거(11/11~11/22 공개 33편 누적 조회 중앙값, 동부 시각별): 11:47 = 80회(9편) · 07:47 = 62회(9편) · 15:47 = 58회(5편) · 18:47 = 36회(9편). 저녁 칸이 4개 칸 중 가장 낮다. 표본이 작고 주제 영향이 섞여 있어 12/14에 다시 비교한다.
- 이미 예약된 08:47 편(12/02까지)은 그대로 둔다. 새 칸 배정은 12/03 이후 빈 칸부터: 21:47(D)·01:47(D+1), 둘 다 미국 동부 같은 날이라 하루 2편 상한(트리거·authentic_check)과 맞는다.
- 빈 칸 셈: 창(D 21:00 ~ D+1 12:00)에 paused 아닌 편이 2편이면 만들지 않는다(창은 그대로).

## ★ 2026-11-21 대표 결정 — 포맷 순환 (이 절이 아래 절보다 우선)
- 하루 2편 유지(한국 채널도 11/21부터 2편). 새로 만드는 편은 TEMPLATE.md '★ 포맷 순환' 표에서 포맷을 고른다 — 바로 앞뒤 편과 다른 포맷, 7일 40% 이하. 길이·구성·제목 틀·엔딩은 그 포맷 줄을 따른다(quote 만 아래 en05b 구조). 영어 제목 틀은 같은 뜻으로 영어답게 (history: "What Marcus Aurelius Did When …", list: "N Things to NEVER …", viewer: "A Viewer Asked: …").
- ed_posts.images.format 에 코드(quote·story·history·list·viewer)를 꼭 적는다. authentic_check.py 가 11/30 공개분부터 검사한다(그 전 예약분은 그대로).
- redo_1118 재제작 편은 원래 포맷(quote)으로 두되, 앞뒤 편과 포맷이 겹치면 칸을 바꾼다.

## ★ 2026-11-18 대표 결정 — 하루 2편 + 재사용 높은 편 재제작 (이 절이 아래 '3편' 표현보다 우선)
- 당분간 **하루 2편: 21:47(D)·08:47(D+1)**. 01:47 칸은 새로 채우지 않는다(이미 예약된 편은 그대로). 창(D 21:00 ~ D+1 12:00)에 paused 아닌 편이 2편 있으면 만들지 않는다. 현대판(sw…)도 2편에 포함.
- A-0 재제작 먼저: 빈 칸이 있으면 새 소재보다 먼저 `select id from ed_posts where kind='reel_en' and paused and images ? 'redo_1118' and not coalesce((images->'redo_1118'->>'done')::boolean,false) order by (images->'redo_1118'->>'old_at')` 의 편을 고친다. 갈등 주제(en29·en31·en13·en35)를 먼저.
  1) `python3 ../library.py build` 후 그 편 `fx_<id>.json` 의 장면을 최근 7일에 안 쓴 클립으로 바꾼다(`library.py find <주제어> --vert`, 사용 0·hfr_ 우선). 대본·녹음(`long_<id>.json`, voice_samples)은 그대로 — 새로 녹음하지 않는다.
  2) `python3 ../authentic_check.py ../fx_<id>.json --src=<한국 편 id> --posts=/tmp/posts.json` 가 통과해야 한다(7일 재사용 30% 이하·밤 50% 이하). 통과시킬 클립이 모자라면 그 편은 그날 건너뛴다 — 억지로 채우지 않는다.
  2-1) ★ 2026-11-24 대표 "중복으로 보이는 일 해소": 녹음 전에 `python3 ../content_check.py ../long_<id>.json` 통과(같은 구절 앞 60편 금지·문장 그대로 반복 금지·같은 조언 금지·제목 틀 연속 금지·황제 얼굴 표지 연속 2편까지, TEMPLATE.md '★ 내용 중복 방지').
  3) 렌더 → 새 video_path 로 `update ed_posts set video_path=…, yt_video_id=null, paused=false, scheduled_at='<빈 칸>', images = images - 'qa_en' - 'yt_thumb' || jsonb_build_object('redo_1118', images->'redo_1118' || '{"done":true}')`. 업로드 작업이 새 영상으로 올린다. 예전 영상(redo_1118.old_yt)은 스튜디오에 비공개로 남아 있다 — 공개로 되돌리지 않는다.
- 새 편(갈등형 오리지널 enc…)도 같은 검사를 통과해야 하고, 한 편에 hfr_ 새 클립을 2개 이상 넣는다(있을 때).

## A. 제작 (예약 작업 "The Emperor's Diary (EN) 쇼츠 제작", 매일 13:41 KST)
- ★ 2026-11-14 음악: 한국 편의 music 을 그대로 복사하지 말고 TEMPLATE.md 음악 규칙(miss-you / we-ll-be-okay / i-believe-2)을 따른다. classical-7 금지(단조·음산).
0. 빈 칸 확인: `select id, scheduled_at from ed_posts where kind='reel_en' and scheduled_at >= '<D> 21:00+09' and scheduled_at < '<D+1> 12:00+09'`. 이미 찬 칸은 건너뛴다. 셋 다 차 있으면 끝. ★ 11/15 양산형 방지: 그 창(D 21:00 ~ D+1 12:00)에 현대판(id sw·px…en, 05:47 등) 행이 있으면 일반 편은 2칸만 채운다(합계 하루 3편).
★ 2026-11-15 검색 노출: 소재·제목·설명 첫 줄·태그·고정 댓글은 SHORTS_EN.md 8-1절을 따른다(문제형 검색어 우선, 태그 고정 세트, 설명 첫 줄 검색어 문장, 고정 댓글에 인용 한 줄).
1. 소재 고르기: 한국 채널 쇼츠(ed_posts kind='reel', id like 'ep%')를 유튜브 반응 순으로(ed_stats platform 'youtube' 최신 views, 같으면 likes) 줄 세우고, `images->>'from'` 으로 이미 영어판을 만든 편은 뺀다. 위에서부터 빈 칸 수만큼 고른다.
2. 대본(영어로 새로 쓴다, 번역 아님 — SHORTS_EN.md 1·2·8절):
   - 첫 문장 = 훅: 0~2초에 단독으로 서는 짧은 펀치 문장, 같은 문장을 첫 화면 큰 글씨로(hook 3줄 안팎).
   - 30~45초. 해설(Ron) 묶음 n0(훅)·n1·n2·n4, 황제 인용(Robert) 묶음 e3·e5. en05b(`long_en05b.json`) 구조를 그대로 따른다.
   - 인용은 확실히 아는 『명상록』 권·절만, 조지 롱(1862) 번역을 쉽게 다듬은 문장. 지어낸 인용 금지.
   - 미국식 철자, 한글 0자, 특정 앱·플랫폼 이름 금지("feed", "phone" 같은 일반어는 됨).
   - 제목: 문제/결과 먼저 60자 미만, 대문자 강조 1~2단어, 끝 " | Marcus Aurelius" 또는 " | Stoicism", 해시태그 없음.
   - `long_<id>.json`(id = en + 한국 편 번호, 예 ep19 → en19), `fx_<id>.json`(장면 6컷). 장면은 **TEMPLATE.md '★ 공용 라이브러리·생성 상한' 그대로**: `python3 ../library.py build` 후 장면마다 `python3 ../library.py find <주제어> --vert` 먼저(★ 11/15 양산형 방지: 한국 원본과 장면 겹침 50% 이하 — 같은 주제라도 다른 그림을 고른다, 첫 장면은 최근 9편 첫 장면과 다르게, 최근 5편 사용분은 뒤로), 맞는 게 없을 때만 `scripts/side/gen/EDS<yymmdd>-<id>.json` 에 0~2개 생성. fx 를 다 쓰면 `python3 ../library.py check fx_<id>.json` 통과(한 편 안 중복 금지).
3. 녹음: voice-fast 워크플로를 REST로 부른다(`gh api -X POST repos/immin03/haeja/actions/workflows/voice-fast.yml/dispatches --input body.json`, body = {"ref":"main","inputs":{"req": "<JSON 문자열>"}}).
   req = {"tag":"<id>v","lang":"eng","model":"ssfm-v30","keep":true,"voices":[{name,id,line,emotion,intensity,tempo}…]}.
   이름 `<id>_<묶음>_<A|B>`(n0,n1,n2,e3,n4,e5,end 각 A·B 두 테이크). 해설 Ron `tc_6620ee223bc61e2f6b79fdb5` tempo 0.95 tonedown, 인용 Robert `tc_66bc600762cab997910b107b` tempo 0.88 tonedown(en/VOICES.json).
   end 문장 = "Tonight's task. " + tonight 줄을 이은 문장. 마무리(o1~o3)는 녹음하지 않고 `social/side/voice_samples/en05d` 의 o1_A·o2_A·o3_A 를 0.3초·0.4초 쉼으로 이어 쓴다(같은 문장).
   결과는 `social/side/voice_samples/<id>v/` 에 커밋된다. 실행이 끝날 때까지 8분씩 나눠 확인.
4. 조립·렌더 (DAILY_RUN.md 1단계 준비 그대로 + `ED_LANG=en`):
   take_check.py 로 테이크 고르기 → `ED_LINES=/home/claude/vo/v2_lines.json ED_LANG=en python3 voice_v2.py <id> <A,B,…> <voice_dir>` →
   `ED_LANG=en python3 build_long.py long_<id>a.json` → `ED_LANG=en python3 render_ed.py /home/claude/ed/spec_<id>a.json base.mp4 --platform shorts` →
   `ED_LANG=en python3 fx_short.py /home/claude/ed/spec_<id>a.json base.mp4 <id>_yt.mp4 --fx fx_<id>.json --platform shorts` →
   `ED_LANG=en python3 voice_gate.py /home/claude/ed/spec_<id>a.json <id>_yt.mp4 <id>_yt.mp4` 가 "통과"여야 한다(영어 받아쓰기 모델 자동 사용).
   화면 확인: 12장 격자 한 장을 Read — 글자 잘림·겹침, 한글, 영어 글꼴이 Cinzel/EB Garamond 인지(표지 제목만 Gloock).
5. 표지: long_<id>.json 에 "cover"(대문자 2~4줄, 한 줄 약 10자, Gloock 160px 고정 — 문구는 최대한 짧게, TEMPLATE.md ★ 쇼츠 표지 규칙) → `ED_LANG=en python3 cover_ed.py <id>` → docs/emperor/en/cover_<id>.jpg. ed_posts.images.yt_cover 에 경로 기록, 업로드 때 썸네일은 이 파일.
   커밋: `docs/emperor/en/<id>_reels.mp4`, `hook_<id>.jpg`(0초 프레임), `cover_<id>.jpg`, `<id>_reels.mp4.voiceqa.json`, `scripts/side/emperor/long_<id>.json`·`fx_<id>.json`.
5-0. ★ 2026-11-15 양산형 검사: `python3 ../authentic_check.py ../fx_<id>.json --src=<한국 편 id> --posts=/tmp/posts.json` 통과(TEMPLATE.md '★ 양산형 방지' 2, posts.json 만드는 SQL 도 거기). 실패면 장면·제목을 고쳐 다시. 하루 칸은 현대판 포함 3편 — 현대판(sw) 칸이 있는 날은 일반 칸 하나를 비운다. 3편에 1번은 가치 편(같은 절 3, images.value_add).
5-1. ★ 출고 전 자동 검수 (2026-11-13 대표: "음성·아웃트로·썸네일 검수를 내가 안 하니 문제 안 되게 계속 체크"): `python3 qa_en.py <id> docs/emperor/en/<id>_reels.mp4 docs/emperor/en/cover_<id>.jpg "<title>" "<설명>"` 가 통과해야 한다
   (음성 검수 도장·영상 해시 일치 / 1080×1920·30~70초·음량 / 엔딩이 기준 en05b 와 같음 / 표지 크기·가운데 흰 제목 / 글에 한글·Korean 없음). 실패하면 고쳐서 다시 — 통과 못 하면 큐에 넣지 않는다.
   통과하면 6단계 insert 의 images 에 "qa_en": {"passed": true, "at": "<시각>"} 를 넣는다. 업로드 작업은 qa_en.passed 가 true 인 편만 올린다. 출고 검수 작업(매일 17:50·22:50)이 올리기 직전에 한 번 더 확인한다.
6. 기록: 사용 기록 `python3 ../library.py check ../fx_<id>.json --record --ep=<id> --at="<칸 시각>"`(library_usage.jsonl 커밋). ed_posts insert — id `<id>`, kind 'reel_en', title, video_path `/docs/emperor/en/<id>_reels.mp4`, cover_path, scheduled_at(칸 시각), duration_sec, voice_qa(도장 값),
   ig_caption = 유튜브 설명(SHORTS_EN.md 8절: 첫 문장 키워드, 1~2줄 요약, "Subscribe for a new lesson from the Meditations every day.", 출처 한 줄, `#Shorts #Stoicism #MarcusAurelius #<주제>`),
   to_ig/to_th false, ig/th/tt/ig_comment 상태 'skip: EN', ★ 2026-11-14 대표 "댓글도 잘 달아주고": yt_comment = 영어 질문 한 줄(한국 편 yt_comment 의 질문을 자연스러운 영어로) + "\n\nOne line from the Meditations, every day — The Emperor's Diary. Subscribe so tomorrow's line finds you.", yt_comment_status 'pending', images {"yt_tags":[…], "lang":"en", "channel":"@EmperorsDiary-en", "from":"<한국 편 id>"}.
   한 편이 실패해도 나머지는 계속, 실패는 docs alerts 'ed-en-<D>-<id>' 로 남긴다.

## B. 업로드 (예약 작업 "The Emperor's Diary (EN) 쇼츠 업로드", 매일 18:13 KST, 대표님 컴퓨터의 크롬)
1. `select * from ed_posts where kind='reel_en' and yt_video_id is null and paused=false and scheduled_at > now() + interval '20 minutes' order by scheduled_at`. 없으면 끝.
2. 크롬 잠금(docs locks 'chrome-studio', holder 'ed-en-upload') → 자기 새 탭. 스튜디오 헤더가 The Emperor’s Diary 인지 확인(아니면 계정 전환).
3. 편마다 `studio.youtube.com/channel/UCRvSvKOjbsEXKY03TCP9I1w/videos/upload?d=ud` 에서:
   - 파일: raw.githubusercontent.com/immin03/haeja/<커밋>/<video_path> 를 **8MB씩 Range 요청**으로 받아 Blob 으로 합친 뒤 `input[type=file]` 에 DataTransfer 로 넣는다(한 번에 받는 GET 은 실패함, 11/11 확인).
   - 제목·설명(ig_caption)·썸네일(이미지 file input 에 images.yt_cover, 없으면 hook jpg)·"아동용 아님"·고급 설정의 "예, AI가 사용되었습니다"·태그(images.yt_tags)·동영상 언어 영어(미국).
   - 공개 상태: "예약" → scheduled_at 날짜·시각(한국 시간) → 예약. 공개 직전 20분 미만이면 바로 공개.
   - 완료 후 `update ed_posts set yt_video_id='<id>' where id='<post>'`.
   - ★ 2026-11-14 재생목록(대표 "명상록 / 현대판 각각 구분"): 세부정보의 '재생목록'에서 하나만 고른다 — images.format 이 'story' 이면 "Meditations (Modern) | Stoic Stories for Today", 아니면 "Meditations | Marcus Aurelius, One Line a Day". 둘 다 고르지 않는다.
   - ★ 2026-11-14 제목 끝: 일반 편은 "| Marcus Aurelius", 이야기형(현대판)은 "| Meditations (Modern)" — ed_posts.title 그대로 쓴다.
   - ★ 2026-11-14 관련 동영상: 세부정보의 '관련 동영상'에 채널의 최신 롱폼(지금은 "3 Stoic Ways to BEAT Someone Who Betrayed You")을 고른다(대표 지시: 미국 쇼츠는 전부 롱폼으로 연결).
3-1. ★ 2026-11-15 고정 댓글은 이 업로드 작업이 아니라 전용 예약 작업 "The Emperor's Diary (EN) 공개 직후 고정 댓글"(22:03·02:03·09:03 KST, 크롬)이 한다.
   사고(11/14~15): ① Supabase ed-publish 가 영어 편 댓글을 **한국 채널(황제의 일기) 토큰**으로 달아 버림(en09·en19·en11·px02en·en14) → 공개 화면에 안 보이고 고정도 불가, 상태는 'posted'로 찍혀 크롬 단계가 건너뜀 ② 이 업로드 작업은 올릴 영상이 없으면 0단계에서 끝나 고정 단계까지 못 감.
   조치: DB 트리거 ed_posts_en_comment_guard 가 kind '*_en' 의 'pending' 을 'pin_pending' 으로 바꿔 ed-publish 가 영어 편을 못 잡게 함. 영어 편 insert 는 yt_comment_status 'pin_pending' 으로 넣는다(아래 6단계의 'pending' 도 트리거가 바꿔 줌).
   아래 절차는 전용 작업이 쓰는 방식과 같다(참고용):
   `select id, yt_video_id, yt_comment from ed_posts where kind='reel_en' and yt_video_id is not null and scheduled_at < now() and coalesce(yt_comment_status,'') not in ('posted','done_manual') and yt_comment is not null`.
   편마다 youtube.com/watch?v=<id> → 댓글 입력칸 아바타·이름이 @EmperorsDiary-en 인지 확인(아니면 youtube.com/channel_switcher 에서 The Emperor's Diary 선택) → 댓글 입력(빈 줄은 줄바꿈) → 올리기 → 그 댓글 ⋮ → 고정 → 확인.
   고정 표시("@EmperorsDiary-en님이 고정함")를 확인한 뒤 `update ed_posts set yt_comment_status='posted' where id='<post>'`. 실패는 yt_comment_error 에 한 줄.
   ※ 한국 채널(황제의일기)로 바꿔 둔 상태면 끝날 때 원래 채널로 되돌릴 필요는 없다 — 다음 작업이 시작할 때 각자 확인한다.
4. 탭 닫고 잠금 해제. 마지막 한 줄: "완료: 예약 <n>편 · 댓글 <m>편" / "할 일 없음" / "실패: <원인>".
