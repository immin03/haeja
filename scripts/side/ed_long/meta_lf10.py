"""lf10(남에게 보여 주려고 사는 사람들의 7가지 착각, B 목록 낭독) 유튜브 업로드 정보. 목차 시간은 plan_edl_lf10.json 의 장면 시작 시각.
저장소 루트에서: PUBLISH_AT=2026-12-10T08:30:00Z python3 scripts/side/ed_long/meta_lf10.py > /home/claude/up/meta_lf10.json
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lf10
plan = json.load(open('scripts/side/ed_long/plan_edl_lf10.json'))
spec = json.load(open('scripts/side/ed_long/spec_lf10.json'))
R = lf10.rows()
# 장면(shot)마다 첫 목소리 이름 → 시작 시각
k_at = {}
for i, sh in enumerate(spec['shots']):
    for v in (sh.get('voice') or [])[:1]: k_at[v] = plan[i]['t0']
CH = [("남에게 보여 주려고 쌓은", "보여 주려고 사는 삶의 허전함"),
      ("첫 번째 착각.", "1. 비싼 것을 걸치면 내가 귀해진다"),
      ("두 번째 착각.", "2. 박수 소리가 내 값이다"),
      ("세 번째 착각.", "3. 남이 부러워해야 행복하다"),
      ("네 번째 착각.", "4. 누구에게든 칭찬받으면 좋다"),
      ("다섯 번째 착각.", "5. 바빠 보여야 잘 사는 것이다"),
      ("여섯 번째 착각.", "6. 내 이름은 오래 남을 것이다"),
      ("일곱 번째 착각.", "7. 보여 주기를 그만두면 초라해진다"),
      ("다시 짚어 보겠습니다.", "7가지 정리")]
toc = []
for pre, name in CH:
    r = next(r for r in R if r['text'].startswith(pre)); toc.append((k_at[r['k']] if toc else 0.0, name))
assert [t for t, _ in toc] == sorted(t for t, _ in toc), toc
mmss = lambda t: f"{int(t // 60)}:{int(t % 60):02d}"

med = sorted({r['src'] for r in R if r['src']}, key=lambda s: tuple(int(x) for x in s.split('.')))
by_book = {}
for s in med: b, c = s.split('.'); by_book.setdefault(int(b), []).append(c)
med_txt = ", ".join(f"{b}권 " + "·".join(f"{c}절" for c in cs) for b, cs in sorted(by_book.items()))

desc = """비싼 식당에서 사진부터 찍고, 좋아요 숫자를 몇 번이고 다시 열어 보는 날. 남에게 보여 주려고 쌓은 것은 왜 혼자 있을 때 허전할까요.
온 제국이 우러러보던 황제가 '겉으로 보이는 것은 이성을 비틀어 놓는다'고 적어 둔 일곱 가지 착각을 짚어 봅니다.
전쟁 비용을 위해 궁전 살림과 황후의 비단옷을 경매에 내놓은 마르쿠스, 노래하는 동안 극장 문을 닫은 네로, 보물 창고를 자랑한 크로이소스와 솔론, 박수를 의심한 포키온, 마지막에 박수를 청한 아우구스투스, 알렉산드로스 앞의 디오게네스까지 — 기록에 남은 실제 이야기와 함께.

[목차]
""" + "\n".join(f"{mmss(t)} {n}" for t, n in toc) + f"""

[인용·출처]
· 마르쿠스 아우렐리우스 『명상록』 {med_txt} (George Long 영역본 번호)
· 트라야누스 광장의 궁전 살림 경매: 『로마 황제 전기(Historia Augusta)』 마르쿠스 17
· 네로의 극장과 박수 부대: 수에토니우스 『네로』 20·23
· 크로이소스와 솔론, 아테네의 텔로스: 헤로도토스 『역사』 1권 30~32
· 포키온 '내가 모르는 새 무슨 나쁜 말을 했나': 플루타르코스 『포키온』 8
· 투란니우스 이야기: 세네카 『인생의 짧음에 관하여』 20
· 아우구스투스의 마지막 말: 수에토니우스 『아우구스투스』 99
· 디오게네스와 알렉산드로스: 플루타르코스 『알렉산드로스』 14
· 에픽테토스 『엥케이리디온』 23
· '예를 들어'로 시작하는 오늘날의 장면은 이해를 돕기 위한 예시입니다.

※ 영상 속 장면은 AI로 만든 이미지입니다.

#명상록 #마르쿠스아우렐리우스 #스토아철학"""
tags = ['명상록', '마르쿠스 아우렐리우스', '보여주기', '과시', '남의 시선', '인정 욕구', 'SNS', '허영', '스토아 철학', '디오게네스', '인생 조언', '철학', '황제의 일기']
print(json.dumps({"title": lf10.TITLE, "description": desc, "tags": tags, "publish_at": os.environ["PUBLISH_AT"]}, ensure_ascii=False, indent=1))
