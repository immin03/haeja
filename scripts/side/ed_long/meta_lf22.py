"""lf22(동창 모임만 다녀오면 마음이 쓰린 진짜 이유, B 목록 낭독 6가지) 유튜브 업로드 정보. 목차 시간은 plan_edl_lf22.json 의 장면 시작 시각.
저장소 루트에서: PUBLISH_AT=2026-12-29T09:00:00Z python3 scripts/side/ed_long/meta_lf22.py > /home/claude/up/meta_lf22.json
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lf22
plan = json.load(open('scripts/side/ed_long/plan_edl_lf22.json'))
spec = json.load(open('scripts/side/ed_long/spec_lf22.json'))
R = lf22.rows()
# 장면(shot)마다 첫 목소리 이름 → 시작 시각
k_at = {}
for i, sh in enumerate(spec['shots']):
    for v in (sh.get('voice') or [])[:1]: k_at[v] = plan[i]['t0']
CH = [("예순셋, 동창 모임에서", "동창 모임에서 돌아온 밤")] + \
     [(p, f"{n}. {lf22.CARDS[n][0]}") for n, p in enumerate(["첫 번째 이유.", "두 번째 이유.", "세 번째 이유.", "네 번째 이유.", "다섯 번째 이유.", "여섯 번째 이유."], 1)] + \
     [("여섯 가지 이유를 다시", "6가지 정리")]
toc = []
for pre, name in CH:
    r = next(r for r in R if r['text'].startswith(pre)); toc.append((k_at[r['k']] if toc else 0.0, name))
assert [t for t, _ in toc] == sorted(t for t, _ in toc), toc
mmss = lambda t: f"{int(t // 60)}:{int(t % 60):02d}"

med = sorted({r['src'] for r in R if r['src']}, key=lambda s: tuple(int(x) for x in s.split('.')))
by_book = {}
for s in med: b, c = s.split('.'); by_book.setdefault(int(b), []).append(c)
med_txt = ", ".join(f"{b}권 " + "·".join(f"{c}절" for c in cs) for b, cs in sorted(by_book.items()))

desc = """동창 모임에서 아들이 임원이 됐다는 얘기, 제주에 집을 지었다는 얘기를 웃으며 듣고 온 밤. 집에 와 앉으니 내가 살아온 사십 년이 갑자기 초라해 보입니다. 남과 비교돼 쓰린 그 마음이 왜 생기는지, 진짜 이유 여섯 가지와 가라앉히는 법을, 황제가 남긴 문장과 실제 있었던 일로 짚습니다.
'한 가지를 다른 한 가지와 견주지 말고, 한쪽의 모든 부분을 다른 쪽의 모든 부분과 함께 견주어 보라.' — 가장 좋은 한 장면과 내 전부를 견주는 버릇, 겉옷만 보는 모임, 한 가지 앞선 것을 전부로 여기는 마음, 그가 치른 값, 잊어버린 내 기쁨, 그리고 곧 모래처럼 덮일 자랑과 부러움까지.
자기보다 나은 사람만 올려다본다는 플루타르코스의 말, 상추 한 단 값으로 부러움을 푼 에픽테토스, 시장에서 '내게 필요 없는 것이 이렇게 많구나' 한 소크라테스의 이야기를 함께 담았습니다.

[목차]
""" + "\n".join(f"{mmss(t)} {n}" for t, n in toc) + f"""

[인용·출처]
· 마르쿠스 아우렐리우스 『명상록』 {med_txt} (George Long 영역본 번호)
· 자기보다 나은 사람만 올려다보는 사람들: 플루타르코스 『마음의 평정에 대하여』
· 상추 한 단과 한 오볼로스: 에픽테토스 『엥케이리디온』 25장
· 시장의 소크라테스 '내게 필요 없는 것이 이렇게 많구나': 디오게네스 라에르티오스 『철학자 열전』 2권 25장
· '예를 들어'로 시작하는 오늘날의 장면은 이해를 돕기 위한 예시입니다.

※ 영상 속 장면은 AI로 만든 이미지입니다.

#명상록 #마르쿠스아우렐리우스 #스토아철학"""
tags = ['명상록', '마르쿠스 아우렐리우스', '동창 모임', '비교', '남과 비교', '부러움', '열등감', '노후 인간관계', '60대', '50대', '인생 조언', '스토아 철학', '철학', '황제의 일기']
print(json.dumps({"title": lf22.TITLE, "description": desc, "tags": tags, "publish_at": os.environ["PUBLISH_AT"]}, ensure_ascii=False, indent=1))
