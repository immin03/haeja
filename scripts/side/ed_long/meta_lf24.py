"""lf24(쉬어도 쉬어지지 않는 머리, 생각을 하나씩 끄는 명상록 1시간, E 수면) 유튜브 업로드 정보. 목차 시간은 plan_edl_lf24.json 의 장면 시작 시각.
저장소 루트에서: PUBLISH_AT=2027-01-02T12:00:00Z python3 scripts/side/ed_long/meta_lf24.py > /home/claude/up/meta_lf24.json
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lf24
plan = json.load(open('scripts/side/ed_long/plan_edl_lf24.json'))
R = lf24.rows()
grp = sorted({r['g'] for r in R}); g_at = {g: plan[i + 1]['t0'] for i, g in enumerate(grp)}
assert all(plan[i + 1]['type'] == 'still' for i in range(len(grp)))
CH = [("예순넷, 일찍 불을 끄고", "몸은 쉬었는데 머리는 안 쉰 날"),
      ("오늘 밤은 그 말들을", "몸 눕히기 · 숨"),
      ("이제 머릿속을, 불이 켜진", "불 켜진 집 — 지금 내 마음에 무엇이 있는가"),
      ("불을 끄러 가기 전에", "가장 밝은 방을 멀리서 보기"),
      ("머릿속 소리에 대해", "세네카의 목욕탕 위 방"),
      ("첫째 방은", "1. 할 일의 방"),
      ("둘째 방은", "2. 남의 말의 방"),
      ("셋째 방은", "3. 걱정의 방"),
      ("넷째 방은", "4. 쉬면 안 될 것 같은 방 — 묵혀 두는 밭"),
      ("다섯째 방은", "5. 지난 일의 방"),
      ("여기서 잠시, 한 노인의 하루", "일흔일곱 스푸린나의 하루"),
      ("여섯째 방은", "6. 화면의 방"),
      ("일곱째 방은", "7. 계산의 방"),
      ("여덟째 방은", "8. 기대의 방"),
      ("아홉째 방은", "9. 몸의 방"),
      ("열째 방은", "10. 나를 탓하는 방"),
      ("열한째 방은", "11. 내일의 방"),
      ("불을 거의 다 껐습니다", "바람에 흩날리는 잎"),
      ("이제 집 안의 방들이", "모든 방을 비추는 하나의 빛"),
      ("하나만 더, 곁에 두겠습니다", "좋은 일을 구슬처럼 잇기"),
      ("이제 숨을 세어 보겠습니다", "숨 세기"),
      ("이제 몸 전체를", "몸 전체를 한 번 더 · 밤비"),
      ("나는 막사의 등불을, 더 낮춥니다", "다시 짚고 잠으로")]
toc = []
for pre, name in CH:
    r = next(r for r in R if r['text'].startswith(pre)); toc.append((g_at[r['g']] if toc else 0.0, name))
assert [t for t, _ in toc] == sorted(t for t, _ in toc), toc
mmss = lambda t: f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{int(t % 60):02d}" if t >= 3600 else f"{int(t // 60)}:{int(t % 60):02d}"

med = sorted({r['src'] for r in R if r['src']}, key=lambda s: tuple(int(x) for x in s.split('.')))
by_book = {}
for s in med: b, c = s.split('.'); by_book.setdefault(int(b), []).append(c)
med_txt = ", ".join(f"{b}권 " + "·".join(f"{c}절" for c in cs) for b, cs in sorted(by_book.items()))

desc = """몸은 하루 종일 쉬었는데 머리는 한 번도 쉬지 않은 날. 머릿속을 불이 켜진 큰 집으로 보고, 할 일·남의 말·걱정·지난 일·계산·내일까지 방마다 켜진 불을 하나씩 끄는 한 시간입니다.
'지금 내 마음에 무엇이 있는가. 두려움인가, 의심인가, 바라는 마음인가.' 방의 이름을 불러 주고 불을 끄면, 마지막에는 모든 방을 고루 비추는 하나의 고요한 빛만 남습니다.
목욕탕 위층에서 살았던 세네카의 편지, 쉬는 마음에 대한 세네카의 글, 일흔일곱 노인 스푸린나의 하루를 적은 플리니우스의 편지를 함께 담았습니다. 듣다가 잠드셔도 됩니다.

[목차]
""" + "\n".join(f"{mmss(t)} {n}" for t, n in toc) + f"""

[인용·출처]
· 마르쿠스 아우렐리우스 『명상록』 {med_txt} (George Long 영역본 번호)
· 세네카 『도덕 서한』 56 (목욕탕 위층의 소리, 마음이 들끓으면 동네가 조용한들 무슨 소용)
· 세네카 『마음의 평정에 대하여』 17장 (소크라테스·카토·스키피오의 쉼, 쉬지 않는 밭은 지친다)
· 소 플리니우스 『서한집』 3권 1 (스푸린나의 하루)
· 오늘날의 장면은 이해를 돕기 위한 예시입니다.

※ 영상 속 장면은 AI로 만든 이미지입니다.

#명상록 #마르쿠스아우렐리우스 #수면낭독"""
tags = ['명상록', '마르쿠스 아우렐리우스', '누워서 듣는', '수면 낭독', '잠잘 때 듣는', '1시간', '생각 끄기', '머리 쉬기', '마음 정리', '60대', '50대', '세네카', '스토아 철학', '황제의 일기']
print(json.dumps({"title": lf24.TITLE, "description": desc, "tags": tags, "publish_at": os.environ["PUBLISH_AT"]}, ensure_ascii=False, indent=1))
