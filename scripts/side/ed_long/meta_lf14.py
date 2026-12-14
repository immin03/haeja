"""lf14(노후가 막막할 때 버티는 7가지, B 목록 낭독) 유튜브 업로드 정보. 목차 시간은 plan_edl_lf14.json 의 장면 시작 시각.
저장소 루트에서: PUBLISH_AT=2026-12-14T08:30:00Z python3 scripts/side/ed_long/meta_lf14.py > /home/claude/up/meta_lf14.json
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lf14
plan = json.load(open('scripts/side/ed_long/plan_edl_lf14.json'))
spec = json.load(open('scripts/side/ed_long/spec_lf14.json'))
R = lf14.rows()
# 장면(shot)마다 첫 목소리 이름 → 시작 시각
k_at = {}
for i, sh in enumerate(spec['shots']):
    for v in (sh.get('voice') or [])[:1]: k_at[v] = plan[i]['t0']
CH = [("예순둘, 통장 잔고를", "노후가 막막한 밤"),
      ("첫 번째.", "1. 숫자보다 무서운 건 머릿속 계산이다"),
      ("두 번째.", "2. 잃은 돈을 실제보다 키우지 마라"),
      ("세 번째.", "3. 얼마면 충분한지 정해 두라"),
      ("네 번째.", "4. 많이 가진다고 편해지지 않는다"),
      ("다섯 번째.", "5. 살림이 줄어도 사람은 줄지 않는다"),
      ("여섯 번째.", "6. 할 줄 아는 일에 기대라"),
      ("일곱 번째.", "7. 가진 몫으로 사는 연습을 미리 하라"),
      ("일곱 가지를 다시 짚어", "7가지 정리")]
toc = []
for pre, name in CH:
    r = next(r for r in R if r['text'].startswith(pre)); toc.append((k_at[r['k']] if toc else 0.0, name))
assert [t for t, _ in toc] == sorted(t for t, _ in toc), toc
mmss = lambda t: f"{int(t // 60)}:{int(t % 60):02d}"

med = sorted({r['src'] for r in R if r['src']}, key=lambda s: tuple(int(x) for x in s.split('.')))
by_book = {}
for s in med: b, c = s.split('.'); by_book.setdefault(int(b), []).append(c)
med_txt = ", ".join(f"{b}권 " + "·".join(f"{c}절" for c in cs) for b, cs in sorted(by_book.items()))

desc = """예순둘, 통장 잔고를 확인하고 불도 켜지 않은 채 한참을 앉아 있던 밤. 노후가 막막할 때 마음을 붙들어 줄 일곱 가지를 황제가 직접 적은 문장과 실제 이야기로 짚습니다.
'바깥의 일은 영혼에 조금도 닿지 못한다. 스스로 내린 판단대로 눈앞의 일을 만들어 낸다.' — 머릿속에서 불어나는 계산을 멈추는 법부터, 얼마면 충분한지 정하는 법, 가진 몫으로 사는 연습까지.
도둑맞은 등잔 앞의 에픽테토스, 국고가 비자 황실 살림을 경매에 내놓은 황제, 일부러 가난을 연습하라던 세네카의 이야기를 함께 담았습니다.

[목차]
""" + "\n".join(f"{mmss(t)} {n}" for t, n in toc) + f"""

[인용·출처]
· 마르쿠스 아우렐리우스 『명상록』 {med_txt} (George Long 영역본 번호)
· 에픽테토스의 쇠 등잔: 아리아노스 『에픽테토스 담화록』 1권 18장
· 황실 살림 경매: 『로마 황제 열전』 마르쿠스 아우렐리우스 전 17장, 에우트로피우스 『로마사 개요』 8권 13장
· 세네카의 가난 연습: 세네카 『루킬리우스에게 보낸 편지』 18
· '예를 들어'로 시작하는 오늘날의 장면은 이해를 돕기 위한 예시입니다.

※ 영상 속 장면은 AI로 만든 이미지입니다.

#명상록 #마르쿠스아우렐리우스 #스토아철학"""
tags = ['명상록', '마르쿠스 아우렐리우스', '노후', '노후 걱정', '돈 걱정', '은퇴', '인생 조언', '스토아 철학', '에픽테토스', '세네카', '60대', '철학', '황제의 일기']
print(json.dumps({"title": lf14.TITLE, "description": desc, "tags": tags, "publish_at": os.environ["PUBLISH_AT"]}, ensure_ascii=False, indent=1))
