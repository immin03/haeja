"""lf06(잠들기 전 1시간 E) 유튜브 업로드 정보. 목차 시간은 plan_edl_lf06.json 의 장면 시작 시각. 공개: 12/5 17:30 KST 예약.
저장소 루트에서: python3 scripts/side/ed_long/meta_lf06.py > /home/claude/up/meta_lf06.json
"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lf06
plan = json.load(open('scripts/side/ed_long/plan_edl_lf06.json'))
R = lf06.rows()
grp = sorted({r['g'] for r in R}); g_at = {g: plan[i + 1]['t0'] for i, g in enumerate(grp)}
assert all(plan[i + 1]['type'] == 'still' for i in range(len(grp)))
# (그 장(章)의 첫 줄 앞부분, 목차 이름)
CH = [("오늘 하루도, 정말", "오늘 하루도 애쓰셨습니다"),
      ("나는 낮 동안", "마음속의 조용한 방"),
      ("오늘 밤 당신이 가진 시간은", "지금 이 순간만 산다"),
      ("잠이 오지 않는 밤은", "내일 일은 내일에게"),
      ("오늘 누군가의 말이", "마음에 걸린 말 내려놓기"),
      ("나는, 바닷가의 바위를", "파도 앞의 바위처럼"),
      ("시간은, 흘러가는", "흘러가는 강을 바라보며"),
      ("잠이 오지 않는 밤이면", "별을 바라보는 밤"),
      ("명상록의 첫 권은", "고마운 얼굴들"),
      ("안을 들여다보라", "마음속의 샘"),
      ("나는 아침마다", "쉬는 것도 자연의 몫"),
      ("이제, 몸을 한 곳씩", "몸을 하나씩 쉬게 하기"),
      ("내일 아침이 오면", "내일 만날 사람들"),
      ("이제, 거의 다 왔습니다", "편히 주무십시오")]
toc = []
for pre, name in CH:
    r = next(r for r in R if r['text'].startswith(pre)); toc.append((g_at[r['g']] if toc else 0.0, name))
assert [t for t, _ in toc] == sorted(t for t, _ in toc)
mmss = lambda t: f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{int(t % 60):02d}" if t >= 3600 else f"{int(t // 60)}:{int(t % 60):02d}"

# 인용 목록: 명상록 권·절 + 에픽테토스·세네카
src = [r['src'] for r in R if r['src']]
med = sorted({s for s in src if s[0].isdigit()}, key=lambda s: tuple(int(x) for x in s.split('.')))
by_book = {}
for s in med: b, c = s.split('.'); by_book.setdefault(int(b), []).append(c)
med_txt = ", ".join(f"{b}권 " + "·".join(f"{c}절" for c in cs) for b, cs in sorted(by_book.items()))
assert all(s[0].isdigit() or s.startswith(('에픽테토스', '세네카')) for s in src), set(src)

desc = """오늘 하루도 애쓰셨습니다. 이제 아무것도 하지 않아도 됩니다.
로마 황제 마르쿠스 아우렐리우스가 잠들기 전 자신에게 쓴 글, 『명상록』을 한 시간 동안 아주 천천히 읽어 드립니다.
불을 끄고, 눈을 감고, 들으시다 잠드셔도 좋습니다.

[목차]
""" + "\n".join(f"{mmss(t)} {n}" for t, n in toc) + f"""

[인용]
· 마르쿠스 아우렐리우스 『명상록』 {med_txt}
· 에픽테토스 『엥케이리디온』 5
· 세네카 『도덕 서한』 13

※ 영상 속 장면은 AI로 만든 이미지입니다.

좋아요와 구독은 영상 제작에 큰 힘이 됩니다. 감사합니다.

#명상록 #마르쿠스아우렐리우스 #잠들기전"""
tags = ['명상록', '마르쿠스 아우렐리우스', '잠들기 전', '잠잘 때 듣는', '수면 낭독', '1시간', '마음 내려놓기', '위로', '스토아 철학', '에픽테토스', '세네카', '철학', '황제의 일기']
print(json.dumps({"title": lf06.TITLE, "description": desc, "tags": tags, "publish_at": "2026-12-05T08:30:00Z"}, ensure_ascii=False, indent=1))
