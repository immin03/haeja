"""lf12(왜 하필 나에게, 운명이 원망스러울 때 7가지, B 목록 낭독) 유튜브 업로드 정보. 목차 시간은 plan_edl_lf12.json 의 장면 시작 시각.
저장소 루트에서: PUBLISH_AT=2026-12-12T08:30:00Z python3 scripts/side/ed_long/meta_lf12.py > /home/claude/up/meta_lf12.json
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lf12
plan = json.load(open('scripts/side/ed_long/plan_edl_lf12.json'))
spec = json.load(open('scripts/side/ed_long/spec_lf12.json'))
R = lf12.rows()
# 장면(shot)마다 첫 목소리 이름 → 시작 시각
k_at = {}
for i, sh in enumerate(spec['shots']):
    for v in (sh.get('voice') or [])[:1]: k_at[v] = plan[i]['t0']
CH = [("왜 하필 나에게 이런 일이", "왜 하필 나에게"),
      ("첫 번째.", "1. 일어난 일은 오래전부터 내 몫이었다"),
      ("두 번째.", "2. 쓴 일도 나에게 내려진 처방이다"),
      ("세 번째.", "3. 나에게만 오는 일은 없다"),
      ("네 번째.", "4. 불행이 아니라 그래도 다행이라 말하라"),
      ("다섯 번째.", "5. 끌려가지 말고 내 발로 걸어가라"),
      ("여섯 번째.", "6. 일어난 일을 사랑하는 쪽을 골라라"),
      ("일곱 번째.", "7. 주는 것도 거두는 것도 받아들여라"),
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

desc = """성실하게 살았는데 몸이 아프고, 믿었던 일이 무너지고, 나만 비를 맞고 서 있는 것 같은 날. 왜 하필 나냐는 물음 앞에서 붙잡을 일곱 가지입니다.
전염병과 전쟁과 배신을 한꺼번에 겪은 황제는 '무슨 일이 닥치든 그것은 영원 전부터 너를 위해 준비된 것'이라고 적었습니다.
원치 않던 자리에 오른 열일곱 살 마르쿠스, 난파한 뒤 철학을 만난 제논, 코르시카에서 어머니에게 편지를 쓴 세네카, 추방을 되돌려 준 디오게네스, 판결 뒤 점심을 먹으러 간 아그리피누스, 모든 것을 잃고도 '내 것은 나와 함께 있다'던 스틸폰, 아들을 잃은 황제까지 — 기록에 남은 실제 이야기와 함께.

[목차]
""" + "\n".join(f"{mmss(t)} {n}" for t, n in toc) + f"""

[인용·출처]
· 마르쿠스 아우렐리우스 『명상록』 {med_txt} (George Long 영역본 번호)
· 마르쿠스의 입양과 아들 안니우스 베루스: 『황제 열전(Historia Augusta)』 마르쿠스 아우렐리우스 5·21
· 제논의 난파: 디오게네스 라에르티오스 『철학자 열전』 7권 2~5
· 세네카의 유배 편지: 세네카 『헬비아에게 보내는 위로』 6~7
· 디오게네스와 시노페: 디오게네스 라에르티오스 『철학자 열전』 6권 49
· 파코니우스 아그리피누스: 에픽테토스 『강의』 1권 1장
· 스틸폰: 세네카 『도덕 서한』 9 · 에픽테토스 『엥케이리디온』 8
· '예를 들어'로 시작하는 오늘날의 장면은 이해를 돕기 위한 예시입니다.

※ 영상 속 장면은 AI로 만든 이미지입니다.

#명상록 #마르쿠스아우렐리우스 #스토아철학"""
tags = ['명상록', '마르쿠스 아우렐리우스', '운명', '억울함', '원망', '시련', '인생 조언', '스토아 철학', '에픽테토스', '세네카', '중년', '철학', '황제의 일기']
print(json.dumps({"title": lf12.TITLE, "description": desc, "tags": tags, "publish_at": os.environ["PUBLISH_AT"]}, ensure_ascii=False, indent=1))
