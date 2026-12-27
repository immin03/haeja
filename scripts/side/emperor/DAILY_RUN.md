# 황제의 일기 데일리 쇼츠 — 매일 자동 제작 순서 (2026-11-04 대표 확정, 고정)

예약 작업 "황제의 일기 데일리 쇼츠 제작"이 매일 04:41(KST)에 이 문서대로 그날 2편을 만들어 예약까지 끝낸다. (2026-11-04 19:47 대표 변경: 데일리 3편 → 2편)
★★ 2026-12-28 대표 결정 — 이 줄이 아래 모든 편수·시각 표기보다 우선한다: **쇼츠는 주 4편(일·월·목·금), 게시 20:00 KST 한 칸.** 예약 작업도 일·월·목·금 04:41 에만 돈다(화·수·토는 쇼츠 없음 — 감시 작업도 그날은 안 돈다). 아래의 '매일'·'하루 1편'·'19:30'은 모두 '주 4편·20:00'으로 읽는다. 기획·연출 강화 내용은 TEMPLATE.md '★ 현재 게시 규칙' 맨 위 12/28 칸.
★ 2026-11-27 13:04 대표 "쇼츠를 하루 한 편으로 줄이는 건 나도 동의해. 영어든 한국어든": **11/28부터 하루 1편, 19:30 한 칸만**(11:30 칸은 쓰지 않음, DB ed_posts_daily_cap·authentic_check.py 도 1편). 아래 '2편'·'11:30' 표기는 모두 이 규칙으로 읽는다.
(이전) ★ 2026-11-21 대표 "2편으로 가자 한국도 2편으로": 현대판·롱폼 소개 쇼츠를 포함해 하루 2편이 상한이다(DB 트리거도 3번째를 거부). 그날 현대판·소개 쇼츠가 이미 있으면 데일리는 1편만. 두 편은 포맷이 달라야 한다 — TEMPLATE.md '★ 포맷 순환' 을 먼저 읽는다.
★ 규칙의 원본은 TEMPLATE.md 하나다. 제목·썸네일·설명란·댓글 규칙은 **이 문서에 다시 적지 않는다** — 반드시 TEMPLATE.md 해당 절을 읽고 그대로 따른다.
(2026-11-08 사고: 이 문서가 11/6 제목 양식을 베껴 적어 두고 "이 문서가 이긴다"고 해서, 11/7 대표가 TEMPLATE.md 제목 규칙을 바꿨는데도 14~17편이 옛 양식으로 나갔다. 같은 규칙을 두 곳에 적지 않는다. TEMPLATE.md 와 이 문서가 다르면 **TEMPLATE.md 가 이긴다.**)

## 고정값
- ★ 장면: **TEMPLATE.md '★ 공용 라이브러리·생성 상한' 그대로** — 장면마다 `library.py find` 먼저, 맞는 게 없을 때만 편당 0~2개 생성, 최근 5편에 쓴 것은 뒤로, 한 편 안 중복 금지, 쓰지 않는 클립 제외
- ★ 제목: **TEMPLATE.md '★ 제목 규칙' 절을 읽고 그대로** (여기에 요약하지 않음). 기획 단계에서 그 절의 "자가 검사" 줄을 하나씩 확인하고 통과해야 다음 단계로 간다
- ★ 썸네일: **TEMPLATE.md '★ 썸네일 규칙' 절을 읽고 그대로**
- 게시 시각(KST): **11:30 / 19:30** 두 편 (★ 2026-11-23 대표 결정, 이전 12:20/20:30) (유튜브 쇼츠·인스타 릴스·틱톡 같은 시각, 쓰레드 글도 같은 시각)
  · 07:40 은 롱폼 소개 쇼츠 전용 칸(롱폼 다음 날 오전, 이 작업이 만들지 않음). 롱폼이 없는 날도 07:40 데일리는 만들지 않는다
  · 롱폼 본편은 20:30 (11/23 쇼츠가 19:30으로 옮김)
- ★ 길이·대본 구성: **TEMPLATE.md '★ 길이·내용 규칙' 절을 읽고 그대로** (칸별 길이는 그 절에 있음 — 여기에 베껴 적지 않음). 기획 단계에서 그 절의 "대본 자가 검사"를 통과해야 다음 단계로 간다
  · 결과 비교 기준은 스튜디오 '계속 시청함'과 좋아요율. ed_posts.duration_sec 꼭 기록
- 화면 양식(그림 톤)은 A 하나 — 내용 포맷(quote·history·list·viewer)과 다른 말이다. 장면은 어두운 그림만(ed*, lc*, lib_*, edv*), 편마다 장면 묶음이 겹치지 않게, 어제 쓴 묶음은 피한다
- 목소리: 해설 건석 tc_6731b2e0855f351b98d30c48, 명상록 인용은 황제 명일 tc_62d66c2d1523be99355fda02 (tempo 0.9). 둘 다 tonedown, 묶음별 2테이크
- 화면: 시네마틱 고정 포맷(FX.md). 마지막 화면은 슬로건+엔딩 한 화면(fx_short.py). 유튜브용 --platform shorts, 인스타·틱톡용 --platform reels

## 순서
0. 확인: app_config ed_paused 가 true면 멈춤. ed_posts 에 오늘 11:30/19:30 데일리 reel 이 이미 있으면 그 칸은 건너뛴다. ★ 오늘(한국 날짜) paused 아닌 reel 이 이미 2편이면(현대판·소개 쇼츠 포함) 만들지 않고 끝낸다.
1. 준비: 저장소 sparse clone 후 `scripts/side/emperor`, `social/side/gen`(쓰는 그림만), `docs/emperor/profile_final.png`.
   글꼴 /root/fonts: `Hahmlet[wght].ttf`(google/fonts ofl/hahmlet), `CormorantSC-SemiBold.ttf`(ofl/cormorantsc), `PinyonScript-Regular.ttf`(ofl/pinyonscript),
   Pretendard SemiBold/Bold/ExtraBold(.otf, orioncactus/pretendard). 음악·엔딩 목소리·로고는 `scripts/side/emperor/assets/` → `/home/claude/ed/music/`, `/home/claude/logo/logo_final.png` 로 복사.
2. 기획(2편): ★ 포맷 먼저 — 앞뒤 편의 images.format 을 보고 TEMPLATE.md '★ 포맷 순환' 표에서 두 편의 포맷을 서로 다르게 고른다(바로 앞 편과도 다르게, 7일 40% 이하, 2주 비율 목표에 모자란 포맷 먼저). 길이·구성·제목 틀·엔딩은 그 포맷 줄을 따른다(quote 만 칸 길이). 첫 3초 훅은 2안을 써서 센 쪽. ★ 12/7 먼저: TEMPLATE.md '★ 명상록 전체에서 소재 고르기' 순서 ①~⑤(verse_pool.py · 장부 선점)를 그대로 — 안 쓴 절에서 소재를 뽑고 제목·절이 지난 모든 편(쇼츠·롱폼)과 겹치지 않아야 다음 단계. 그 위에서 주제는 **TEMPLATE.md '★ 주제·시청층 규칙' 그대로** (7일 안 같은 묶음 금지, 나이 묶음 주 1편, 11:30 = 20~40대 지금 장면) — ed_posts.images.topic 에 묶음 번호를 적는다. 제목은 **TEMPLATE.md '★ 제목 규칙' 그대로** — 이 단계 끝에 그 절의 자가 검사를 통과하지 못하면 다시 짓는다. 첫 화면 훅 2줄 = 제목(`| 명상록` 꼬리는 첫 화면에 넣지 않고 유튜브 제목에만).
   명상록 인용은 권·절을 확실히 아는 것만, George Long(1862) 영역본을 충실히 옮긴 쉬운 한국어. 로마 시대 장면만, 현대 상황은 내레이션 말로만(플랫폼 이름 금지).
3. 대본 파일: 편마다 `long_<id>.json`(구조는 `long_ep08a.json`을 그대로 따름: kicker, hook, title_line, music, cuts, tonight, source, gap, hold, sents)
   sents 시각은 0으로 두고 문장 글·group·cut·style 만 채운다. 묶음 줄 목록은 `/home/claude/vo/v2_lines.json` 에 `{ "<id>": [["n1", 건석, 글], ["e2", 명일, 인용], ...] }`
   (인용 묶음 이름은 e 로 시작). 오늘의 할 일 내레이션(end)도 같은 요청에 넣는다 — 글은 반드시 "오늘의 할 일. " + 이 편 tonight 두 줄 그대로.
   ★ 2026-11-04 8편 사고 재발 방지: 다른 편·예전 폴더의 녹음은 어떤 경우에도 쓰지 않는다. long_<id>.json 의 end_voice 는 오늘 받은
   voice_samples/<tag>/…_end_<A|B>.mp3 를 그대로 가리킨다(옆의 .txt 원문으로 voice_v2.py 가 대조, 다르면 멈춤).
4. 녹음: `scripts/side/voices_req.json` 에 묶음마다 A·B 두 테이크(이름 `<id>_<묶음>_<A|B>`), tag `d<yymmdd>` 로 커밋·푸시 → side-gen 워크플로가
   `social/side/voice_samples/<tag>/` 에 올릴 때까지 `gh run list -R immin03/haeja --workflow side-gen.yml` 로 기다린다(최대 40분).
5. 음성 조립: 테이크 고르기 — `python3 take_check.py <mp3> "<대본 글>"` 가 통과한 것 중 고음역 튐이 적은 쪽 (소리 끌림·원문 불일치는 불통과, 둘 다 불통과면 그 묶음만 다시 녹음) → `ED_LINES=/home/claude/vo/v2_lines.json python3 voice_v2.py <id> <A,B,…> <voice_dir>` → `long_<id>a.json`
6. 일기 쓰는 장면: `python3 tablet_script.py social/side/gen/edv02_tablet.mp4 /home/claude/ed/edv02_<id>.mp4 "<Long 영어 원문 3줄, |로 구분>"`
7. 렌더: `python3 build_long.py long_<id>a.json` → `python3 render_ed.py /home/claude/ed/spec_<id>a.json <base.mp4> --platform shorts`
   → 장면 고르기(★ 2026-11-13): `python3 library.py build` 후 장면마다 `python3 library.py find <주제어> --vert` 로 먼저 찾는다(최근 5편 사용분은 뒤로 밀려 나온다).
     맞는 게 없을 때만 `scripts/side/gen/EDS<yymmdd>-<id>.json` 에 0~2개 생성 요청(상한은 gen.py 가 막는다). fx 를 다 쓰면 `python3 library.py check fx_<id>.json` 통과(한 편 안 중복 금지). ★ 11/15 이어서 `python3 authentic_check.py fx_<id>.json --posts=/tmp/posts.json` 통과(TEMPLATE.md '★ 양산형 방지' — 첫 장면·장면 겹침·제목·하루 2편·포맷 순환, 3편에 1번 가치 편). posts.json 에 이번 편 줄을 넣을 때 fmt 도 넣는다. ★ 11/24 이어서 `python3 content_check.py long_<id>.json` 통과(녹음 전 — 구절 30일·문장 그대로 반복·같은 조언·제목 틀·황제 얼굴 표지 연속, TEMPLATE.md '★ 내용 중복 방지'). 둘째 문장은 고정 문장을 쓰지 않고 매 편 새로 쓴다.
   → ★ 시네마틱 고정 포맷(2026-11-05 대표 확정, FX.md 필독): 고른 장면으로 `fx_<id>.json` 을 쓰고
   `python3 fx_short.py /home/claude/ed/spec_<id>a.json <base.mp4> <yt.mp4> --fx fx_<id>.json --platform shorts` 와 `... <ig.mp4> ... --platform reels`
   (render_ed 의 reels 렌더는 하지 않는다. 클립은 social/side/gen/<클립>.mp4 를 sparse-checkout 에 추가)
8. 검사(필수): ★ 음성 관문 — 2026-11-08 ep17 사고('떠올리기' 1.8초 끌린 녹음이 그대로 게시) 재발 방지. **올릴 파일 두 개를 직접 검사한다.**
   `python3 voice_gate.py /home/claude/ed/spec_<id>a.json <yt.mp4> <ig.mp4>` 가 "통과"여야 한다 (끌기·말 속도·받아쓰기 대조·제자리·일그러짐·클릭·크기).
   불통과면 해당 묶음을 다른 테이크로 바꾸거나 다시 녹음해 7단계부터 다시 한다. 통과 뒤 파일을 다시 인코딩·수정하면 도장이 무효가 되므로 다시 검사한다.
   5단계 테이크 고르기에서 끌기·느림은 take_check.py 가 먼저 막는다 — 두 테이크 길이가 30% 넘게 차이 나면 긴 쪽을 쓰지 않는다.
   도장 `<mp4>.voiceqa.json` 은 `yt_up.sh` 가 확인하고(없으면 업로드 거부), ed_posts insert 에는 `voice_qa` 열에 ig 파일 도장의 `ed_posts_voice_qa` 값을 넣는다(없으면 DB 가 거부). 도장을 손으로 만들거나 관문을 건너뛰지 않는다.
   장면 8장 한 장짜리 격자를 한 번 보고 글자 잘림·겹침·밝은 그림 위 자막만 고친다. 자막이 말보다 먼저 넘어가지 않는지 인용 구간 프레임 2장으로 확인.
   길이 확인: `ffprobe` 로 잰 yt.mp4 길이가 칸 길이(TEMPLATE '★ 길이·내용 규칙') ±5초 밖이면 대본으로 돌아가 항목을 더하거나 뺀다(쉼·속도로 맞추지 않음).
   불통과 2번이면 그 편은 올리지 않고 docs collection 'alerts' 에 남긴다.
★ 2026-11-18 재사용 관문: yt_up.sh 가 올리기 직전 `authentic_check.py --gate` 를 돌린다(TEMPLATE '★ 양산형 방지' 1). 실패하면 관문을 건드리지 말고 fx 의 장면을 최근 7일에 안 쓴 클립(hfr_ 새 클립 우선, `library.py find`)으로 바꿔 다시 렌더한다. 밤 장면은 한 편의 절반 이하.
9. 올리기: (먼저 사용 기록 `python3 library.py check fx_<id>.json --record --ep=<id> --at="<공개 시각>"` → library_usage.jsonl 도 같이 커밋)  fx_short.py 결과 그대로(인코딩 포함) `docs/emperor/ep/<id>_reels.mp4`(유튜브), `<id>_reels_ig.mp4`(인스타·틱톡), 표지 `hook_<id>.jpg`(0초 프레임: `ffmpeg -ss 0 -i <yt.mp4> -frames:v 1 -q:v 2 hook_<id>.jpg` — 자막 없는 첫 화면인지 Read 로 한 번 확인) 커밋·푸시,
   사이트 주소가 200이 될 때까지 기다린 뒤
   유튜브: `ED_KEY=<app_config ed_yt_long_key> ./yt_up.sh <id> <yt.mp4> <meta.json> hook_<id>.jpg`
   meta.json = {"title": "<제목> | 명상록"(해시태그 없음, 40자 이내 — yt_up.sh 가 어기면 멈춤), "description": TEMPLATE 설명란(#shorts 는 여기 끝에), "tags": TEMPLATE '태그 세트', "publish_at": 게시 시각 UTC}
   표지: long_<id>.json 에 "cover" 를 쓰고(TEMPLATE ★ 쇼츠 표지 규칙) `python3 cover_ed.py <id>` → docs/emperor/ep/cover_<id>.jpg 커밋, ed_posts.images 에 "yt_cover": "/docs/emperor/ep/cover_<id>.jpg" 기록.
   썸네일: yt_up.sh 끝의 yt_thumb.sh(API)는 쇼츠에 반영되지 않는다(11/12 확인). ed_posts 등록 때 cover_path 를 반드시 채우면, 「황제의 일기 쇼츠 썸네일 고정」 크롬 작업(07:07·19:07)이 스튜디오에서 hook_<id>.jpg 를 지정한다(TEMPLATE 썸네일 규칙)
   ★ 댓글(2026-11-05 대표): yt_comment·ig_comment 는 질문 뒤 빈 줄 하나 + "좋아요와 구독은 영상 제작에 큰 힘이 됩니다. 감사합니다."(인스타는 '구독' → '팔로우') 로 끝낸다
   ed_posts: ep07~09 행과 같은 열로 insert (★ images.format = 포맷 코드 필수, voice_qa = ig 도장의 ed_posts_voice_qa, video_path = _reels_ig, cover_path, yt_video_id, duration_sec, ig_caption, ig_comment, th_text, tt_text, yt_comment, to_ig/to_th true, 상태 pending, paused false)
10. 끝: 커밋 메시지는 한국어, 마지막 줄 `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`. 결과 한 줄: "완료: <id 제목 길이초> ×2" / "실패: <원인>"

## ★ 멈춤·침묵 재발 방지 (2026-11-06 대표 지시, 필수)
사고: 11/6 04:41 회차가 시작 30분 만에 오류로 끊겼다(커밋·녹음 요청·알림 0건). 아무것도 남기지 않고 죽어서 대표가 09:33에 직접 발견했다.
1. 진행 기록(heartbeat): 시작 즉시, 그리고 0~10 각 단계에 들어갈 때마다
   `insert into docs (owner, collection, id, data) values (publisher_id(),'agent','ed-daily-run', jsonb_build_object('day','<yymmdd>','step','<번호 이름>','status','running','at',now())) on conflict (owner, collection, id) do update set data = excluded.data, updated_at = now();`
   끝나면 status 'done'(두 편 예약 완료) 또는 'failed'(+ 'why'). 감시 작업이 이것으로 살아 있는지 판단한다.
2. 명령 시간 제한: 셸 명령 하나는 최대 10분(timeout 600000). curl/wget 은 `--max-time 90 --retry 2`, git clone/fetch 는 `timeout 540`.
   10분 넘게 걸릴 수 있는 일(녹음 워크플로 대기, 긴 렌더)은 한 번에 기다리지 말고 8분 이하로 나눠 되풀이 확인한다. 한 호출로 40분 기다리기 금지.
3. 같은 단계가 두 번 실패하면 그 자리에서 멈추지 말고: alerts 에 `ed-daily-<yymmdd>-fail`(level warn, title "황제의 일기 데일리 쇼츠 제작 실패", body "<단계> · <원인 한 줄>")을 먼저 쓰고, heartbeat status 'failed' 로 바꾼 뒤 끝낸다. 알림 없이 끝나는 일은 없어야 한다.
4. 이미 만든 결과(녹음·렌더·업로드)는 다음 회차가 이어 쓸 수 있게 단계마다 바로 커밋·푸시한다. 0단계는 ed_posts 와 저장소(voice_samples/d<yymmdd>, docs/emperor/ep/<id>*)를 보고 끝난 단계는 건너뛴다.
5. 감시 작업 "황제의 일기 데일리 쇼츠 감시"(06:23·10:23·16:23)가 오늘 칸이 비어 있고 제작이 살아 있지 않으면(heartbeat 40분 이상 멈춤 또는 failed) 이 작업을 다시 돌리고 /side 알림을 남긴다.

## 하지 않는 것
- tighten.py(쉼 잘라 붙이기), B·C 양식, 밝은 그림, 새 유료 그림·영상 생성, 브라우저 사용(틱톡은 틱톡 업로드 작업이 따로 올림)
- /tmp 에 렌더 임시 파일을 남기지 않는다 (render_ed.py가 자동 삭제)
