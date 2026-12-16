"""lf15(나중에 하다 세월만 갈 때 시작하는 7가지, B 목록 낭독) 유튜브 업로드 정보. 목차 시간은 plan_edl_lf15.json 의 장면 시작 시각.
저장소 루트에서: PUBLISH_AT=2026-12-16T08:30:00Z python3 scripts/side/ed_long/meta_lf15.py > /home/claude/up/meta_lf15.json
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lf15
plan = json.load(open('scripts/side/ed_long/plan_edl_lf15.json'))
spec = json.load(open('scripts/side/ed_long/spec_lf15.json'))
R = lf15.rows()
# 장면(shot)마다 첫 목소리 이름 → 시작 시각
k_at = {}
for i, sh in enumerate(spec['shots']):
    for v in (sh.get('voice') or [])[:1]: k_at[v] = plan[i]['t0']
CH = [("예순셋, 퇴직하면", "'나중에' 하다 보낸 세월")] + \
     [(p, f"{n}. {lf15.CARDS[n][0]}") for n, p in enumerate(["첫 번째.", "두 번째.", "세 번째.", "네 번째.", "다섯 번째.", "여섯 번째.", "일곱 번째."], 1)] + \
     [("일곱 가지를 다시 짚어", "7가지 정리")]
toc = []
for pre, name in CH:
    r = next(r for r in R if r['text'].startswith(pre)); toc.append((k_at[r['k']] if toc else 0.0, name))
assert [t for t, _ in toc] == sorted(t for t, _ in toc), toc
mmss = lambda t: f"{int(t // 60)}:{int(t % 60):02d}"

med = sorted({r['src'] for r in R if r['src']}, key=lambda s: tuple(int(x) for x in s.split('.')))
by_book = {}
for s in med: b, c = s.split('.'); by_book.setdefault(int(b), []).append(c)
med_txt = ", ".join(f"{b}권 " + "·".join(f"{c}절" for c in cs) for b, cs in sorted(by_book.items()))

desc = """퇴직하면 가자던 바닷가 사진이 삼 년째 냉장고에 붙어 있다면. 미루는 습관으로 보낸 세월을 오늘 멈추게 해 줄 일곱 가지를 황제가 남긴 문장과 실제 있었던 일로 짚습니다.
'헛된 희망을 버리고, 네 자신이 조금이라도 소중하다면, 할 수 있는 동안 스스로를 도와라.' — 여행, 건강검진, 가족사진, 뜯지 않은 봉투, 묵은 짐, 아침 걷기, 고맙다는 말까지. 자꾸 미루게 되는 일을 오늘 시작하는 법입니다.
'중대한 일은 내일'이라며 편지를 베개 밑에 넣은 아르키아스, 머리 한쪽을 밀고 연습실에 들어간 데모스테네스, 은퇴를 기다리던 로마 사람들에게 되물은 세네카의 이야기를 함께 담았습니다.

[목차]
""" + "\n".join(f"{mmss(t)} {n}" for t, n in toc) + f"""

[인용·출처]
· 마르쿠스 아우렐리우스 『명상록』 {med_txt} (George Long 영역본 번호)
· 쉰·예순이 되면 쉬겠다는 사람들: 세네카 『인생의 짧음에 관하여』 3장
· 아르키아스의 편지: 플루타르코스 『펠로피다스』 10~11장
· 데모스테네스의 연습실: 플루타르코스 『데모스테네스』 7장
· '예를 들어'로 시작하는 오늘날의 장면은 이해를 돕기 위한 예시입니다.

※ 영상 속 장면은 AI로 만든 이미지입니다.

#명상록 #마르쿠스아우렐리우스 #스토아철학"""
tags = ['명상록', '마르쿠스 아우렐리우스', '미루는 습관', '미루기', '은퇴', '퇴직 후', '60대', '50대', '인생 조언', '스토아 철학', '세네카', '철학', '황제의 일기']
print(json.dumps({"title": lf15.TITLE, "description": desc, "tags": tags, "publish_at": os.environ["PUBLISH_AT"]}, ensure_ascii=False, indent=1))
