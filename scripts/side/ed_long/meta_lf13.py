"""lf13(이익 앞에서 양심을 지키는 사람의 7가지, B 목록 낭독) 유튜브 업로드 정보. 목차 시간은 plan_edl_lf13.json 의 장면 시작 시각.
저장소 루트에서: PUBLISH_AT=2026-12-13T08:30:00Z python3 scripts/side/ed_long/meta_lf13.py > /home/claude/up/meta_lf13.json
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lf13
plan = json.load(open('scripts/side/ed_long/plan_edl_lf13.json'))
spec = json.load(open('scripts/side/ed_long/spec_lf13.json'))
R = lf13.rows()
# 장면(shot)마다 첫 목소리 이름 → 시작 시각
k_at = {}
for i, sh in enumerate(spec['shots']):
    for v in (sh.get('voice') or [])[:1]: k_at[v] = plan[i]['t0']
CH = [("양심은 큰돈 앞에서가", "작은 이익 앞에서 무너지는 양심"),
      ("첫 번째.", "1. 약속을 깨게 하는 이익은 이익이 아니다"),
      ("두 번째.", "2. 커튼 뒤가 필요한 일은 하지 마라"),
      ("세 번째.", "3. 정의보다 큰 이익은 없다"),
      ("네 번째.", "4. 남을 속이면 내가 먼저 다친다"),
      ("다섯 번째.", "5. 맡은 것은 돌려줄 것처럼 다뤄라"),
      ("여섯 번째.", "6. 아무도 몰라줘도 바른 쪽에 서라"),
      ("일곱 번째.", "7. 손해보다 옳은지를 먼저 물어라"),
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

desc = """도장 하나, 영수증 한 장, 모른 척 한 번이면 이익이 남는 순간. 양심은 큰돈이 아니라 아무도 모를 것 같은 작은 이익 앞에서 먼저 무너집니다. 이익 앞에서 양심을 지키는 사람의 일곱 가지입니다.
제국의 금고를 손에 쥐었던 황제는 '약속을 깨게 하거나 겉과 속이 다르게 만드는 것을 결코 이로운 것으로 여기지 마라'고 적었습니다.
맹세를 지켜 적에게 돌아간 레굴루스, 모두가 볼 수 있는 집을 지어 달라던 드루수스, 피로스의 금을 거절한 파브리키우스, 맡은 돈을 탐냈던 글라우코스, 원로원에 금고를 청한 마르쿠스, 자기 이름을 도편에 써 준 아리스테이데스, 부당한 명령을 거부한 소크라테스의 실제 이야기와 함께 들려드립니다.

[목차]
""" + "\n".join(f"{mmss(t)} {n}" for t, n in toc) + f"""

[인용·출처]
· 마르쿠스 아우렐리우스 『명상록』 {med_txt} (George Long 영역본 번호)
· 레굴루스: 키케로 『의무론』 3권 99~100
· 리비우스 드루수스의 집: 벨레이우스 파테르쿨루스 『로마사』 2권 14
· 파브리키우스와 피로스: 플루타르코스 『영웅전』 피로스 20
· 글라우코스: 헤로도토스 『역사』 6권 86
· 마르쿠스와 원로원의 금고: 카시우스 디오 『로마사』 71(72)권 33
· 아리스테이데스의 도편: 플루타르코스 『영웅전』 아리스테이데스 7
· 소크라테스와 살라미스의 레온: 플라톤 『소크라테스의 변론』 32c~d
· '예를 들어'로 시작하는 오늘날의 장면은 이해를 돕기 위한 예시입니다.

※ 영상 속 장면은 AI로 만든 이미지입니다.

#명상록 #마르쿠스아우렐리우스 #스토아철학"""
tags = ['명상록', '마르쿠스 아우렐리우스', '양심', '정직', '이익', '유혹', '인생 조언', '스토아 철학', '소크라테스', '플루타르코스', '중년', '철학', '황제의 일기']
print(json.dumps({"title": lf13.TITLE, "description": desc, "tags": tags, "publish_at": os.environ["PUBLISH_AT"]}, ensure_ascii=False, indent=1))
