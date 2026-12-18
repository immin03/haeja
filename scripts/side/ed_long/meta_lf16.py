"""lf16(지난 일로 자꾸 자책할 때 내려놓는 7가지, B 목록 낭독) 유튜브 업로드 정보. 목차 시간은 plan_edl_lf16.json 의 장면 시작 시각.
저장소 루트에서: PUBLISH_AT=2026-12-18T08:30:00Z python3 scripts/side/ed_long/meta_lf16.py > /home/claude/up/meta_lf16.json
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lf16
plan = json.load(open('scripts/side/ed_long/plan_edl_lf16.json'))
spec = json.load(open('scripts/side/ed_long/spec_lf16.json'))
R = lf16.rows()
# 장면(shot)마다 첫 목소리 이름 → 시작 시각
k_at = {}
for i, sh in enumerate(spec['shots']):
    for v in (sh.get('voice') or [])[:1]: k_at[v] = plan[i]['t0']
CH = [("예순넷, 새벽 세 시에", "새벽 세 시의 그 장면")] + \
     [(p, f"{n}. {lf16.CARDS[n][0]}") for n, p in enumerate(["첫 번째.", "두 번째.", "세 번째.", "네 번째.", "다섯 번째.", "여섯 번째.", "일곱 번째."], 1)] + \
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

desc = """새벽 세 시에 눈이 떠져, 이십 년 전 그 결정을 또 처음부터 돌려 보신 적이 있다면. 자꾸 떠오르는 후회와 자책을 내려놓게 해 줄 일곱 가지를 황제가 남긴 문장과 실제 있었던 일로 짚습니다.
'내가 나 자신에게 고통을 주는 것은 마땅하지 않다. 나는 일부러 남에게 고통을 준 적도 없으니까.' — 연락 끊긴 동생, 돌아가신 어머니께 못 한 말, 못 가 본 운동회, 자식 진로, 해낸 일 장부까지. 후회를 다음 걸음으로 바꾸는 법입니다.
'내 군단을 돌려다오' 하며 머리를 문에 찧던 아우구스투스, 반란 가담자들의 편지를 읽지 않고 태우게 한 황제의 이야기를 함께 담았습니다.

[목차]
""" + "\n".join(f"{mmss(t)} {n}" for t, n in toc) + f"""

[인용·출처]
· 마르쿠스 아우렐리우스 『명상록』 {med_txt} (George Long 영역본 번호)
· 아우구스투스와 바루스의 패전: 수에토니우스 『아우구스투스』 23장
· 읽지 않고 태운 편지: 『히스토리아 아우구스타』 마르쿠스 안토니누스 전 · 아비디우스 카시우스 전
· '예를 들어'로 시작하는 오늘날의 장면은 이해를 돕기 위한 예시입니다.

※ 영상 속 장면은 AI로 만든 이미지입니다.

#명상록 #마르쿠스아우렐리우스 #스토아철학"""
tags = ['명상록', '마르쿠스 아우렐리우스', '후회', '자책', '지난 일', '후회 끊는 법', '60대', '50대', '인생 조언', '스토아 철학', '아우구스투스', '철학', '황제의 일기']
print(json.dumps({"title": lf16.TITLE, "description": desc, "tags": tags, "publish_at": os.environ["PUBLISH_AT"]}, ensure_ascii=False, indent=1))
