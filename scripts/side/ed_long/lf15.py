"""롱폼 B 목록 낭독 lf15 (12/16 17:30) 「'나중에' 하다 세월만 갈 때 시작하는 7가지 | 명상록」
계획 ed_longform_plan 12/16 행: 2권 · '미루다 끝나는 인생을 멈추는 7가지'(쇼츠 '미루는 습관' 1,580회 근거).
제목의 '미루다'는 verse_pool title 의 큰 소재 60일 규칙(쇼츠 ep27·ep62)에 걸림 → 50~60대가 입에 달고 사는 '나중에' 각도로 바꿔 통과.
인용 절은 전부 장부에서 안 쓴 절: 3.14 2.6 2.9 10.33 3.11 9.5 6.26 2.16 12.9 7.57 2.12. 주인공 권 2권(앞 편 lf14 는 5권).
황제(명일) 한 목소리. 첫 8줄 속도 0.95 + 쉼 0.6초, 그 뒤 0.86 + 1.3초. 명상록·황제 소개 없음.
항목마다 미루던 구체적인 일 하나: 여행 · 건강검진 · 가족사진 · 뜯지 않은 봉투 · 묵은 짐 · 아침 걷기 · 고맙다는 말.
실제 사례 — 생활 장면 7개(이름 없는 보편 장면) + 기록된 일화 3개(앞 편들에 안 쓴 것):
 세네카 '쉰이 되면 물러나고 예순이 되면 놓여나겠다'는 사람들(『인생의 짧음에 관하여』 3장),
 테베의 아르키아스 — 잔치에서 음모를 알리는 편지를 받고 '중대한 일은 내일'이라며 베개 밑에 넣었다가 그 밤에 죽음(플루타르코스 『펠로피다스』 10~11장),
 데모스테네스 — 땅 밑 연습실, 나가지 못하게 머리 한쪽을 밀어 버림(플루타르코스 『데모스테네스』 7장).
황제(e)와 현대 장면(m)은 한 화면에 섞지 않는다.

저장소 루트에서:
  python3 scripts/side/ed_long/lf15.py gen    → scripts/side/gen/EDL261216-lf15{e,s}.json(그림·썸네일) + voices_req.json(tag lf15)
  python3 scripts/side/ed_long/lf15.py spec   → spec_lf15.json
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
TAG = "lf15"
PFX = "lf15"
DAY = "261216"
EMPV = "tc_62d66c2d1523be99355fda02"   # 명일(황제) — 한 목소리
TEMPO = 0.86
GAP = 1.3
OPEN_N, OPEN_TEMPO, OPEN_GAP = 8, 0.95, 0.6   # 12/13 점검: 첫 30초에 절반이 나감 → 첫 8줄은 빠르고 촘촘하게
RETAKE = {"d095": 2}   # 12/16 조각 검사: 받아쓰기 0.45 → 문장 다듬고 take 2 · 0.9
TITLE = "'나중에' 하다 세월만 갈 때 시작하는 7가지 | 명상록"
THESIS = "나중에라는 날은 달력에 없으니, 미뤄 둔 일 하나에 오늘 날짜를 적고 가장 작은 조각부터 손을 대라"

LIGHT = ("Photorealistic cinematic film still, warm soft natural light, gentle amber and cream tones, medium contrast, bright, not dark, not gloomy, "
         "shallow depth of field, 35mm film look with subtle grain, horizontal 16:9.")
ROMAN = LIGHT + (" Ancient Roman setting only: stone, wood, clay, bronze, wool. No modern objects, no modern furniture, no glass, "
                 "no text, no letters, no readable writing, no logos.")
GREEK = LIGHT + (" Ancient Greek setting only: stone, wood, clay, bronze, wool. No modern objects, no glass, no text, no letters, no logos.")
MODERN = LIGHT + (" Present-day Korea, ordinary real life, clear faces. No ancient or Roman elements, no text, no readable screens, no logos.")
NATURE = LIGHT + " Timeless natural landscape. No buildings, no modern objects, no people, no text, no logos."
LAMP = "small flat open terracotta oil lamp shaped like a shallow saucer with one tiny flame at its spout, no chimney, no lantern, no glass"
EMP_REF = "social/side/gen/ref_emp_face.jpeg"
EMP_ID = ("The man is exactly the person in the reference image: the same face, the same curly grey hair and grey curly beard, "
          "brown tunic and red cloak with a round bronze brooch. Keep his face identical to the reference.")
EMP = "the same man as the reference image (Roman emperor Marcus Aurelius)"
NOP = " Empty scene with no people at all."
HANDS = " Only hands visible, no faces."
M = "a Korean man about 63 with neat side-parted grey hair and a brown quilted vest over a checked shirt"
W = "a Korean woman about 61 with short wavy grey-black hair and a soft green cardigan"

CARDS = {1: ("'나중에'는 달력에 없는 날이다", "No longer wander aimlessly"),
         2: ("내 몸 돌보는 일을 맨 뒤에 두지 마라", "Honor yourself while you can"),
         3: ("딱 좋은 때를 기다리지 마라", "There is no one who hinders you"),
         4: ("열기 싫은 봉투부터 열어라", "See it in its bare essence"),
         5: ("한 번에 다 하려 하지 마라", "Every duty is made up of parts"),
         6: ("의지를 믿지 말고 못 빠지게 만들어라", "Like the pancratiast, not the gladiator"),
         7: ("오늘을 덤으로 받은 날로 살아라", "Live the remainder which is allowed")}

# (장면, 종류, [줄...], 선택: (나눌 줄 위치, 두 번째 장면, 종류)) 종류: e=황제(grok+ref, 로마) / r=로마 / g=그리스 / m=현대 / n=자연 / c=번호 카드
# 줄 끝 [권.절] = 화면 위 출처 표기. 한 줄 = 녹음 한 줄.
G = [
 # ── 0초: 생활 장면 한 컷 + 얻는 것 한 줄 (빠르게)
 (f"{M} standing alone in a small home kitchen in the morning, looking at a faded photo of a blue seaside pinned on the refrigerator door with a round magnet, his hand resting on the door, a wistful, still face", "m", [
  "예순셋, 퇴직하면 꼭 가자던 바닷가 사진이, 삼 년째 냉장고 문에 그대로 붙어 있습니다.",
  "나중에, 나중에 하다 보낸 세월을 오늘 멈추게 해 줄 일곱 가지를, 황제가 남긴 문장과 실제 있었던 일로 짚어 드리겠습니다."]),

 # ── 1. 나중에는 달력에 없는 날이다 [3.14] — 여행 · 세네카
 ("c1", "c", ["첫 번째. 나중에라는 날은, 달력에 없는 날입니다."]),
 (f"an older Korean couple about 63 sitting at a kitchen table with an unused pair of new hiking boots still in an open shoebox and a folded paper map, looking at each other with rueful half-smiles, soft morning window light", "m", [
  "퇴직만 하면 가자고 했습니다. 그런데 막상 퇴직하고 나니, 손주 봐 주느라, 무릎이 시큰거려서, 또 한 해가 갑니다.",
  "새로 산 등산화는 아직 상자 안에 있고, 부부는 이제 그 여행 얘기를 잘 꺼내지 않습니다.",
  "안 가기로 정한 적은 한 번도 없습니다. 그저, 나중에 가자고 했을 뿐입니다."],
  (1, "a pair of brand-new unworn brown hiking boots in an open cardboard shoebox on a wooden floor beside an entrance, a thin layer of dust, soft daylight" + NOP, "m")),
 ("an elderly Roman philosopher with a bald head and a short white beard, in a cream wool toga, walking slowly beside two middle-aged Roman officials along a sunlit stone portico, listening to them with a knowing, slightly sad smile", "r", [
  "로마의 세네카도 이런 사람들을 날마다 보았습니다. 쉰이 되면 물러나 쉬겠다, 예순이 되면 모든 일에서 놓여나겠다.",
  "세네카는 되물었습니다. 그때까지 산다는 보증은 누가 해 주었느냐고. 『인생의 짧음에 관하여』에 남은 물음입니다.",
  "이천 년 전 사람들도 우리와 똑같이, 나중에라고 말하며 좋은 날을 뒤로 밀어 두고 있었던 것입니다."],
  (1, "a Roman sundial carved in pale stone in a quiet courtyard garden, a long sharp shadow across it, late afternoon sun" + NOP, "r")),
 (f"{EMP} standing beside a wooden shelf full of rolled scrolls in a stone room, holding one closed scroll in his hand and looking at the shelf with a sober, awakened face, clear morning light", "e", [
  "황제도 노년에 읽으려고 아껴 둔 글이 있었습니다. 그러나 어느 날, 자기 자신에게 이렇게 적습니다.",
  "더는 헤매지 마라. 너는 네가 남긴 기록도, 옛사람들의 행적도, 노년을 위해 따로 챙겨 둔 글들도 읽지 못할 것이다. [3.14]",
  "그러니 눈앞의 목표로 서둘러 가라. 헛된 희망을 버리고, 네 자신이 조금이라도 소중하다면, 할 수 있는 동안 스스로를 도와라.",
  "가장 하고 싶은 일을, 노년이라는 창고에 넣어 두지 말라는 뜻입니다. 그 창고의 문을 열 날이 올지, 아무도 모르기 때문입니다."],
  (2, f"{EMP} walking briskly out of a stone gateway into bright morning sunlight, cloak moving, a determined, clear face", "e")),
 (f"{M} at a kitchen table drawing a circle with a red pen on a paper wall calendar lying on the table, his wife about 61 leaning over his shoulder smiling, bright morning light", "m", [
  "오늘은 나중에라고 부르던 일 하나를 골라, 달력에 날짜를 적으십시오.",
  "멀리 못 가면 하루짜리라도 좋습니다. 날짜가 적히는 순간, 그 일은 꿈이 아니라 약속이 됩니다."]),

 # ── 2. 내 몸 돌보는 일을 맨 뒤에 두지 마라 [2.6] — 건강검진
 ("c2", "c", ["두 번째. 내 몸 돌보는 일을, 맨 뒤에 두지 마십시오."]),
 (f"{W} in a busy home kitchen in the morning, packing side dishes into containers for her grown children, pressing one hand against her sore lower back, a tired but uncomplaining face", "m", [
  "예를 들어 자식 반찬은 철마다 챙겨 보내면서, 정작 자기 건강검진 안내문은 두 해째 서랍에 들어 있습니다.",
  "남편 약은 시간 맞춰 챙기면서, 내 어깨가 아픈 것은 이러다 낫겠지 하고 넘깁니다.",
  "가족 일은 급한 일이고, 내 일은 늘 나중 일입니다. 그렇게 수십 년을 살아온 분이 참 많습니다."],
  (1, f"{W} sitting alone on the edge of a bed in the evening, rubbing her aching shoulder with a weary face, warm bedside light", "m")),
 (f"{EMP} washing his face with water from a bronze basin in a plain stone room at early morning, water drops on his beard, looking down at his own reflection with a tender, serious face", "e", [
  "황제는 자기 자신을 나무라듯 이렇게 적었습니다.",
  "영혼아, 너는 너 자신을 해치고 또 해치고 있구나. 스스로를 귀하게 대할 기회는, 머지않아 다시 오지 않을 것이다. [2.6]",
  "네 삶은 거의 끝나 가는데, 너는 스스로를 귀하게 여기지 않고, 네 행복을 남들의 마음속에 맡겨 두고 있다.",
  "남을 위해 산 세월이 잘못이라는 말이 아닙니다. 나를 귀하게 대하는 일에도, 정해진 때가 있다는 말입니다."],
  (2, "a plain bronze basin of still clear water on a stone table reflecting morning light from a window opening, a folded wool towel beside it" + NOP, "r")),
 (f"{W} walking out of a neighbourhood clinic entrance on a sunny morning, breathing in the fresh air with a light, relieved smile, trees along the street", "m", [
  "오늘은 전화 한 통이면 됩니다. 두 해를 넘긴 검진이나 치과 진료를, 이번 주 안에 예약하십시오.",
  "예약을 잡았으면, 그 날짜를 가족 누구에게든 알려 두십시오. 남에게 알린 약속은, 슬그머니 물리기가 어렵습니다.",
  "나를 돌보는 일은 욕심이 아닙니다. 가족이 가장 오래 기대고 싶은 사람이, 바로 당신이기 때문입니다."]),

 # ── 3. 딱 좋은 때를 기다리지 마라 [2.9][10.33] — 가족사진
 ("c3", "c", ["세 번째. 딱 좋은 때를, 기다리지 마십시오."]),
 ("a Korean living room wall with several framed old family photographs and one empty frame hanging among them, a comfortable sofa below, soft afternoon light" + NOP, "m", [
  "예를 들어 온 가족이 모여 사진 한 장 찍자는 말이, 명절마다 나옵니다.",
  "그런데 올해는 막내가 바쁘고, 내년에는 살 좀 빼고, 날이 풀리면, 새 옷을 한 벌 사고 나서.",
  "그렇게 조건이 다 갖춰지기를 기다리던 어느 해, 정작 사진 한가운데 앉으실 분이 안 계십니다."],
  (2, "an empty wooden armchair by a sunny window in a Korean living room, a knitted blanket folded over the armrest, quiet soft light" + NOP, "m")),
 (f"{EMP} standing in front of a closed wooden door in a stone corridor, pushing it open with one hand as bright light pours in, a calm, resolved face", "e", [
  "황제는 우리를 막는 것이 무엇인지 따져 보고, 이렇게 적었습니다.",
  "네가 속한 자연에 맞는 일을 늘 행하고 말하는 것. 그것을 막는 사람은 아무도 없다. [2.9]",
  "그는 다른 날, 더 단호하게 적었습니다. 주어진 재료로 할 수 있는 가장 옳은 일을 하는 것은 네 힘 안에 있다. 방해받고 있다는 핑계를 대지 마라. [10.33]",
  "주어진 재료라는 말이 중요합니다. 더 좋은 재료가 아니라, 지금 손에 있는 것으로 하라는 뜻입니다.",
  "좋은 때라서 하는 것이 아니라, 하고 나면 그날이 좋은 때였다는 것을 알게 됩니다."],
  (2, "a Roman potter's weathered hands shaping a simple clay bowl on a wheel in a sunlit workshop, wet clay, warm light" + HANDS, "r")),
 ("a three-generation Korean family squeezed together on a sofa in casual home clothes, laughing while the grandmother about 85 sits in the middle, a grown son stretching out his arm to take a group photo, bright warm daylight", "m", [
  "오늘은 완벽한 사진 대신, 지금 이 모습 그대로 한 장을 남기십시오. 머리가 헝클어져도, 한 사람이 빠져도 괜찮습니다.",
  "세월이 지나면, 잘 나온 사진이 귀한 것이 아니라, 찍어 둔 사진이 귀합니다."]),

 # ── 4. 열기 싫은 봉투부터 열어라 [3.11][9.5] — 아르키아스의 편지
 ("c4", "c", ["네 번째. 열기 싫은 봉투부터, 여십시오."]),
 ("a richly lit ancient Greek banquet at night, a plump middle-aged Theban magistrate with a wreath of leaves on his head reclining on a wooden couch, smiling carelessly as a messenger in a dusty travelling cloak holds out a small folded sealed letter to him, clay cups and grapes on a low table, warm firelight", "g", [
  "황제보다 오백 년도 더 앞선 그리스의 테베. 나라의 권력을 쥔 아르키아스가 잔치에서 술을 마시고 있었습니다.",
  "그때 아테네에서 온 사람이 편지 한 통을 내밀었습니다. 중대한 일이 적혀 있으니, 지금 바로 읽으시라고 했습니다.",
  "아르키아스는 웃으며 말했습니다. 중대한 일이라면, 내일 보지.",
  "그러고는 편지를 뜯지도 않은 채 베개 밑에 밀어 넣었습니다.",
  "그 편지에는, 바로 그날 밤 그를 죽이려는 사람들의 계획이 적혀 있었습니다.",
  "그는 그 밤을 넘기지 못했습니다. 플루타르코스는 중대한 일은 내일이라는 이 말이, 그 뒤 그리스 사람들의 속담이 되었다고 전합니다.",
  "편지 한 통을 펴서 읽는 데는, 술 한 잔 비울 시간이면 충분했습니다."],
  (3, "close-up of a small folded sealed papyrus letter half hidden under an embroidered cushion on a wooden banquet couch, a clay wine cup beside it, warm firelight" + NOP, "g")),
 (f"{M} sitting at a desk in the evening looking at an unopened plain white envelope in an open drawer, his hand hovering over it, a reluctant, uneasy face, warm desk lamp", "m", [
  "우리 서랍에도 그런 봉투가 있습니다. 병원에서 온 결과지, 보험 서류, 형제가 보낸 긴 문자.",
  "나쁜 소식일까 봐 안 여는 것이지만, 안 연다고 해서 그 안의 글자가 바뀌지는 않습니다."]),
 (f"{EMP} at a wooden table in daylight holding a small opened papyrus letter in both hands and reading it directly, steady eyes, an unflinching, composed face, sun on the table", "e", [
  "황제는 이럴 때 쓰는 방법을 적어 두었습니다.",
  "눈앞에 놓이는 것은 무엇이든 스스로 정의해 보라. 벌거벗은 본모습 그대로, 전체를 또렷이 보고, 그 진짜 이름을 자신에게 말해 주어라. [3.11]",
  "또 이렇게 경고했습니다. 무언가를 해서만이 아니라, 하지 않아서 잘못을 저지르는 일도 많다. [9.5]",
  "열어 보기 전에는 괴물이지만, 열고 나면 해야 할 일 한두 가지가 적힌 종이일 때가 많습니다."],
  (3, "an opened folded papyrus letter lying flat on a plain wooden table beside a broken wax seal, calm bright daylight" + NOP, "r")),
 (f"{M} sitting at the same desk by a bright morning window, opening a white envelope with a small paper knife, calm and businesslike, a cup of tea beside him", "m", [
  "오늘은 미뤄 둔 봉투 하나를 뜯고, 그 자리에서 다음에 할 일 한 줄만 적으십시오.",
  "혼자 열기 무서우면, 배우자나 자식을 옆에 앉혀 두고 여셔도 됩니다."]),

 # ── 5. 한 번에 다 하려 하지 마라 [6.26][2.16] — 묵은 짐
 ("c5", "c", ["다섯 번째. 한 번에 다 하려고, 하지 마십시오."]),
 (f"{W} standing at the doorway of a small storage room piled high with old boxes, bags and stacked photo albums, one hand on her hip, sighing with an overwhelmed face, daylight from behind her", "m", [
  "예를 들어 베란다 창고에는 삼십 년 묵은 짐이 쌓여 있습니다. 아이들 교과서, 안 쓰는 그릇, 앨범이 열 몇 권.",
  "언젠가 날 잡아 싹 정리해야지 하면서 문을 열었다가, 한숨만 쉬고 다시 닫습니다.",
  "게을러서가 아닙니다. 창고 전체를 한꺼번에 보니, 손이 나가지 않는 것입니다."]),
 (f"{EMP} sitting at a wooden table with a wax tablet in front of him, patiently pointing at it with a bronze stylus while a young boy in a wool tunic watches beside him, a gentle, unhurried face, sunlit stone room", "e", [
  "황제는 자기 이름을 예로 들어, 이 문제를 풀었습니다.",
  "누가 안토니누스라는 이름을 어떻게 쓰느냐고 묻는다면, 너는 목청을 높이겠느냐. 차분하게, 한 글자씩 짚어 주지 않겠느냐. [6.26]",
  "이 삶에서도 모든 의무는 작은 조각들로 이루어져 있음을 기억하라. 그 조각을 지키며, 네 앞에 놓인 일을 차례로 끝내라.",
  "로마 제국을 맡은 사람도, 하루를 한 글자씩 썼습니다. 이름 전체를 한 번에 쓰는 사람은 없습니다."],
  (2, "close-up of weathered hands placing one small square stone tile into a half-finished Roman floor mosaic, loose tiles in a clay bowl, warm sunlight" + HANDS, "r")),
 (f"{EMP} walking alone along a straight stone-paved Roman road lined with cypress trees in the morning, looking ahead with a steady purposeful face", "e", [
  "다만 조각에도 목적은 있어야 한다고 그는 덧붙입니다. 영혼이 스스로를 해치는 것은, 목적 없이 움직일 때다. 가장 작은 일이라도 목적을 두고 하라. [2.16]",
  "그러니 조각을 고를 때는, 이 일이 끝나면 무엇이 좋아지는지 먼저 한 번 떠올리면 됩니다."]),
 (f"{W} sitting on the floor in warm afternoon light with one open cardboard box beside her, holding up an old photo album and smiling at a page, a relaxed, happy face", "m", [
  "오늘은 창고가 아니라, 상자 하나만 꺼내십시오. 그리고 십오 분 뒤에는, 다 못 했어도 그만두십시오.",
  "아쉬울 때 멈추면, 내일 다시 손이 갑니다. 상자 하나씩이면, 못 열던 그 문도 언젠가 활짝 열립니다.",
  "그리고 상자를 하나 비운 날마다, 달력에 작은 동그라미를 그려 두십시오. 쌓인 짐보다 쌓인 동그라미가 먼저 눈에 들어올 것입니다."]),

 # ── 6. 의지를 믿지 말고 못 빠지게 만들어라 [12.9] — 데모스테네스
 ("c6", "c", ["여섯 번째. 의지를 믿지 말고, 못 빠지게 만들어 두십시오."]),
 ("a lean young ancient Greek man with an intense face, one half of his head shaved bare and the other half with short dark curly hair, in a simple wool tunic, practising a speech with one hand raised in an underground stone chamber lit by a shaft of light from a stairway", "g", [
  "그리스 최고의 연설가로 꼽히는 데모스테네스는, 처음부터 말을 잘하던 사람이 아니었습니다.",
  "플루타르코스에 따르면 그는 땅 밑에 연습실을 만들어 놓고, 날마다 내려가 목소리와 몸짓을 가다듬었습니다.",
  "그런데 자꾸 밖으로 나가고 싶어지자, 그는 자기 머리카락을 한쪽만 밀어 버렸습니다.",
  "그 꼴로는 창피해서 나갈 수가 없으니, 두세 달을 꼼짝없이 연습에 매달린 것입니다.",
  "그는 자기 의지가 강하다고 믿지 않았습니다. 빠져나갈 문을, 미리 닫아 두었을 뿐입니다."],
  (2, "an underground stone practice chamber in ancient Greece with steps leading up to daylight, a bronze hand mirror and a small iron razor on a wooden stool" + NOP, "g")),
 (f"{EMP} watching two wrestlers train bare-handed in a sunlit sandy Roman courtyard, arms folded, an attentive, approving face", "e", [
  "황제도 결심이 오래가지 못한다는 것을 잘 알았습니다. 그래서 이런 비유를 남겼습니다.",
  "원칙을 쓸 때는 칼 든 검투사가 아니라, 맨손으로 싸우는 격투 선수를 닮아라. [12.9]",
  "검투사는 쥐고 있던 칼을 떨어뜨리면 죽는다. 그러나 격투 선수에게는 언제나 제 손이 있으니, 쥐기만 하면 된다.",
  "새해 결심은 칼과 같아서 쉽게 떨어집니다. 몸에 붙은 약속과 습관은, 떨어뜨릴 수가 없습니다."],
  (2, "a short Roman sword lying dropped in the sand of an empty sunlit training yard, long shadow" + NOP, "r")),
 (f"{M} and another Korean man about 65 in light jackets walking briskly together along a riverside path at sunrise, chatting and laughing, golden light on the water", "m", [
  "아침 걷기를 자꾸 거르신다면, 결심을 더 세게 하지 마십시오. 대신 이웃 한 사람과, 몇 시에 어디서 만나자고 정하십시오.",
  "나와의 약속은 쉽게 어겨도, 문 앞에서 기다리는 사람은 바람맞히기 어렵습니다.",
  "혼자 하는 일이라면, 몇 시에 시작하겠다고 가족에게 말해 두는 것만으로도 빠져나갈 문 하나가 닫힙니다."],
  (1, "a pair of worn walking shoes placed neatly side by side by an apartment entrance door, ready for the morning, soft dawn light" + NOP, "m")),

 # ── 7. 오늘을 덤으로 받은 날로 살아라 [7.57][2.12] — 고맙다는 말
 ("c7", "c", ["일곱 번째. 오늘을, 덤으로 받은 날로 사십시오."]),
 (f"{M} in a cardigan leaving a hospital entrance on a bright spring day with his wife about 61 holding his arm, looking up at the trees and sky as if seeing them for the first time, moved, grateful eyes", "m", [
  "예를 들어 큰 수술을 받고 집으로 돌아온 날, 사람이 달라졌다는 이야기를 주변에서 종종 듣습니다.",
  "늘 보던 골목의 나무가 새로 보이고, 아내에게 평생 못 하던 고맙다는 말이 저절로 나옵니다.",
  "바뀐 것은 세상이 아닙니다. 오늘이 당연한 날이 아니라, 덤으로 받은 날이 되었을 뿐입니다."],
  (1, "a quiet Korean residential alley with a large tree full of fresh green leaves glowing in morning sunlight, dappled shadows on a wall" + NOP, "m")),
 (f"{EMP} sitting on a rock on a hillside at sunrise, red cloak around his shoulders, warm golden light on his face, eyes softly open toward the sun, a grateful, serene expression", "e", [
  "황제는 날마다 그 마음으로 돌아가는 길을, 이렇게 적어 두었습니다.",
  "네가 이미 죽었다고, 지금까지의 삶은 다 끝났다고 여겨라. 그리고 덤으로 주어진 나머지를, 자연에 맞게 살아라. [7.57]",
  "또 이렇게 적었습니다. 모든 것은 얼마나 빨리 사라지는가. 몸은 우주 속으로, 그 몸에 대한 기억은 시간 속으로. [2.12]",
  "겁을 주려는 말이 아닙니다. 사라질 것을 아는 사람만이, 오늘 할 말을 오늘 한다는 뜻입니다.",
  "오늘 아침 눈을 떴다면, 그 하루는 이미 선물로 도착해 있습니다."],
  (2, "golden sunrise over soft rolling hills with thin mist in the valley and a single old olive tree" + NOP, "n")),
 (f"an older Korean couple about 62 sitting side by side on a wooden bench in a small garden in the evening, the husband saying something shyly and the wife laughing with moist eyes, warm golden light", "m", [
  "오늘 저녁에는 가장 가까운 사람에게, 미뤄 둔 고맙다는 말을 한마디만 하십시오.",
  "쑥스러우면 문자도 좋습니다. 이유를 한 가지만 붙이면, 그 말은 오래 남습니다."]),

 # ── 정리
 (f"{EMP} standing in a sunlit palace garden in late afternoon beside a stone sundial, one hand resting on it, looking toward the viewer with a composed, kindly face", "e", [
  "일곱 가지를 다시 짚어 보겠습니다.",
  "첫째, 나중에는 달력에 없는 날이니, 날짜를 적으십시오. 둘째, 내 몸 돌보는 일을 맨 뒤에 두지 마십시오.",
  "셋째, 딱 좋은 때를 기다리지 마십시오. 넷째, 열기 싫은 봉투부터 여십시오.",
  "다섯째, 한 번에 다 하려 하지 말고, 상자 하나만 꺼내십시오. 여섯째, 의지를 믿지 말고, 못 빠지게 만들어 두십시오.",
  "그리고 일곱째, 오늘 하루를 덤으로 받은 날처럼 사십시오."],
  (3, "a wide view of a peaceful Roman villa garden at golden hour, gravel path, laurel hedges and a round stone basin of water" + NOP, "r")),
 # ── 맺음
 (f"{EMP} standing at an open window of a stone room at dusk beside a {LAMP}, looking out at a violet and gold evening sky with a calm, warm face", "e", [
  "미루는 마음은 나쁜 마음이 아닙니다. 잘하고 싶어서, 다치기 싫어서 생기는 마음입니다.",
  "다만 그 마음에게, 남은 날까지 통째로 맡기지는 마십시오.",
  "일곱 가지를 다 하실 필요는 없습니다. 한 가지, 그것도 가장 작은 조각 하나면 됩니다.",
  "지나간 세월은 돌려받지 못해도, 오늘 저녁은 아직 손도 대지 않은 채 남아 있습니다."],
  (3, "a calm seaside at sunset with gentle waves on an empty sandy beach, gold and soft blue sky" + NOP, "n")),
 (f"an older Korean couple about 63 standing on an empty beach at sunset, trousers rolled up, waves around their feet, holding hands and laughing, golden light", "m", [
  "냉장고에 붙은 그 바닷가도, 사진 속에서 당신을 기다린 것이 아니라, 바로 그 자리에 늘 있었습니다.",
  "오늘, 날짜 하나만 적고 편히 주무시기 바랍니다."]),
]
ALT = {g: e[3] for g, e in enumerate(G, 1) if len(e) > 3}
G = [e[:3] for e in G]

# 썸네일 3장 — 모두 황제(그 편 상황 속). 머리말·꼬리말은 scripts/side/gen/EDL261213-thv.json 과 같고 가운데 상황 문장만 바꾼다.
# 12/14 교훈: 세 장의 빛을 처음부터 푸른 새벽 / 강한 노을 / 붉은 방 낮으로 갈라 만든다.
THV_TAIL = (" Ancient Roman setting only: stone, wood, clay, bronze, wool. No modern objects, no modern furniture, no glass. Photorealistic cinematic film still, shallow depth of field. "
            "Composition for a horizontal 16:9 frame: the man is on the right side, his head and shoulders large, his face filling the right 40 percent of the frame with eyes in the upper third; "
            "the left 55 percent of the frame is a soft out-of-focus darker background with no objects and no people. Rich warm colours, crisp sharp detail on the skin and eyes, strong readable emotion on his face. No text, no letters, no logos.")
THV_TAIL_BRIGHT = THV_TAIL.replace("soft out-of-focus darker background", "soft out-of-focus bright sunlit background")
THUMBS = {
 f"{PFX}te_1": ("He holds up his fist at chest height and golden sand streams out between his fingers, he watches it run out with wide, startled, regretful eyes and slightly parted lips, "
                "strong vivid orange sunset light behind him and on his face." + THV_TAIL_BRIGHT),
 f"{PFX}te_2": ("He sits on the edge of a simple wooden bed at daybreak, a wool blanket slipping from his shoulders, one hand gripping his forehead, with a pained, regretful, sleepless face, "
                "cool clear pale blue dawn light flooding in from a window opening, pale blue-grey stone walls, bright and airy." + THV_TAIL_BRIGHT),
 f"{PFX}te_3": ("He sits behind a wooden table stacked high with rolled scrolls and stares straight at the camera with a stern, urgent, warning look, brows lowered, one finger pressed firmly on the table, "
                "a deep crimson red painted plaster wall behind him, strong warm side light." + THV_TAIL),
 f"{PFX}te_4": ("He stands in a bright white marble courtyard at noon pointing down at a stone sundial beside him, looking straight at the camera with an urgent, serious, insistent expression, "
                "brilliant white sunlight, clear blue sky, high-key." + THV_TAIL_BRIGHT),
}
REDO = {   # 12/16 격자: 손목시계 · 유리창 · 플라스틱 물레 · 현대 소파와 펼친 편지 · 도장 손잡이 · 조명 받침대처럼 보이는 배경
 "lf15s_04": "an elderly Roman philosopher with a bald head and a short white beard, in a cream wool toga, in conversation with one middle-aged Roman man in a brown wool tunic on a sunlit stone portico, seen from the chest up, bare forearms, a knowing, slightly sad smile",
 "lf15s_09b": "close-up of a plain bronze basin of still clear water on a rough stone table in front of a bare stone wall, a folded undyed wool cloth beside it, soft morning sun" + NOP,
 "lf15s_13b": "close-up of an ancient Roman potter's weathered hands shaping a simple clay bowl on a rough wooden kick-wheel, rough stone wall behind, wet clay, warm sunlight" + HANDS,
 "lf15s_16b": "close-up of a small tightly folded papyrus letter tied with string and closed with a lump of red clay, half tucked under a coarse wool cushion on an ancient Greek wooden couch, a clay wine cup beside it, warm firelight" + NOP,
 "lf15s_18b": "an unrolled short papyrus scroll lying flat on a rough ancient wooden table beside a clay cup, broken pieces of red wax next to it, calm bright daylight" + NOP,
 "lf15e_27": f"{EMP} standing with folded arms at the edge of a sunlit sandy Roman courtyard, behind him far away two bare-handed wrestlers grappling in front of a plain stone wall, nothing else in the background, an attentive, approving face",
}
CROP = {"lf15r_16b": "lf15r_16c"}   # 12/16 긴 의자가 현대 소파로 보여 봉인된 편지 그림으로 바꿈
SRC_RE = re.compile(r"\s*\[([^\]]+)\]\s*$")


def prompt_of(scene, kind):
    if kind == "e": return EMP_ID + " " + scene + ". " + ROMAN
    return scene + ". " + {"r": ROMAN, "g": GREEK, "n": NATURE, "m": MODERN}[kind]


def rows():
    out = []; n = 0
    for g, (scene, kind, lines) in enumerate(G, 1):
        if kind == "c": img = scene
        else:
            img = f"{PFX}{'e' if kind == 'e' else 's'}_{g:02d}"
            if img in REDO: img, scene = PFX + "r_" + img.split("_", 1)[1], REDO[img]
        for i, t in enumerate(lines):
            n += 1; gg, im, sc, kd = g * 10, img, scene, kind
            if g in ALT and i >= ALT[g][0]:
                _, sc, kd = ALT[g]; gg = g * 10 + 1; im = f"{PFX}{'e' if kd == 'e' else 's'}_{g:02d}b"
                if im in REDO: im, sc = PFX + "r_" + im.split("_", 1)[1], REDO[im]
            m = SRC_RE.search(t); src = m.group(1) if m else None; im = CROP.get(im, im)
            out.append({"k": f"d{n:03d}", "n": n, "g": gg, "img": im, "scene": sc, "kind": kd, "emp": True,
                        "text": SRC_RE.sub("", t).strip(), "src": src})
    return out


def jobs():
    E_, S_ = [], []; seen = set(); INV = {v: k for k, v in CROP.items()}
    for r in rows():
        r["img"] = INV.get(r["img"], r["img"])
        if r["kind"] == "c" or r["img"] in seen: continue
        seen.add(r["img"])
        p = prompt_of(r["scene"], r["kind"])
        if r["kind"] == "e":
            assert len(p) <= 1100, (r["img"], len(p))
            E_.append({"id": r["img"], "kind": "image", "endpoint": "xai/grok-imagine-image-2.0", "ref": [EMP_REF], "body": {"aspect_ratio": "16:9", "prompt": p}})
        else:
            assert len(p) <= 1000, (r["img"], len(p))
            S_.append({"id": r["img"], "kind": "image", "endpoint": "z-image/turbo", "raw_prompt": True, "body": {"prompt": p, "aspect_ratio": "16:9"}})
    T_ = []
    for k, v in THUMBS.items():   # 썸네일: 황제 얼굴(te_)은 grok+ref, 현대인 얼굴은 z-image
        if "te_" in k:
            E_.append({"id": k, "kind": "image", "endpoint": "xai/grok-imagine-image-2.0", "ref": [EMP_REF], "body": {"aspect_ratio": "16:9", "prompt": EMP_ID + " " + v}})
        else:
            T_.append({"id": k, "kind": "image", "endpoint": "z-image/turbo", "raw_prompt": True, "body": {"prompt": v, "aspect_ratio": "16:9"}})
    return E_, S_, T_


def gen():
    E_, S_, T_ = jobs(); R_ = rows(); gd = os.path.join(ROOT, "scripts/side/gen")
    if len(sys.argv) > 2 and sys.argv[2] == "redo":
        J = [j for j in E_ + S_ + T_ if j["id"].startswith(PFX + "r_")]
        json.dump(J, open(os.path.join(gd, f"EDL{DAY}-lf15{sys.argv[3] if len(sys.argv) > 3 else 'r'}.json"), "w"), ensure_ascii=False, indent=1)
        print(f"다시 만들 그림 {len(J)}장"); return
    if len(sys.argv) <= 2 or sys.argv[2] == "img":
        json.dump(E_, open(os.path.join(gd, f"EDL{DAY}-lf15e.json"), "w"), ensure_ascii=False, indent=1)
        json.dump(S_ + T_, open(os.path.join(gd, f"EDL{DAY}-lf15s.json"), "w"), ensure_ascii=False, indent=1)
    if len(sys.argv) <= 2 or sys.argv[2] == "voice":
        V = []
        for r in R_:
            rt = r["k"] in RETAKE
            V.append({"name": r["k"], "id": EMPV, "line": r["text"], "emotion": "tonedown",
                      "tempo": 0.9 if rt else (OPEN_TEMPO if r["n"] <= OPEN_N else TEMPO), **({"take": RETAKE[r["k"]]} if rt else {})})
        json.dump({"requested": "2026-12-16T09:10", "note": "lf15 나중에 하다 세월만 갈 때 7가지 · 황제 명일 첫 8줄 0.95 뒤 0.86", "tag": TAG, "keep": True,
                   "lang": "kor", "model": "ssfm-v30", "emotion": "tonedown", "tempo": 1.0, "voices": [v for v in V if not RETAKE or v["name"] in RETAKE]},
                  open(os.path.join(ROOT, "scripts/side/voices_req.json"), "w"), ensure_ascii=False, indent=1)
    print(f"그림 황제 {len(E_)}장 · 배경 {len(S_)}장 · 썸네일 {len(T_)}장 · 녹음 {len(R_)}줄 · 글자 {sum(len(r['text']) for r in R_)}")


def subs_of(txt):
    out = []
    for s in re.split(r"(?<=[.?])\s+", txt.strip()):
        if len(s) <= 40 or ", " not in s: out.append(s); continue
        parts = s.split(", "); best = min(range(1, len(parts)), key=lambda i: abs(len(", ".join(parts[:i])) - len(s) / 2))
        out += [", ".join(parts[:best]) + ",", ", ".join(parts[best:])]
    return out


def label(src):
    return f"명상록 {src.replace('.', '권 ', 1)}절"


def spec():
    R_ = rows()
    vf = {r["k"]: f"voice_{TAG}_{r['n']:02d}_{r['k']}.mp3" for r in R_}
    import glob
    for k in vf:   # 나눠 받거나 다시 받은 줄 — 실제 파일 이름을 찾아 쓴다(다시 받은 줄은 번호가 가장 작은 파일)
        hit = sorted(glob.glob(os.path.join(ROOT, "social/side/voice_samples", TAG, f"voice_{TAG}_*_{k}.mp3")))
        if hit:
            num = lambda f: int(os.path.basename(f).split("_")[2])
            vf[k] = os.path.basename(min(hit, key=num) if k in RETAKE and len(hit) > 1 else max(hit, key=num))
    subs = {r["k"]: subs_of(r["text"]) for r in R_}
    shots = [{"type": "black", "dur": 0.3, "fixed": True}]
    groups = {}
    for r in R_: groups.setdefault(r["g"], []).append(r)
    j = 0; prev = None
    for g, rs in sorted(groups.items()):
        if rs[0]["kind"] == "c":
            num = int(rs[0]["img"][1:]); ttl, en = CARDS[num]; prev = "c"
            shots.append({"type": "card", "num": str(num), "num_size": 220, "title": ttl, "en": en, "voice": [r["k"] for r in rs], "dur": 4.5,
                          "pre": 0.9, "post": 1.2, "nocap": True, "sfx": [["paper_3.mp3", 0.25, 0.4]]})
            continue
        s = {"type": "still", "src": rs[0]["img"], "voice": [r["k"] for r in rs], "pre": 0.3 if j == 0 else 0.6, "gap": OPEN_GAP if all(r["n"] <= OPEN_N for r in rs) else GAP, "post": 0.6 if all(r["n"] <= OPEN_N for r in rs) else 1.0,
             "move": {"zoom": [1.0, 1.07] if j % 2 == 0 else [1.07, 1.0]}}
        if j > 0 and prev != "c": s.update({"tin": "dissolve", "fin": 0.8})
        srcs = [r["src"] for r in rs if r["src"]]
        if srcs:
            s["overlays"] = [{"kind": "caption", "text": " · ".join(dict.fromkeys(label(x) for x in srcs)), "at": 0.4, "pos": "top", "left": 150}]
        shots.append(s); j += 1; prev = rs[0]["kind"]
    shots.append({"type": "finale", "dur": 10.0, "voice": [], "pre": 0.8, "gap": 0.8, "post": 1.0, "nocap": True, "tin": "black",
                  "slogan": "매일 밤, 황제처럼 생각하라", "prev_kicker": "다른 이야기  ·  황제의 일기", "amb": ["wind_2.mp3", 0.15], "sfx": []})
    n = len(shots); q = n // 3
    mus = [{"file": f, "at_shot": a, "offset": 0.3, "start": 0, "until_shot": b, "vol": 0.08, "fin": 4, "fout": 4}
           for f, a, b in [("cinematic_2.mp3", 1, q), ("sad_3.mp3", q, 2 * q), ("cinematic_1.mp3", 2 * q, n)]]
    S = {"root": "../../..", "gen_dir": "social/side/gen", "sfx_dir": "social/side/ed_long/sfx", "music_dir": "social/side/ed_long/music", "out_dir": "_long",
         "intro": {"logo": "docs/emperor/profile_final.png"}, "monologue_fx": "highpass=f=70,", "narr_fx": "", "voice_gain": {"mono": 3.8, "narr": 1.2, "cast": 1.2},
         "cap_scale": 1.35, "corner_logo": "scripts/side/ed_long/corner_logo.png",
         "id": "edl_lf15", "voice_dir": f"social/side/voice_samples/{TAG}", "voice_files": vf, "subs": subs,
         "monologue_voices": [r["k"] for r in R_], "music": mus, "shots": shots, "cast_voices": []}
    json.dump(S, open(os.path.join(HERE, "spec_lf15.json"), "w"), ensure_ascii=False, indent=1)
    print(f"장면 {n}개")


if __name__ == "__main__":
    {"gen": gen, "spec": spec}[sys.argv[1]]()
