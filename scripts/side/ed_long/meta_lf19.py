"""lf19(나를 깔보는 사람 앞에서 품위를 지키는 7가지, B 목록 낭독) 유튜브 업로드 정보. 목차 시간은 plan_edl_lf19.json 의 장면 시작 시각.
저장소 루트에서: PUBLISH_AT=2026-12-23T08:30:00Z python3 scripts/side/ed_long/meta_lf19.py > /home/claude/up/meta_lf19.json
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lf19
plan = json.load(open('scripts/side/ed_long/plan_edl_lf19.json'))
spec = json.load(open('scripts/side/ed_long/spec_lf19.json'))
R = lf19.rows()
# 장면(shot)마다 첫 목소리 이름 → 시작 시각
k_at = {}
for i, sh in enumerate(spec['shots']):
    for v in (sh.get('voice') or [])[:1]: k_at[v] = plan[i]['t0']
CH = [("예순넷, 휴대폰 매장에서", "휴대폰 매장에서 말이 끊긴 날")] + \
     [(p, f"{n}. {lf19.CARDS[n][0]}") for n, p in enumerate(["첫 번째.", "두 번째.", "세 번째.", "네 번째.", "다섯 번째.", "여섯 번째.", "일곱 번째."], 1)] + \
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

desc = """휴대폰 매장에서, 명절 식탁에서, 주민 회의에서 — 나이 들었다고, 배운 게 짧다고, 자리가 없다고 깔보는 말을 들은 날이 있다면. 무시당할 때 화내지도 작아지지도 않고 품위를 지키는 일곱 가지를, 황제가 남긴 문장과 실제 있었던 일로 짚습니다.
'좋은 일을 하고 욕을 먹는 것은, 왕다운 일이다.' — 말을 끊는 직원, 사위의 농담, 주차장의 고함, '가만 계세요', 반말로 시키는 심부름, 십 년 된 한마디, 퇴직 뒤의 건성 인사까지.
'철학이나 하는 늙은 여자'라는 비웃음을 듣고도 짐작만으로 사람을 벌하지 않은 황제, 하루 종일 욕한 사람을 횃불로 바래다준 페리클레스, 목욕탕에서 맞고도 '맞은 기억이 없다'고 한 카토의 이야기를 함께 담았습니다.

[목차]
""" + "\n".join(f"{mmss(t)} {n}" for t, n in toc) + f"""

[인용·출처]
· 마르쿠스 아우렐리우스 『명상록』 {med_txt} (George Long 영역본 번호)
· 아비디우스 카시우스의 비웃음과 마르쿠스의 답: 『히스토리아 아우구스타』 「아비디우스 카시우스 전」 1~2장
· 페리클레스와 횃불: 플루타르코스 『영웅전』 「페리클레스 전」 5장
· 소 카토와 목욕탕: 세네카 『화에 대하여』 2권 32장
· 7권 36절의 말은 황제가 안티스테네스에게서 옮겨 적은 것입니다.
· '예를 들어'로 시작하는 오늘날의 장면은 이해를 돕기 위한 예시입니다.

※ 영상 속 장면은 AI로 만든 이미지입니다.

#명상록 #마르쿠스아우렐리우스 #스토아철학"""
tags = ['명상록', '마르쿠스 아우렐리우스', '무시당할 때', '깔보는 사람', '품위', '자존감', '인간관계', '60대', '50대', '인생 조언', '스토아 철학', '철학', '황제의 일기']
print(json.dumps({"title": lf19.TITLE, "description": desc, "tags": tags, "publish_at": os.environ["PUBLISH_AT"]}, ensure_ascii=False, indent=1))
