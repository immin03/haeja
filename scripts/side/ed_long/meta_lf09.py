"""lf09(세상이 너무 빨리 변해 따라가기 벅찰 때 7가지, B 목록 낭독) 유튜브 업로드 정보. 목차 시간은 plan_edl_lf09.json 의 장면 시작 시각.
저장소 루트에서: PUBLISH_AT=2026-12-09T08:30:00Z python3 scripts/side/ed_long/meta_lf09.py > /home/claude/up/meta_lf09.json
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lf09
plan = json.load(open('scripts/side/ed_long/plan_edl_lf09.json'))
spec = json.load(open('scripts/side/ed_long/spec_lf09.json'))
R = lf09.rows()
# 장면(shot)마다 첫 목소리 이름 → 시작 시각
k_at = {}
for i, sh in enumerate(spec['shots']):
    for v in (sh.get('voice') or [])[:1]: k_at[v] = plan[i]['t0']
CH = [("세상이 빨리 변해서", "세상이 너무 빨리 변할 때"),
      ("첫째.", "1. 변하지 않고 되는 일은 없다"),
      ("둘째.", "2. 세상은 새로워지려고 바뀐다"),
      ("셋째.", "3. 새것도 알고 보면 낯익다"),
      ("넷째.", "4. 모자라면 도와줄 사람을 곁에"),
      ("다섯째.", "5. 배우는 자리를 부끄러워하지 않는다"),
      ("여섯째.", "6. 하루에 하나면 충분하다"),
      ("일곱째.", "7. 거센 불은 던져진 것으로 더 타오른다"),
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

desc = """식당 주문은 화면으로, 은행 창구는 휴대폰으로. 어제 익힌 것이 오늘 또 바뀌어 있을 때, 나만 뒤처지는 것 같은 마음이 듭니다.
역병과 전쟁 속에서 해마다 처음 겪는 일을 맞았던 황제가, 변화 앞에서 무엇을 붙들었는지 일곱 가지로 짚어 봅니다.
헤라클레이토스의 강, 처음으로 두 황제를 세운 마르쿠스, 늙어서 리라를 배운 소크라테스, 노년에 그리스어를 익힌 카토, 늘 배우며 늙어 간 솔론까지 — 기록에 남은 실제 이야기와 함께.

[목차]
""" + "\n".join(f"{mmss(t)} {n}" for t, n in toc) + f"""

[인용·출처]
· 마르쿠스 아우렐리우스 『명상록』 {med_txt} (George Long 영역본 번호), 2권 끝 '카르눈툼에서'
· 헤라클레이토스 '같은 강에 두 번 들어갈 수 없다': 플라톤 『크라튈로스』 402a
· 161년 루키우스 베루스를 공동 황제로, 뛰어난 이들과 먼저 의논한 일과 그 말: 『로마 황제 전기(Historia Augusta)』 마르쿠스 7·22
· 소크라테스의 리라 배우기: 플라톤 『에우튀데모스』 272c, 키케로 『노년에 관하여』 26
· 카토의 그리스어: 키케로 『노년에 관하여』 26, 플루타르코스 『대 카토』 2
· 솔론 '나는 늘 많은 것을 배우며 늙어 간다': 플루타르코스 『솔론』 2·31
· '예를 들어'로 시작하는 오늘날의 장면은 이해를 돕기 위한 예시입니다.

※ 영상 속 장면은 AI로 만든 이미지입니다.

#명상록 #마르쿠스아우렐리우스 #스토아철학"""
tags = ['명상록', '마르쿠스 아우렐리우스', '변화', '세상의 변화', '키오스크', '디지털', '노후', '배움', '스토아 철학', '소크라테스', '인생 조언', '철학', '황제의 일기']
print(json.dumps({"title": lf09.TITLE, "description": desc, "tags": tags, "publish_at": os.environ["PUBLISH_AT"]}, ensure_ascii=False, indent=1))
