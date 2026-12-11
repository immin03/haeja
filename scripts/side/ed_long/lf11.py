"""롱폼 B 목록 낭독 lf11 (12/11 17:30) 「내가 한없이 작게 느껴질 때 7가지 | 명상록」
계획 ed_longform_plan 12/11 행: 9권 · 출발점 9.30 + 6.36 (12.32 는 이미 쓴 절이라 같은 뜻의 안 쓴 절 5.24 로).
인용 절은 전부 ed_verse_use 장부에서 안 쓴 절(verse_pool.py pool). 12/12~12/13 계획 행의 출발 절(10.5 10.6 5.8 3.7 3.12)은 피한다.
황제(명일) 한 목소리, 속도 0.86 + 줄 사이 쉼 1.3초. 대표 12/6: 소개 없이 0초부터 본론, 항목마다 실제 사례 + 새 구절 + 오늘 할 일 한 줄.
실제 사례 출처:
 스키피오의 꿈 — 하늘에서 본 땅이 너무 작아 로마 제국이 부끄러웠다(키케로 『국가론』 6권 16),
 메네니우스 아그리파의 '배와 팔다리' 이야기로 성산에 떠난 평민을 설득(리비우스 『로마사』 2권 32),
 노예 시절 에픽테토스 — 주인이 다리를 비틀자 '그러다 부러집니다', 부러지자 '부러진다고 하지 않았습니까'(오리게네스 『켈수스 반박』 7권 53),
 킨키나투스가 작은 밭에서 일하다 독재관이 되어 16일 만에 자리를 내놓고 밭으로 돌아감(리비우스 『로마사』 3권 26~29),
 소크라테스가 『구름』 공연 때 관객석에서 일어나 서 있음(아일리아노스 『잡다한 역사』 2권 13),
 카이사르가 가데스에서 알렉산드로스 상을 보고 탄식(수에토니우스 『카이사르』 7),
 아낙사고라스가 하늘을 가리키며 '나는 내 고향을 무척 아낀다'(디오게네스 라에르티오스 『철학자 열전』 2권 7).
황제(e)와 현대 장면(m)은 한 화면에 섞지 않는다.

저장소 루트에서:
  python3 scripts/side/ed_long/lf11.py gen    → scripts/side/gen/EDL261211-lf11{e,s}.json(그림·썸네일) + voices_req.json(tag lf11)
  python3 scripts/side/ed_long/lf11.py spec   → spec_lf11.json
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
TAG = "lf11"
PFX = "lf11"
DAY = "261211"
EMPV = "tc_62d66c2d1523be99355fda02"   # 명일(황제) — 한 목소리
TEMPO = 0.86
GAP = 1.3
RETAKE = {"d033": 2, "d042": 2}   # 12/11 조각 검사: 소리 끌림 0.67·0.72초 → take 2 · 0.9
TITLE = "내가 한없이 작게 느껴질 때 7가지 | 명상록"
THESIS = "누구나 우주 앞에서는 작으니, 남과 재지 말고 내 자리에서 내 몫을 다하면 그것으로 온전하다"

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
M = "a Korean man about 58 with short greying hair and a grey cardigan"
W = "a Korean woman about 56 with shoulder-length permed hair and a cream knit sweater"

CARDS = {1: ("작은 것은 나만이 아니다", "All the sea is a drop"),
         2: ("나는 부품이 아니라 몸의 한 지체다", "I am a member of the whole"),
         3: ("알아주는 이가 없어도 큰 사람이 있다", "Divine, and known by no one"),
         4: ("작은 일도 그 자리에서 완성된다", "I have what is my own"),
         5: ("나를 작게 보는 눈부터 살펴라", "What kind of judges are they?"),
         6: ("남의 길이 아니라 내 길을 보라", "Look straight to your own nature"),
         7: ("작아질 때는 눈을 높이 들어라", "Look down from above")}

# (장면, 종류, [줄...]) 종류: e=황제(grok+ref, 로마) / r=로마 배경·로마인(z-image, 황제 없음) / g=그리스 / m=현대(z-image) / n=자연 / c=번호 카드
# 줄 끝 [권.절] = 화면 위 출처 표기. 한 줄 = 녹음 한 줄.
G = [
 # ── 0초: 핵심 한 줄
 (f"{M} sitting alone on a bench at a bus stop in the late afternoon, shoulders hunched, looking down at his hands, tall glass office towers blurred behind him, soft golden light", "m", [
  "내가 한없이 작게 느껴지는 날, 정말로 작아진 것은 내가 아니라, 나를 바라보는 눈의 높이입니다.",
  "친구는 승진했다는데 나는 제자리이고, 회의에서 한 말은 아무도 기억하지 못하고, 집에 와서도 내 자리가 어디인지 모르겠는 날이 있습니다.",
  "그런 날에는 세상이 다 큰데, 나만 점처럼 작아 보입니다."]),
 (f"{EMP} standing alone on a hilltop at dawn above a wide river valley with a distant Roman camp, his red cloak moving in the wind, looking out over the land with a quiet, humble face", "e", [
  "한 제국을 다스리던 사람도, 이 작아지는 마음을 알았습니다.",
  "그래서 그는 자기 자신에게 쓴 글에서, 작아지는 날 꺼내 볼 생각들을 거듭 적어 두었습니다.",
  "내가 한없이 작게 느껴질 때 기억할 일곱 가지를, 그의 기록과 실제로 있었던 일로 하나씩 짚어 보겠습니다."]),

 # ── 1. 작은 것은 나만이 아니다 [6.36][5.24]
 ("c1", "c", ["첫 번째. 작은 것은, 나만이 아닙니다."]),
 (f"{M} walking home alone at night from a restaurant after a school reunion dinner, loosening his tie, a quiet tired face under warm street lights", "m", [
  "예를 들어 오랜만의 동창 모임에서 돌아오는 길.",
  "누구는 사업이 잘되고, 누구는 자식 자랑이 길고, 나는 할 말이 없어서 잔만 만지작거리다 왔습니다."]),
 ("an ancient Roman nobleman asleep on a simple wooden bed in a stone room at night, and above him through the open roof a vast starry sky with the Milky Way glowing, a dreamlike soft light", "r", [
  "키케로는 『국가론』에 스키피오라는 장군의 꿈 이야기를 남겼습니다.",
  "꿈속에서 그는 하늘 높이 올라가 땅을 내려다보았습니다.",
  "땅이 너무도 작아 보여서, 그 한 점에 붙어 있는 우리 로마 제국이 부끄러워졌다고, 그는 말합니다. 세상을 호령하던 제국이, 위에서 보니 점 하나였던 것입니다."]),
 (f"{EMP} reading a scroll by a {LAMP} on a stone table in a quiet tent at night, a calm thoughtful face", "e", [
  "황제는 이것을 매일 떠올렸습니다.",
  "아시아도 유럽도 우주의 한 구석이다. 온 바다는 우주의 물 한 방울이고, 아토스 산은 흙 한 덩이다. 지금이라는 시간 전체도, 영원 속의 한 점이다. [6.36]",
  "모든 것이 작고, 변하고, 사라진다. [6.36]"]),
 ("a vast calm sea at sunrise seen from a high cliff, a single tiny fishing boat far below on the shining water" + NOP, "n", [
  "그리고 자기 자신에게도 같은 눈을 돌렸습니다.",
  "온 우주의 실체를 생각하라. 너는 그 가운데 아주 작은 한 조각을 가졌다. 끝없는 시간을 생각하라. 너에게는 짧은 한 토막이 주어졌다. [5.24]",
  "운명이 정한 전체 가운데, 너는 얼마나 작은 부분인가. [5.24]"]),
 (f"{M} standing on a quiet riverside path at dusk looking up at the wide pink sky, hands in his pockets, a small relieved smile", "m", [
  "이상하게도 이 말은 사람을 주눅 들게 하지 않습니다. 황제도, 제국도, 잘나가는 친구도, 우주 앞에서는 똑같이 작기 때문입니다.",
  "작다는 것은 나만의 처지가 아닙니다. 모두의 처지입니다. 그러니 그 작은 사람들끼리, 누가 조금 더 큰지를 재며 괴로워할 까닭이 없습니다.",
  "오늘 할 일. 오늘 밤 잠깐이라도 하늘을 올려다보고, 나를 작게 만든 일을 그 하늘 아래 놓아 보십시오."]),

 # ── 2. 나는 부품이 아니라 몸의 한 지체다 [7.13][9.23]
 ("c2", "c", ["두 번째. 나는 부품이 아니라, 몸의 한 지체입니다."]),
 (f"{W} working late alone in a small office, sorting stacks of paper documents at her desk while the rest of the office is dark and empty, a tired face lit by a desk lamp", "m", [
  "예를 들어 아무도 알아주지 않는 일을, 오늘도 묵묵히 해 놓고 퇴근하는 날.",
  "내가 빠져도 회사는 돌아가고, 집안도 돌아갈 것 같아서, 내가 그저 갈아 끼우면 되는 부품처럼 느껴집니다."]),
 ("a crowd of ancient Roman common people in plain wool tunics camped on a grassy hill outside the city, and an older Roman senator in a toga speaking to them with open hands, bright morning light", "r", [
  "기원전 5세기, 로마의 평민들이 귀족들에게 등을 돌리고 도시를 떠나 성산이라는 언덕으로 가 버린 일이 있었습니다.",
  "원로원은 메네니우스 아그리파라는 사람을 보냈고, 그는 이야기 하나를 들려주었다고 리비우스는 전합니다.",
  "어느 날 몸의 팔다리가, 우리만 일하고 배는 놀고먹는다며 일을 멈추었다. 손은 음식을 입에 넣지 않았고, 입은 받지 않았고, 이는 씹지 않았다. 그러자 배를 굶기려던 팔다리가, 온몸과 함께 야위어 갔다.",
  "평민들은 이 이야기를 듣고 도시로 돌아왔다고 합니다. 몸의 어느 한 부분도, 하찮은 부분은 없었던 것입니다."]),
 (f"{EMP} standing in a crowded Roman army camp at morning among soldiers, smiths and cooks at work, watching them with a warm attentive face", "e", [
  "황제는 사람을 바로 그렇게 보았습니다.",
  "한 몸에 붙은 팔다리처럼, 따로 떨어져 사는 사람들도 함께 일하도록 지어졌다. [7.13]",
  "나는 이성 있는 존재들이라는 한 몸의 지체라고, 자주 스스로에게 말하라. [7.13]"]),
 ("close-up of an ancient Roman stone arch, the camera focused on one small ordinary stone in the middle of the curve holding the others in place, warm afternoon light" + NOP, "r", [
  "그는 낱말 하나까지 골라 썼습니다. 그리스 말로 '지체'는 멜로스, '조각'은 메로스. 글자 하나 차이입니다.",
  "자기를 그저 떨어진 조각이라고 부르는 동안에는, 남을 위한 일이 아직 기쁘지 않다고 그는 적었습니다. [7.13]",
  "너 자신이 한 공동체를 이루는 한 부분이듯, 네 모든 행동도 공동의 삶을 이루는 한 부분이 되게 하라. [9.23]"]),
 (f"{W} arriving home in the evening to find her grown son has set the table and made dinner for her, she smiles in surprise, warm kitchen light", "m", [
  "티가 나지 않는 일일수록, 몸 안쪽에서 묵묵히 온몸을 먹이는 일입니다. 부품은 갈아 끼우면 그만이지만, 지체는 빠지면 온몸이 압니다.",
  "오늘 할 일. 내가 오늘 한 일 가운데, 누군가의 하루를 받쳐 준 일 하나를 찾아 적어 보십시오."]),

 # ── 3. 알아주는 이가 없어도 큰 사람이 있다 [7.67]
 ("c3", "c", ["세 번째. 아무도 알아주지 않아도, 큰 사람이 있습니다."]),
 (f"{M} sitting alone in a dim living room late at night while his family sleeps, looking at an old framed family photo, a lonely, wistful face, a single warm lamp", "m", [
  "예를 들어 평생 가족을 위해 일했는데, 정작 집에서는 내 말에 아무도 귀 기울이지 않는다고 느껴지는 밤.",
  "나는 이 집에서 무엇이었나, 하는 생각에 혼자 오래 앉아 있게 됩니다."]),
 ("a calm thin bearded slave in a plain tunic sitting on the stone floor of a Roman house with one leg stretched out, a stern wealthy master in a fine toga standing over him and grabbing his ankle, the slave looking up at him with a strange calm smile, soft daylight", "r", [
  "에픽테토스는 노예로 태어났고, 평생 다리를 절었습니다.",
  "전해지는 이야기로는, 그의 주인이 장난처럼 그의 다리를 비틀었을 때, 그는 웃으며 말했습니다. 그러다 부러집니다.",
  "정말로 다리가 부러지자, 그는 조용히 말했다고 합니다. 부러진다고 말씀드리지 않았습니까. 고대의 학자 켈수스가 전하고, 오리게네스가 옮겨 적은 이야기입니다."]),
 ("a limping old Greek teacher in a plain wool cloak with a walking stick, standing in a sunny stone courtyard before a small circle of listeners in wool cloaks, seen from a distance", "g", [
  "세상은 그를 가장 낮은 자리의 사람으로 보았지만, 그의 말은 제자의 기록으로 남아, 훗날 황제의 손에까지 닿았습니다.",
  "마르쿠스는 이렇게 적습니다.",
  "누구에게도 알아봐지지 않으면서, 신과 같은 사람이 되는 것은 얼마든지 가능하다. 이것을 늘 마음에 두어라. [7.67]"]),
 (f"{EMP} reading a scroll alone on a stone bench in a quiet garden in the soft morning light, a humble gentle face", "e", [
  "그리고 황제는 자기 자신이 모자랐던 이야기까지 덧붙입니다.",
  "논리에 밝은 사람이나 자연을 아는 학자가 되기를 단념했다고 해서, 자유롭고 겸손하고 사람들과 어울리며 신을 따르는 사람이 되기를 포기하지 마라. [7.67]",
  "그리고 또 하나. 행복하게 사는 데 필요한 것은, 아주 적다. [7.67]"]),
 (f"{M} quietly repairing a broken wooden chair on the balcony of an apartment on a bright Sunday morning, focused and calm", "m", [
  "알아주는 사람이 없다고 내가 작은 것이 아닙니다. 큰 사람은, 대부분 아무도 모르는 곳에서 큽니다.",
  "오늘 할 일. 아무도 모르게 좋은 일 하나를 하고, 끝까지 말하지 마십시오. 그 일을 아는 사람이 나 하나뿐이어도, 그 일은 큽니다."]),

 # ── 4. 작은 일도 그 자리에서 완성된다 [11.1][9.10]
 ("c4", "c", ["네 번째. 작은 일도, 그 자리에서 완성됩니다."]),
 (f"{W} opening the shutter of her small neighbourhood bakery at early dawn, the street still blue and quiet, warm light from inside the shop", "m", [
  "예를 들어 매일 같은 시각에 가게 문을 열고, 같은 일을 하고, 같은 시각에 문을 닫는 하루.",
  "이렇게 작은 일만 하다가 인생이 끝나는 건 아닐까, 문득 서글퍼집니다."]),
 ("an older Roman farmer in a simple tunic digging in a small field across a river, and a group of Roman envoys in togas arriving on the path to speak to him, his wife bringing a toga from a small farmhouse, bright morning", "r", [
  "리비우스의 『로마사』에는 킨키나투스라는 사람이 나옵니다.",
  "로마 군대가 적에게 포위되어 위태로울 때, 사절들이 그를 찾아갔습니다. 그는 테베레 강 건너 작은 밭에서 일하고 있었습니다.",
  "그는 아내에게 토가를 가져오게 해 입고, 나라를 맡으라는 명을 들었습니다. 적을 물리친 그는, 그 큰 자리를 열엿새 만에 내놓고 다시 그 작은 밭으로 돌아갔습니다."]),
 (f"{EMP} at a plain wooden desk in a simple study at morning, carefully reading through a stack of petitions on wax tablets one by one, patient and focused", "e", [
  "그에게 밭일은 작은 일이 아니었습니다. 나라 일과 같은 무게로, 제자리에서 끝까지 해내는 일이었습니다.",
  "마르쿠스는 사람의 마음을 연극과 비교합니다.",
  "춤이나 연극은 도중에 끊기면 전체가 미완성이 된다. 그러나 이성 있는 영혼은 어디에서 멈추든, 앞에 놓인 일을 온전하게 만들어, 나는 내 것을 다 가졌다고 말할 수 있다. [11.1]"]),
 ("a small vineyard on a sunny Roman hillside in early autumn, heavy ripe grape clusters on old twisted vines, a clay basket resting between the rows" + NOP, "r", [
  "사람도, 신도, 우주도 열매를 맺는다. 저마다 제철에 맺는다. [9.10]",
  "포도나무가 큰 나무를 부러워하지 않듯, 작은 일은 작은 일대로 제철의 열매를 맺습니다."]),
 (f"{W} wiping the counter of her small bakery at closing time and smiling at the last loaf of bread left on the shelf, warm evening light", "m", [
  "오늘 하루를 정성껏 마쳤다면, 그 하루는 큰일의 한 조각이 아니라, 그 자체로 하나의 완성입니다.",
  "오늘 할 일. 오늘 맡은 작은 일 하나를, 대충이 아니라 끝까지 정성껏 마쳐 보십시오. 그리고 스스로에게 말해 보십시오. 오늘 몫은, 다 했다."]),

 # ── 5. 나를 작게 보는 눈부터 살펴라 [9.18][9.34]
 ("c5", "c", ["다섯 번째. 나를 작게 보는 그 눈부터, 살펴보십시오."]),
 (f"{M} sitting at a long meeting table in a bright office, his face flushed and embarrassed as a younger colleague across the table smirks, other people blurred", "m", [
  "예를 들어 회의에서 의견을 냈는데, 누군가 그것도 모르느냐는 듯 웃어 넘길 때.",
  "그 한 번의 웃음에, 나는 하루 종일 작아집니다."]),
 ("an ancient Greek open-air stone theatre in bright daylight, the audience laughing at a comic actor in a grotesque mask on stage, and in the middle of the stone seats one barefoot old man with a snub nose standing up calmly", "g", [
  "아테네의 희극 작가 아리스토파네스는 『구름』이라는 연극에서 소크라테스를 우스꽝스러운 사람으로 만들어 무대에 올렸습니다.",
  "아일리아노스의 기록에 따르면, 객석의 소크라테스는 그 공연 내내 자리에서 일어나 서 있었다고 합니다.",
  "무대의 가면과 진짜 나를 마음껏 비교해 보라는 듯이. 그는 비웃음 앞에서 몸을 낮추지 않았습니다."]),
 (f"{EMP} seated on a stone bench in a palace colonnade at golden evening, watching a group of whispering courtiers in the distance with a calm, searching look", "e", [
  "황제는 나를 재는 사람의 속을 들여다보라고 말합니다.",
  "사람들의 마음속 중심을 들여다보라. 네가 어떤 재판관들을 두려워하는지, 그들이 스스로에게는 어떤 재판관인지 보게 될 것이다. [9.18]",
  "그들은 무엇에 바쁘며, 무슨 까닭으로 사랑하고 존중하는가. 그들의 가엾은 영혼을 벌거벗겨 보았다고 상상하라. [9.34]"]),
 ("an ancient Roman street at noon seen from above, many people in tunics hurrying in every direction carrying baskets and bundles, seen from a distance", "r", [
  "그리고 이렇게 묻습니다.",
  "그들이 비난으로 너를 해치고, 칭찬으로 너를 이롭게 한다고 생각하다니, 이 얼마나 대단한 생각인가. [9.34]",
  "나를 작게 보는 사람도, 사실은 자기 걱정과 자기 욕심으로 바쁜 한 사람일 뿐입니다."]),
 (f"{M} walking out of an office building at lunch with his head up and a relaxed face, buying a coffee from a street stall, bright clear daylight", "m", [
  "누가 나를 작게 보았다고, 내가 작아지는 것은 아닙니다. 그 눈은 그 사람의 눈일 뿐, 나의 크기가 아닙니다.",
  "오늘 할 일. 오늘 나를 작게 만든 한마디를 떠올리고, 그 말을 한 사람이 지금 무엇에 쫓기고 있을지 한번 생각해 보십시오."]),

 # ── 6. 남의 길이 아니라 내 길을 보라 [7.55][9.26]
 ("c6", "c", ["여섯 번째. 남의 길이 아니라, 내 길을 보십시오."]),
 (f"{W} sitting on her sofa in the evening scrolling her phone, seeing photos of friends' luxury trips and grandchildren's graduations, her face slowly falling, warm lamp light", "m", [
  "예를 들어 잠들기 전에 휴대폰을 넘기다, 또래들의 근사한 소식을 연달아 보게 되는 밤.",
  "누구는 집을 넓혀 가고, 누구는 해외에서 사진을 올리는데, 나는 여기서 무엇을 했나 싶어 마음이 쪼그라듭니다."]),
 ("a young Roman official in a fine toga standing still before a tall bronze statue of a young conqueror king in a dim ancient temple in Hispania, his face troubled, warm light from a high opening", "r", [
  "율리우스 카이사르도 그런 날이 있었습니다.",
  "수에토니우스에 따르면, 서른을 갓 넘긴 그가 히스파니아의 가데스에서 알렉산드로스 대왕의 상을 보고 깊이 탄식했다고 합니다.",
  "알렉산드로스는 이 나이에 이미 세상을 정복했는데, 나는 아직 기억될 만한 일을 하나도 하지 못했구나. 훗날 로마를 뒤흔든 사람도, 남의 시간표 앞에서는 한없이 작아졌던 것입니다."]),
 (f"{EMP} walking alone along a straight Roman road through green fields in the morning, looking ahead calmly, not to the side", "e", [
  "마르쿠스는 이렇게 일렀습니다.",
  "다른 사람들의 마음을 알아내려고 두리번거리지 마라. 본성이 너를 어디로 이끄는지, 그것만 똑바로 보라. [7.55]",
  "모든 존재는 저마다 자기 본성에 맞는 일을 해야 한다. [7.55]"]),
 ("a single small wildflower blooming on a sunny mountain slope beside a large old tree, morning light" + NOP, "n", [
  "그리고 자기 자신을 다독이듯 덧붙입니다.",
  "너는 네 마음이 본성대로 하는 일에 만족하지 못해서, 끝없는 괴로움을 겪어 왔다. 이제 그만하면 됐다. [9.26]"]),
 (f"{W} turning off her phone and placing it in a drawer, then sitting by the window with a cup of tea and an open notebook, a calm small smile, soft evening light", "m", [
  "남의 시간표에 나를 대면, 나는 늘 늦고 작습니다. 그러나 내 길 위에서는, 나는 언제나 내 자리에 서 있습니다.",
  "오늘 할 일. 오늘 하루, 남의 소식을 들여다보는 대신, 내가 가고 싶은 길에 한 걸음 다가가는 일 하나를 해 보십시오."]),

 # ── 7. 작아질 때는 눈을 높이 들어라 [9.30][9.32]
 ("c7", "c", ["일곱 번째. 작아질 때는, 눈을 높이 드십시오."]),
 (f"{M} and {W}, a couple in their late fifties, sitting in their small apartment at night after an argument about money, both silent, looking away from each other, dim warm light", "m", [
  "예를 들어 작은 일 하나에 마음이 꽉 막혀서, 온 세상이 그 일만 한 크기로 좁아진 것 같은 날.",
  "그럴 때 사람은 문제만 커지는 것이 아니라, 나 자신이 그 문제보다 작아진 것처럼 느낍니다."]),
 ("an old Greek philosopher with a long white beard in a plain cloak standing in a sunny Athenian street, pointing calmly up at the bright sky while a few puzzled townspeople look at him", "g", [
  "디오게네스 라에르티오스는 철학자 아낙사고라스의 일화를 전합니다.",
  "고향 일에는 도무지 관심이 없느냐고 누군가 따지자, 그는 손가락으로 하늘을 가리키며 말했습니다.",
  "조용히 하시오. 나는 내 고향을 무척 아낀다오. 그에게 고향은, 그 하늘 전체였습니다."]),
 (f"{EMP} standing on a high stone terrace of a Roman villa at sunset, looking down over a wide valley with tiny farms, roads and a distant town, a serene broad gaze", "e", [
  "마르쿠스도 높은 곳에 오르는 연습을 했습니다.",
  "높은 곳에서 내려다보라. 셀 수 없이 많은 사람의 무리, 그들의 수많은 의식, 폭풍과 고요 속의 온갖 항해, 태어나고 함께 살다 죽어 가는 사람들의 다름을. [9.30]",
  "그렇게 내려다보면, 나를 짓누르던 일도 그 수많은 일 가운데 하나로 제 크기를 되찾습니다."]),
 ("a wide starry night sky over a quiet valley with a winding river reflecting the stars, a few tiny warm lights of a distant village" + NOP, "n", [
  "그리고 그 연습이 무엇을 주는지 적었습니다.",
  "너를 괴롭히는 쓸데없는 것들 가운데 많은 것을 치워 버릴 수 있다. 그것들은 모두 네 생각 속에만 있기 때문이다. [9.32]",
  "그러면 온 우주를 마음에 품고 끝없는 시간을 바라보며, 너는 넓은 자리를 얻게 될 것이다. [9.32]"]),
 (f"{M} and {W} walking together up a gentle hill trail at sunrise, stopping to look at the wide view of the city below, a relaxed peaceful smile, bright morning light", "m", [
  "내가 작아지는 것은, 눈이 바닥에 붙어 있을 때입니다. 눈을 들면, 문제는 작아지고 나는 다시 제 크기가 됩니다.",
  "오늘 할 일. 마음이 좁아지면, 높은 곳에 올라 내 동네를 내려다보거나, 그럴 수 없다면 눈을 감고 하늘 위에서 나를 내려다보는 상상을 해 보십시오."]),

 # ── 정리
 ("a quiet ancient Roman courtyard garden at golden evening with a stone basin of still water reflecting the sky, cypress trees and long soft shadows" + NOP, "r", [
  "다시 짚어 보겠습니다. 첫째, 우주 앞에서 작은 것은 나만이 아닙니다. 둘째, 나는 부품이 아니라 몸의 한 지체입니다.",
  "셋째, 아무도 알아주지 않아도 큰 사람이 있습니다. 넷째, 작은 일도 그 자리에서 완성됩니다.",
  "다섯째, 나를 작게 보는 눈은 그 사람의 눈일 뿐입니다. 여섯째, 남의 길이 아니라 내 길을 봅니다.",
  "일곱째, 작아질 때는 눈을 높이 듭니다. 그러면 나는 다시, 제 크기가 됩니다."]),
 # ── 맺음
 (f"{EMP} sitting on a low stone wall at the edge of a Roman camp at dusk, the first stars appearing above, a {LAMP} beside him, looking up at the sky with a peaceful face", "e", [
  "우주 앞에서는 황제도 작았습니다. 그래서 그는 작은 자리에서, 자기 몫을 끝까지 해내는 사람이 되려 했습니다.",
  "오늘 당신의 자리도 작지 않습니다. 당신이 그 자리를 다할 때, 세상은 꼭 그만큼 온전해집니다.",
  "매일 밤, 황제처럼 생각하라."]),
]

# 썸네일 전용 새 장면 — 감정이 강한 얼굴 클로즈업, 얼굴이 화면 오른쪽 40%를 채우게, 밝고 채도 높게.
# t1 현대 50대 후반 남자, 참던 눈물이 고인 얼굴 / t2 황제, 정면을 쏘아보는 경고의 얼굴 / t3 현대 50대 여자, 쓴웃음·서글픈 얼굴
FACE = ("Extreme close-up portrait: the face fills the right 40 percent of a horizontal 16:9 frame, eyes level with the upper third, "
        "the left 60 percent of the frame a soft out-of-focus plain background with no objects. Bright vivid saturated colours, "
        "crisp sharp detail on the skin and eyes, strong emotional expression. No text, no letters, no logos.")
THUMBS = {
 f"{PFX}t_1": f"{M}, close-up of his face, eyes red and wet with held-back tears, lips pressed tight, brows raised in hurt, looking slightly down to the left, "
              "warm golden late-afternoon sunlight on his face, background a blurred warm orange city street. Present-day Korea, photorealistic. " + FACE,
 f"{PFX}te_2": "Close-up of his face looking straight into the camera with a stern, intense warning stare, brows drawn together, jaw set, "
               "dramatic warm torchlight from the right side, background a blurred deep red Roman tent wall. Ancient Roman setting only, photorealistic cinematic. " + FACE,
 f"{PFX}t_3": f"{W}, close-up of her face with a bitter, wistful half-smile and glistening eyes, head slightly tilted, "
              "soft bright cool morning window light, background a blurred pale teal living room. Present-day Korea, photorealistic. " + FACE,
}

# 줄이 많은 장면은 뒤쪽 줄에 두 번째 그림을 붙인다(목록형 45~60장). {G 번호(1부터): (나눌 줄 위치, 장면, 종류)}
ALT = {
 1: (2, f"close-up of {M}'s hands holding a phone showing a blurred group chat at a bus stop, the light fading" + HANDS, "m"),
 2: (2, "a vast Roman army camp on a river plain at sunrise seen from a hill, rows of tents and smoke from cooking fires, tiny soldiers in the distance", "r"),
 5: (2, "the earth seen as a tiny glowing blue point far away among countless stars in deep space, dreamlike and peaceful" + NOP, "n"),
 7: (1, "a huge starry night sky over a dark sea and a tiny rocky island with one small light" + NOP, "n"),
 8: (1, f"{M} sitting on a riverside bench at dusk beside an older stranger, both quietly watching the sunset" , "m"),
 11: (2, "an ancient Roman crowd of common people in plain tunics walking back down a hill road toward the city gates at evening, children on shoulders, warm light", "r"),
 12: (2, "a Roman army camp kitchen at morning, soldiers in tunics kneading bread and stirring a clay pot over a fire, steam rising", "r"),
 13: (2, "a long ancient Roman aqueduct crossing a green valley in afternoon light, each arch the same as the others" + NOP, "r"),
 17: (2, "close-up of an old wooden walking stick and worn leather sandals beside a stone bench in a sunny courtyard" + NOP, "g"),
 18: (2, "close-up of a hand holding an open papyrus scroll in morning light, the writing blurred and unreadable." + HANDS, "r"),
 23: (2, "a small Roman farmhouse with a thatched roof beside a ploughed field and a wooden plough at golden evening" + NOP, "r"),
 24: (2, "close-up of hands unrolling a small petition scroll on a wooden desk by morning light, the writing blurred and unreadable." + HANDS, "r"),
 29: (2, "the empty stone seats of an ancient Greek theatre at sunset, a cast-off comic mask lying on the stage" + NOP, "g"),
 30: (2, "a group of Roman courtiers in togas whispering behind their hands in a bright marble hall, seen from a distance", "r"),
 35: (2, "a tall bronze statue of a young conqueror king in a dim ancient temple lit by a shaft of warm light from a high opening" + NOP, "r"),
 36: (2, "a straight Roman road paved with stone stretching to the horizon through green fields at morning" + NOP, "r"),
 41: (2, "a sunny ancient Athenian street with whitewashed walls and a clear deep blue sky, a few doves in flight" + NOP, "g"),
 42: (2, "a wide valley seen from a high Roman villa terrace at sunset, tiny farms, winding roads and a small distant town" + NOP, "r"),
 44: (1, f"close-up of {M} at the top of a hill trail at sunrise, smiling with closed eyes as the wind blows, a wide bright sky behind him", "m"),
}
# 12/11 격자 점검: 빈 베이지 화면(s_05b) · 흐린 갈색 바다(s_07b) · 현대 종이·공책(s_24b) · 흙빛으로 뭉개진 밤하늘(s_43) → 다시 만든다(lf11r_)
REDO = {
 f"{PFX}s_05b": "the view from a very high mountain summit above a sea of white clouds at sunrise, tiny distant valleys and rivers far below, a vast bright sky, awe-inspiring scale" + NOP,
 f"{PFX}s_07b": "a vast bright blue ocean at sunrise seen from very high above, a few tiny green islands like dots scattered on the shining water, clear sky" + NOP,
 f"{PFX}s_24b": "close-up of an old man's hands unrolling a small rolled papyrus petition tied with a cord on a rough wooden desk beside a clay ink pot, soft morning light from a stone window, the writing blurred and unreadable, ancient Roman study." + HANDS,
 f"{PFX}s_43": "a deep blue twilight sky full of bright stars over a quiet green valley with a winding river reflecting the sky, a few tiny warm lights of a distant village, clear and luminous" + NOP,
}
CROP = {}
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
        json.dump(J, open(os.path.join(gd, f"EDL{DAY}-lf11{sys.argv[3] if len(sys.argv) > 3 else 'r'}.json"), "w"), ensure_ascii=False, indent=1)
        print(f"다시 만들 그림 {len(J)}장"); return
    if len(sys.argv) <= 2 or sys.argv[2] == "img":
        json.dump(E_, open(os.path.join(gd, f"EDL{DAY}-lf11e.json"), "w"), ensure_ascii=False, indent=1)
        json.dump(S_ + T_, open(os.path.join(gd, f"EDL{DAY}-lf11s.json"), "w"), ensure_ascii=False, indent=1)
    if len(sys.argv) <= 2 or sys.argv[2] == "voice":
        V = []
        for r in R_:
            rt = r["k"] in RETAKE
            V.append({"name": r["k"], "id": EMPV, "line": r["text"], "emotion": "tonedown",
                      "tempo": 0.9 if rt else TEMPO, **({"take": RETAKE[r["k"]]} if rt else {})})
        json.dump({"requested": "2026-12-11T10:30", "note": "lf11 한없이 작게 느껴질 때 7가지 · 황제 명일 0.86", "tag": TAG, "keep": True,
                   "lang": "kor", "model": "ssfm-v30", "emotion": "tonedown", "tempo": 1.0, "voices": V},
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
        s = {"type": "still", "src": rs[0]["img"], "voice": [r["k"] for r in rs], "pre": 0.5 if j == 0 else 0.6, "gap": GAP, "post": 1.0,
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
         "id": "edl_lf11", "voice_dir": f"social/side/voice_samples/{TAG}", "voice_files": vf, "subs": subs,
         "monologue_voices": [r["k"] for r in R_], "music": mus, "shots": shots, "cast_voices": []}
    json.dump(S, open(os.path.join(HERE, "spec_lf11.json"), "w"), ensure_ascii=False, indent=1)
    print(f"장면 {n}개")


if __name__ == "__main__":
    {"gen": gen, "spec": spec}[sys.argv[1]]()
