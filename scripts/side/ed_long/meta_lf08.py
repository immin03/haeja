"""lf08(죽음이 두려워질 때 기억할 7가지, B 목록 낭독) 유튜브 업로드 정보. 목차 시간은 plan_edl_lf08.json 의 장면 시작 시각.
저장소 루트에서: PUBLISH_AT=2026-12-08T08:30:00Z python3 scripts/side/ed_long/meta_lf08.py > /home/claude/up/meta_lf08.json
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lf08
plan = json.load(open('scripts/side/ed_long/plan_edl_lf08.json'))
spec = json.load(open('scripts/side/ed_long/spec_lf08.json'))
R = lf08.rows()
# 장면(shot)마다 첫 목소리 이름 → 시작 시각
k_at = {}
for i, sh in enumerate(spec['shots']):
    for v in (sh.get('voice') or [])[:1]: k_at[v] = plan[i]['t0']
CH = [("죽음이 두렵다는 마음은", "죽음이 두려워질 때"),
      ("첫째.", "1. 죽음은 태어남과 같은 자연의 일"),
      ("둘째.", "2. 누구도 비켜 가지 못한다"),
      ("셋째.", "3. 내일이든 먼 훗날이든"),
      ("넷째.", "4. 두려워할 감각이 남지 않는다"),
      ("다섯째.", "5. 두려운 것은 '이것'을 잃는 일"),
      ("여섯째.", "6. 등잔은 꺼질 때까지 빛난다"),
      ("일곱째.", "7. 제때 끝나는 삶은 나쁘지 않다"),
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

desc = """죽음이 두려워지는 순간은 누구에게나 옵니다. 부모님을 보내 드렸을 때, 친구의 부고를 받았을 때, 몸이 예전 같지 않을 때.
역병과 전쟁 속에서 날마다 죽음을 곁에 두고 살았던 황제가, 그 두려움을 어떻게 따져 보았는지 일곱 가지로 짚어 봅니다.
에픽테토스, 소크라테스, 세네카, 양아버지 안토니누스, 그리고 황제 자신의 마지막 날까지 — 기록에 남은 실제 이야기와 함께.

[목차]
""" + "\n".join(f"{mmss(t)} {n}" for t, n in toc) + f"""

[인용·출처]
· 마르쿠스 아우렐리우스 『명상록』 {med_txt} (George Long 영역본 번호)
· 에픽테토스의 말: 『명상록』 11권 34절 (에픽테토스 『강의』 3.24)
· 소크라테스: 플라톤 『소크라테스의 변론』 40c~41a, 『파이돈』
· 세네카의 죽음: 타키투스 『연대기』 15.62
· 역병·루키우스 베루스·안토니누스 피우스의 마지막 암호 '평정'·마르쿠스의 마지막 날: 『로마 황제 전기(Historia Augusta)』 마르쿠스 13·14·28, 안토니누스 12
· '예를 들어'로 시작하는 오늘날의 장면은 이해를 돕기 위한 예시입니다.

※ 영상 속 장면은 AI로 만든 이미지입니다.

#명상록 #마르쿠스아우렐리우스 #스토아철학"""
tags = ['명상록', '마르쿠스 아우렐리우스', '죽음', '죽음의 두려움', '메멘토 모리', '스토아 철학', '에픽테토스', '세네카', '소크라테스', '노후', '인생 조언', '철학', '황제의 일기']
print(json.dumps({"title": lf08.TITLE, "description": desc, "tags": tags, "publish_at": os.environ["PUBLISH_AT"]}, ensure_ascii=False, indent=1))
