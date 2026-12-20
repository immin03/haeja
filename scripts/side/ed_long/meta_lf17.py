"""lf17(불 끄고 누워서 듣는 명상록 — 지나간 하루를 내려놓는 1시간, E 수면) 유튜브 업로드 정보. 목차 시간은 plan_edl_lf17.json 의 장면 시작 시각.
저장소 루트에서: PUBLISH_AT=2026-12-20T08:30:00Z python3 scripts/side/ed_long/meta_lf17.py > /home/claude/up/meta_lf17.json
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lf17
plan = json.load(open('scripts/side/ed_long/plan_edl_lf17.json'))
R = lf17.rows()
grp = sorted({r['g'] for r in R}); g_at = {g: plan[i + 1]['t0'] for i, g in enumerate(grp)}
assert all(plan[i + 1]['type'] == 'still' for i in range(len(grp)))
CH = [("불을 끄고 누웠는데", "천장 위로 다시 떠오르는 말 한마디"),
      ("하루를 되짚는 일을", "세네카의 저녁 — 이번에는 용서한다"),
      ("되짚기 전에, 한 가지만", "나를 나무라지 않기로 약속"),
      ("먼저, 지금 이 밤입니다", "지금, 이 밤"),
      ("이번에는, 저녁 무렵으로", "저녁에 들은 말 — 밀랍판처럼 지우기"),
      ("이번에는, 같은 저녁에 내가 한 말", "저녁에 내가 한 말"),
      ("이번에는, 집으로 돌아오던 길", "돌아오는 길 — 친어머니 같은 자리"),
      ("이번에는, 오후로 가 보겠습니다", "오후에 부딪힌 사람들"),
      ("이번에는, 오늘 오후에 당신이 한 좋은 일", "오늘 한 작은 친절"),
      ("나보다 훨씬 오래전, 피타고라스를", "세 번 되짚기 전에는 잠들지 마라"),
      ("이번에는, 점심 무렵입니다", "점심의 자랑 — 시골 쥐와 도시 쥐"),
      ("젊은 시절, 나는 스승 프론토에게", "황제가 스승에게 보낸 하루 보고"),
      ("이번에는, 오전으로", "오전 — 갈라진 빵"),
      ("이제, 오늘 아침입니다", "아침 — 일어나기 싫던 몸"),
      ("하루가 닫힐 때", "모든 것은 하루살이"),
      ("그런데 하루를 다 내려놓았는데도", "내일은 내일 아침에"),
      ("이제, 몸을 한 곳씩", "몸을 한 곳씩 쉬게 하기"),
      ("나는 마지막 권에", "작은 몸, 작은 숨, 둥근 마음"),
      ("피타고라스를 따르던 사람들은, 아침마다", "가림막 없는 별"),
      ("에픽테토스의 말 가운데, 내가 좋아해", "포도가 익듯 오늘이 어제가 된다"),
      ("나는 어느 날, 옛 시의", "속으로 웃은 순간 하나"),
      ("이제 처음의 그 말을", "지금, 그리고 쉼"),
      ("나는 막사의 등불을 더 낮추고", "하루를 닫고 잠으로")]
toc = []
for pre, name in CH:
    r = next(r for r in R if r['text'].startswith(pre)); toc.append((g_at[r['g']] if toc else 0.0, name))
assert [t for t, _ in toc] == sorted(t for t, _ in toc), toc
mmss = lambda t: f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{int(t % 60):02d}" if t >= 3600 else f"{int(t // 60)}:{int(t % 60):02d}"

med = sorted({r['src'] for r in R if r['src']}, key=lambda s: tuple(int(x) for x in s.split('.')))
by_book = {}
for s in med: b, c = s.split('.'); by_book.setdefault(int(b), []).append(c)
med_txt = ", ".join(f"{b}권 " + "·".join(f"{c}절" for c in cs) for b, cs in sorted(by_book.items()))

desc = """불을 끄고 누웠는데, 낮에 들은 말 한마디가 천장 위로 다시 떠오르는 밤. 지나간 하루를 거꾸로 — 밤에서 저녁, 오후, 점심, 아침으로 — 한 장면씩 되짚고 한 장면씩 내려놓는 한 시간입니다.
'그 일들이 너를 찾아오는 것이 아니라, 네가 그것들에게 가는 것이다. 그것들에 대한 네 판단을 쉬게 하라.' 들은 말, 내가 한 말, 부딪힌 사람들, 하다 만 일, 내일 일까지 하나씩 내려놓고, 작은 몸과 작은 숨과 둥근 마음만 남깁니다.
밤마다 하루를 되짚은 세네카, 잠들기 전 세 번 돌아보라던 피타고라스 학파의 시, 젊은 황제가 스승에게 보낸 하루 보고 편지를 함께 담았습니다. 듣다가 잠드셔도 됩니다.

[목차]
""" + "\n".join(f"{mmss(t)} {n}" for t, n in toc) + f"""

[인용·출처]
· 마르쿠스 아우렐리우스 『명상록』 {med_txt} (George Long 영역본 번호. 11권 35·36절은 에픽테토스의 말)
· 세네카 『화에 대하여』 3권 36장 (섹스티우스의 세 질문, 세네카의 저녁 되짚기)
· 피타고라스 학파 『황금 시』 — 에픽테토스 『강의』 3권 10장 인용
· 마르쿠스가 프론토에게 보낸 편지: 프론토 서한집 『마르쿠스 카이사르에게』 4권 6
· '예를 들어'로 시작하는 오늘날의 장면은 이해를 돕기 위한 예시입니다.

※ 영상 속 장면은 AI로 만든 이미지입니다.

#명상록 #마르쿠스아우렐리우스 #수면낭독"""
tags = ['명상록', '마르쿠스 아우렐리우스', '누워서 듣는', '수면 낭독', '잠잘 때 듣는', '1시간', '하루 내려놓기', '마음 정리', '60대', '50대', '세네카', '스토아 철학', '황제의 일기']
print(json.dumps({"title": lf17.TITLE, "description": desc, "tags": tags, "publish_at": os.environ["PUBLISH_AT"]}, ensure_ascii=False, indent=1))
