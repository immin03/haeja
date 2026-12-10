"""롱폼 B 목록 낭독 lf10 (12/10 17:30) 「남에게 보여 주려고 사는 사람들의 7가지 착각 | 명상록」
계획 ed_longform_plan 12/10 행: 6권 · 출발점 6.13 + 8.31 4.32 4.33. 인용 절은 전부 ed_verse_use 장부에서 안 쓴 절(verse_pool.py pool).
12/11~12/13 계획 행의 출발 절은 피한다. 황제(명일) 한 목소리, 속도 0.86 + 줄 사이 쉼 1.3초.
대표 12/6: 소개 없이 0초부터 본론, 항목마다 실제 사례 + 새 구절 + 오늘 할 일 한 줄.
실제 사례 출처:
 마르쿠스가 전쟁 비용을 위해 트라야누스 광장에서 궁전 살림(금잔·수정잔·황후의 금실 비단옷·보석)을 두 달 동안 경매, 뒤에 되사고 싶은 사람에게만 값을 돌려줌(『로마 황제 전기』 마르쿠스 17.4~5),
 네로가 노래하는 동안 극장 문을 닫아 아무도 못 나가게 함·죽은 척 실려 나간 사람들(수에토니우스 『네로』 23), 박수 부대(『네로』 20),
 크로이소스가 솔론에게 보물 창고를 보여 주고 누가 가장 행복하냐고 물음 — 아테네의 텔로스(헤로도토스 『역사』 1.30~32),
 포키온 '내가 모르는 새 무슨 나쁜 말을 했나'(플루타르코스 『포키온』 8),
 아흔 넘어 직무에서 풀려난 투란니우스가 자기를 죽은 사람처럼 눕혀 곡하게 함(세네카 『인생의 짧음에 관하여』 20),
 아우구스투스의 마지막 말 '연극을 잘 해냈다면 박수를'(수에토니우스 『아우구스투스』 99),
 디오게네스와 알렉산드로스 '햇빛을 가리지 말아 주시오'(플루타르코스 『알렉산드로스』 14),
 에픽테토스 '누군가의 마음에 들려고 바깥으로 눈을 돌리면, 삶의 계획을 잃은 것'(『엥케이리디온』 23).
황제(e)와 현대 장면(m)은 한 화면에 섞지 않는다.

저장소 루트에서:
  python3 scripts/side/ed_long/lf10.py gen    → scripts/side/gen/EDL261210-lf10{e,s}.json(그림·썸네일) + voices_req.json(tag lf10)
  python3 scripts/side/ed_long/lf10.py spec   → spec_lf10.json
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
TAG = "lf10"
PFX = "lf10"
DAY = "261210"
EMPV = "tc_62d66c2d1523be99355fda02"   # 명일(황제) — 한 목소리
TEMPO = 0.86
GAP = 1.3
RETAKE = {"d062": 2}   # 12/10 조각 검사: 중간 끌기 2.28초 → take 2 · 0.9
TITLE = "남에게 보여 주려고 사는 사람들의 7가지 착각 | 명상록"
THESIS = "보여 주려고 쌓은 것은 남의 눈과 함께 사라지니, 남이 보지 않아도 좋은 일을 내 기준으로 하라"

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
M = "a Korean man about 55 with neat short hair and a navy jacket"
W = "a Korean woman about 52 with a short bob haircut and a beige coat"

CARDS = {1: ("비싼 것을 걸치면 내가 귀해진다", "Purple is only dyed wool"),
         2: ("박수 소리가 내 값이다", "The clapping of tongues"),
         3: ("남이 부러워해야 행복하다", "Another man's act is not your good"),
         4: ("아무에게나 칭찬받고 싶다", "Whose praise do you want?"),
         5: ("바빠 보여야 잘 사는 것이다", "Not to be pitied or admired"),
         6: ("내 이름은 오래 남을 것이다", "The whole court is dead"),
         7: ("보여 주기를 그만두면 초라해진다", "Adorn yourself with simplicity")}

# (장면, 종류, [줄...]) 종류: e=황제(grok+ref, 로마) / r=로마 배경·로마인(z-image, 황제 없음) / g=그리스 / m=현대(z-image) / n=자연 / c=번호 카드
# 줄 끝 [권.절] = 화면 위 출처 표기. 한 줄 = 녹음 한 줄.
G = [
 # ── 0초: 핵심 한 줄
 (f"{W} sitting alone at a table in an elegant restaurant, holding up her phone to photograph a beautifully plated dish she has not touched, her face tired and empty, warm candlelight and soft daylight", "m", [
  "남에게 보여 주려고 쌓은 삶은, 남의 눈이 사라지는 순간 함께 사라집니다.",
  "비싼 식당에서 음식이 식도록 사진부터 찍고, 좋아요 숫자를 몇 번이고 다시 열어 보고, 만나는 사람마다 내가 얼마나 잘 지내는지 설명합니다.",
  "그런데 집에 돌아와 혼자 앉으면, 이상하게 마음이 허전합니다."]),
 (f"{EMP} standing alone in a vast marble palace hall in the afternoon, plain clothes, looking at a row of gilded statues and rich hangings with a calm, slightly weary face", "e", [
  "세상에서 가장 많은 것을 가졌던 사람도, 이 허전함을 알고 있었습니다.",
  "온 제국이 그를 우러러보던 자리에서, 그는 남에게 보이는 것이 사람을 어떻게 속이는지 거듭 적어 두었습니다.",
  "보여 주려고 사는 사람들이 빠지는 일곱 가지 착각을, 그의 기록과 실제 있었던 일로 하나씩 짚어 보겠습니다."]),

 # ── 1. 비싼 것을 걸치면 내가 귀해진다 [6.13]
 ("c1", "c", ["첫 번째 착각. 비싼 것을 걸치면, 내가 귀해진다는 생각입니다."]),
 (f"{W} standing in front of a full-length mirror in a bright apartment dressing room, holding up a luxury handbag and checking her reflection, an uncertain face", "m", [
  "예를 들어 몇 달 할부로 산 가방을 들고 모임에 나가는 날.",
  "가방을 알아보는 눈길에 잠깐 어깨가 펴지지만, 집에 오는 길에는 남은 할부가 먼저 떠오릅니다."]),
 ("close-up of a folded length of deep purple woollen cloth on a rough wooden table beside a heap of spiky sea snail shells and a small clay bowl of purple dye, soft morning light in an ancient Roman dye workshop" + NOP, "r", [
  "황제는 귀해 보이는 것 앞에서, 일부러 그것을 벗겨서 보았습니다.",
  "이 팔레르노 포도주는 포도즙 조금일 뿐이고, 이 자줏빛 옷은 조개의 피로 물들인 양털일 뿐이다. [6.13]",
  "가장 값져 보이는 것일수록 벌거벗겨 보고, 그것을 높여 주는 말들을 모두 걷어 내라. [6.13]"]),
 (f"{EMP} reading a scroll at a plain wooden table in a simple stone room in the morning, a quiet serious face", "e", [
  "그리고 이렇게 경고합니다.",
  "겉으로 보이는 것은 이성을 놀랍도록 비틀어 놓는다. 네가 가장 값진 일에 매달려 있다고 확신할 때, 바로 그때 가장 크게 속는다. [6.13]"]),
 ("a busy ancient Roman forum with a colonnade in bright daylight, an auctioneer on a wooden platform holding up a gleaming gold cup before a crowd of citizens in tunics and togas, tables of silk garments and jewels beside him, people seen from a distance", "r", [
  "이 말은 빈말이 아니었습니다. 게르마니아 전쟁으로 나라 곳간이 바닥나자, 그는 백성에게 새 세금을 물리는 대신 다른 길을 골랐습니다.",
  "트라야누스 광장에 궁전 살림을 내다 판 것입니다. 금잔과 수정잔, 황후의 금실 수놓은 비단옷, 보석들까지. 경매는 두 달 동안 이어졌다고 『로마 황제 전기』는 전합니다.",
  "전쟁이 끝난 뒤에는, 되사고 싶은 사람에게만 값을 돌려주었고, 내놓지 않는 사람은 탓하지 않았습니다."]),
 (f"{W} sitting on a park bench in autumn sunlight with a simple canvas bag beside her, eating a sandwich and smiling at the trees, relaxed", "m", [
  "황제의 몸에서 비단이 벗겨져도, 황제는 그대로 황제였습니다. 나를 귀하게 만드는 것은 걸친 것이 아니라, 그 사람이 하는 일입니다.",
  "오늘 할 일. 아끼는 물건 하나를 떠올리고, 황제처럼 이름표를 벗겨 보십시오. 이것은 무엇으로 만든 무엇인가."]),

 # ── 2. 박수 소리가 내 값이다 [6.16]
 ("c2", "c", ["두 번째 착각. 박수 소리가, 곧 내 값이라는 생각입니다."]),
 (f"{M} lying in bed at night in a dim bedroom, his face lit by his phone screen, refreshing a social media post again and again with an anxious face", "m", [
  "예를 들어 사진 한 장을 올려놓고, 잠들기 전까지 몇 번이고 다시 열어 보는 밤.",
  "좋아요가 많으면 하루가 괜찮았던 것 같고, 적으면 내가 별것 아닌 사람 같습니다."]),
 ("a grand ancient Roman theatre in daylight, packed stone seats full of spectators clapping in rhythm, a lone performer in a rich robe singing with a lyre on a distant stage, guards standing at the closed exits", "r", [
  "로마의 황제 네로는 박수에 목숨을 걸었던 사람입니다.",
  "그가 무대에서 노래하는 동안에는 극장 문을 닫아, 누구도 밖으로 나갈 수 없었다고 수에토니우스는 기록합니다.",
  "견디다 못한 사람들 가운데는 담을 넘거나, 죽은 척하고 실려 나간 이들도 있었다고 합니다. 그는 박수 치는 법을 따로 익힌 박수 부대까지 두었습니다."]),
 (f"{EMP} seated on a stone bench in a quiet colonnade at noon, a half-open scroll resting on his knees, looking up thoughtfully", "e", [
  "마르쿠스는 정반대의 질문을 했습니다.",
  "무엇이 귀하게 여길 만한가. 손뼉 소리로 맞아 주는 것인가. 아니다. [6.16]",
  "많은 사람의 칭찬이란, 혀가 치는 손뼉일 뿐이다. [6.16]"]),
 ("rows of empty stone seats of an ancient Roman theatre at golden evening, scattered flower petals on the steps, long soft shadows" + NOP, "r", [
  "그리고 박수를 원하는 마음이 무엇을 낳는지도 적었습니다.",
  "그런 것을 귀하게 여기면, 그것을 빼앗을 수 있는 사람을 시기하고, 의심하고, 가진 사람을 미워하게 된다. [6.16]",
  "그러나 네 마음을 존중하면, 너는 스스로에게 만족하게 될 것이다. [6.16]"]),
 (f"{M} at a kitchen table in the morning, phone turned face down beside a cup of coffee, reading a paper book with a calm face, soft daylight", "m", [
  "박수는 남의 손이 치는 것이고, 남의 손은 언제든 멈춥니다. 남의 손에 내 값을 맡기면, 나는 늘 불안할 수밖에 없습니다.",
  "오늘 할 일. 오늘 무엇을 올리거나 말했다면, 반응을 확인하는 대신 휴대폰을 엎어 두고 한 시간을 지내 보십시오."]),

 # ── 3. 남이 부러워해야 행복하다 [6.51][7.63]
 ("c3", "c", ["세 번째 착각. 남이 부러워해야, 내가 행복한 것이라는 생각입니다."]),
 (f"{W} and {M} posing for a selfie in front of a famous scenic viewpoint, forced bright smiles, then a second later both looking tired, bright daylight", "m", [
  "예를 들어 오랜만의 여행에서, 풍경보다 사진이 먼저인 하루.",
  "정작 그곳이 어땠는지는 잘 기억나지 않는데, 누가 부러워했는지는 또렷이 기억납니다."]),
 ("a wealthy ancient king in a gold-embroidered robe proudly showing an open treasure room full of gold vessels and jewels to a calm grey-bearded Greek sage in a simple cloak, warm torchlight, ancient Lydian palace", "g", [
  "헤로도토스의 『역사』에는 리디아의 왕 크로이소스 이야기가 나옵니다.",
  "그는 아테네의 현자 솔론에게 보물 창고를 모두 보여 준 뒤 물었습니다. 세상에서 가장 행복한 사람이 누구라고 생각하느냐.",
  "자기 이름이 나오기를 기다렸지만, 솔론은 이름 없는 아테네 사람 텔로스를 꼽았습니다. 좋은 자식들을 두고, 나라를 위해 제 몫을 다하고 간 평범한 시민이었습니다."]),
 (f"{EMP} reading a scroll by a window in a stone study in soft afternoon light, a gentle wry smile", "e", [
  "마르쿠스는 이 착각을 한 문장으로 짚습니다.",
  "명성을 사랑하는 사람은 남의 행동을 자기의 좋은 것으로 여긴다. 그러나 깨달은 사람은, 자기 행동을 자기의 좋은 것으로 여긴다. [6.51]",
  "남이 부러워하는 것은 남의 마음속에서 일어나는 일입니다. 내가 행복한 것은, 내 하루 속에서 일어나는 일입니다."]),
 ("a small sunny ancient Greek farmhouse courtyard with a fig tree, a clay water jar and a wooden bench, simple and peaceful" + NOP, "g", [
  "그래서 황제는 이런 연습을 권합니다.",
  "네가 인정받고 싶은 사람들이 누구인지, 그들이 무엇을 기준으로 사는지 늘 살펴라. [7.63]",
  "그들의 생각과 욕심이 어디서 나오는지 들여다보면, 그들의 인정을 바라지 않게 될 것이다. [7.63]"]),
 (f"{W} sitting quietly on a rock by a mountain lake, eyes closed, enjoying the breeze without any phone, a peaceful smile, morning light", "m", [
  "오늘 할 일. 오늘 좋았던 일 하나를, 아무에게도 보여 주지 말고 혼자 간직해 보십시오. 그래도 좋은지 느껴 보십시오."]),

 # ── 4. 아무에게나 칭찬받고 싶다 [8.53][6.59]
 ("c4", "c", ["네 번째 착각. 누구에게든, 칭찬받으면 좋은 것이라는 생각입니다."]),
 (f"{M} sitting at his office desk, anxiously checking a group chat on his phone for reactions to a message he sent, colleagues blurred in the background, afternoon light", "m", [
  "예를 들어 단체 대화방에 올린 말 한마디에 아무도 답이 없을 때, 하루 종일 마음이 쓰이는 일.",
  "그런데 가만히 보면, 그 방에는 내가 존경하지도 않는 사람들이 더 많습니다."]),
 (f"{EMP} standing on a palace balcony at golden evening, holding a closed scroll, watching a crowd of courtiers below with a calm searching gaze", "e", [
  "황제는 칭찬하는 사람이 누구인지부터 보라고 말합니다.",
  "한 시간에 세 번씩 자기를 저주하는 사람에게 칭찬받고 싶으냐. 스스로를 마음에 들어 하지 않는 사람을, 기쁘게 하고 싶으냐. [8.53]",
  "하는 일마다 거의 다 후회하는 사람이, 스스로를 마음에 들어 하겠느냐. [8.53]"]),
 ("an ancient Athenian assembly on a sunny hillside, a stern older statesman in a plain cloak speaking from a stone platform while a large crowd of citizens below cheers and applauds", "g", [
  "아테네의 장군 포키온은, 사람들이 열렬히 손뼉을 치자 곁의 친구에게 돌아서서 물었다고, 플루타르코스는 전합니다.",
  "내가 나도 모르는 사이에, 무슨 나쁜 말이라도 한 것인가.",
  "그는 군중의 박수를, 내 말이 옳다는 증거로 여기지 않았습니다."]),
 ("an old Roman stone road lined with ancient tombs half covered by ivy and grass at late afternoon" + NOP, "r", [
  "마르쿠스는 한 걸음 더 나아가 묻습니다.",
  "사람들이 기쁘게 하려는 이들은 어떤 사람들이며, 무엇을 위해, 어떤 행동으로 그러는가. [6.59]",
  "시간은 얼마나 빨리 모든 것을 덮을 것이며, 이미 얼마나 많은 것을 덮었는가. [6.59]"]),
 (f"{M} having a quiet conversation with an older mentor over tea at a small traditional tea house, listening carefully, warm light", "m", [
  "칭찬은 누가 했느냐에 따라 값이 다릅니다. 내가 닮고 싶은 사람의 한마디가, 모르는 사람 백 명의 박수보다 무겁습니다.",
  "오늘 할 일. 내가 정말 인정받고 싶은 사람 세 명의 이름을 적어 보십시오. 그 밖의 반응은, 오늘 하루 내려놓으십시오."]),

 # ── 5. 바빠 보여야 잘 사는 것이다 [4.32][9.12]
 ("c5", "c", ["다섯 번째 착각. 바빠 보여야, 잘 사는 것이라는 생각입니다."]),
 (f"{M} at home on a Sunday afternoon, sitting on the sofa with a laptop open and a phone at his ear, while his family plays a board game at the table behind him, slightly out of focus", "m", [
  "예를 들어 쉬는 날에도 일부러 메일을 열고, 요즘 너무 바쁘다는 말을 인사처럼 하는 사람.",
  "바쁘지 않으면 쓸모없는 사람처럼 보일까 봐, 바쁨을 몸에 걸치고 다닙니다."]),
 ("an elderly Roman man in a white tunic lying on a couch in a Roman house atrium, surrounded by his household servants pretending to weep, daylight from the open roof", "r", [
  "세네카는 『인생의 짧음에 관하여』에서 투란니우스라는 노인 이야기를 합니다.",
  "아흔이 넘어 황제가 직무에서 풀어 주자, 그는 자기를 죽은 사람처럼 침상에 눕히고 온 집안 사람들에게 곡을 하게 했습니다.",
  "집안의 곡소리는, 그가 다시 일을 맡을 때까지 그치지 않았다고 합니다. 할 일이 없다는 것을, 죽음처럼 여긴 것입니다."]),
 (f"{EMP} reading a scroll beneath a pine tree in a quiet villa garden in the morning, unhurried, a serene face", "e", [
  "황제는 지나간 시대를 떠올려 보라고 합니다.",
  "베스파시아누스 시대를 생각해 보라. 사람들은 결혼하고, 아이를 키우고, 잔치를 벌이고, 장사하고, 아첨하고, 거들먹거리고, 재물을 쌓고, 높은 자리를 탐했다. 그 삶은 이제 어디에도 없다. [4.32]",
  "무엇보다 네가 직접 알던 사람들 가운데, 하찮은 일에 정신을 팔며 자기 본분은 소홀히 한 이들을 떠올려 보라. [4.32]"]),
 ("a calm wheat field at sunrise with a single wooden plough resting at the edge and morning mist" + NOP, "n", [
  "그리고 일하는 자세에 대해 이렇게 씁니다.",
  "불쌍해 보이려는 사람처럼도, 대단해 보이려는 사람처럼도 애쓰지 마라. 오직 공동체를 위한 이성이 요구하는 대로, 움직이고 멈추는 데에만 뜻을 두어라. [9.12]",
  "모든 일에 쏟는 마음에는, 그 일의 값만큼의 알맞은 크기가 있다. [4.32]"]),
 (f"{M} closing his laptop and joining his family at a dining table playing a board game, laughing, warm evening light", "m", [
  "바쁨은 자랑이 아니라 계산서입니다. 무엇에 바빴는지가, 내 삶의 내용입니다.",
  "오늘 할 일. 오늘 바빴던 일을 세 가지 적고, 그중 남에게 보여 주려고 한 일이 있었는지 표시해 보십시오."]),

 # ── 6. 내 이름은 오래 남을 것이다 [4.33][8.31][6.18]
 ("c6", "c", ["여섯 번째 착각. 내 이름은, 오래 남을 것이라는 생각입니다."]),
 (f"{M} in his sixties standing in the lobby of a large office building he used to work at, looking at a wall of framed photos where his own no longer hangs, an awkward smile, daylight", "m", [
  "예를 들어 평생 다닌 회사를 떠나고 몇 달 뒤, 오랜만에 그 건물에 들렀을 때.",
  "내 이름을 기억하는 사람은 생각보다 적고, 그 자리에서는 벌써 다른 사람이 일하고 있습니다."]),
 ("a dim marble mausoleum interior in soft late afternoon light coming through a high opening, rows of stone urns and weathered portrait busts in niches" + NOP, "r", [
  "로마의 첫 황제 아우구스투스는 죽음을 앞두고, 친구들에게 이렇게 물었다고 수에토니우스는 기록합니다.",
  "내가 인생이라는 연극에서 내 역할을 잘 해냈는가.",
  "그리고 덧붙였습니다. 잘 해냈다면, 박수를 쳐 주시오. 그리고 박수와 함께 나를 무대에서 내보내 주시오."]),
 (f"{EMP} standing in a quiet Roman hall of ancestor busts at dusk, a {LAMP} on a stone ledge, looking at the stone faces with a reflective expression", "e", [
  "그 아우구스투스를 두고, 마르쿠스는 이렇게 적었습니다.",
  "아우구스투스의 궁정, 아내와 딸, 자손과 조상, 누이, 아그리파, 친척과 벗들, 의사와 제관들까지. 궁정 전체가 죽었다. [8.31]",
  "한때 익숙하던 말들이 이제는 낡은 말이 되었다. 이름난 사람들의 이름도 마찬가지다. 스키피오와 카토, 아우구스투스, 하드리아누스와 안토니누스까지. [4.33]"]),
 ("windblown sand dunes at sunset, wind blowing a fine veil of sand over older ripples" + NOP, "n", [
  "모든 것은 곧 지나가 옛이야기가 되고, 이내 망각이 그것을 덮는다. 눈부시게 빛났던 사람들조차 그렇다. [4.33]",
  "그는 후세의 칭찬을 바라는 마음도 이상하게 여겼습니다.",
  "함께 사는 사람은 칭찬하지 않으면서, 본 적도 없는 후세 사람들에게 칭찬받기를 그토록 바란다. 나보다 먼저 산 사람들이 나를 칭찬하지 않았다고 서운해하는 것과 다를 바 없다. [6.18]"]),
 (f"{M} in his sixties teaching a young neighbour how to fix a bicycle in an apartment parking lot, both smiling, bright afternoon light", "m", [
  "그렇다면 무엇을 남겨야 하느냐고 물으면, 황제의 답은 이것이었습니다.",
  "바른 생각, 함께 사는 사람을 위한 행동, 거짓 없는 말, 일어나는 일을 기꺼이 받아들이는 마음. [4.33]",
  "오늘 할 일. 내 이름 대신, 오늘 곁의 한 사람에게 남길 수 있는 작은 도움 하나를 해 보십시오."]),

 # ── 7. 보여 주기를 그만두면 초라해진다 [8.1][7.31]
 ("c7", "c", ["일곱 번째 착각. 보여 주기를 그만두면, 내가 초라해질 것이라는 생각입니다."]),
 (f"{W} at home in the evening, putting away her expensive clothes into a closet and changing into a soft old cardigan, a relieved small smile, warm lamp light", "m", [
  "예를 들어 남의 눈을 의식하지 않고 살아 보려다가도, 이러다 사람들이 나를 우습게 보면 어쩌나 하고 다시 멈춥니다.",
  "보여 주는 것을 내려놓는 일은, 마치 갑옷을 벗는 것처럼 두렵습니다."]),
 ("an old bearded Greek philosopher in a ragged cloak sitting relaxed beside a large clay jar in bright sunlight, looking up calmly at a young king in a gleaming breastplate and purple cloak standing before him with attendants, an ancient Corinthian street", "g", [
  "플루타르코스는 이런 장면을 전합니다. 젊은 왕 알렉산드로스가, 햇볕을 쬐던 디오게네스를 찾아가 물었습니다. 원하는 것이 있으면 말해 보시오.",
  "디오게네스의 대답은 한마디였습니다. 햇빛을 가리지 말고, 조금만 비켜서 주시오.",
  "가진 것 하나 없는 사람 앞에서, 세상을 손에 넣은 왕이 말했습니다. 내가 알렉산드로스가 아니었다면, 디오게네스가 되고 싶었을 것이다."]),
 (f"{EMP} sitting on a simple wooden stool in a plain stone room at dawn, wearing an undyed wool tunic without his red cloak, reading a scroll by the first light from a small window", "e", [
  "황제는 자기 자신에게 이렇게 일렀습니다.",
  "남에게 어떻게 보일까 하는 생각은 던져 버려라. 남은 삶을 네 본성이 바라는 대로 살 수 있다면, 그것으로 만족하라. [8.1]",
  "너는 많이 헤매 보았지만, 어디서도 행복을 찾지 못했다. 재물에서도, 명성에서도, 즐거움에서도. 그렇다면 행복은 어디에 있는가. 사람의 본성이 바라는 일을 하는 데 있다. [8.1]"]),
 ("a limping old Greek teacher in a plain cloak sitting on a stone bench in a sunny ancient courtyard, speaking gently to a few young students sitting on the ground", "g", [
  "노예 출신의 철학자 에픽테토스도 같은 말을 남겼습니다.",
  "누군가의 마음에 들려고 바깥으로 눈을 돌리는 순간, 너는 네 삶의 계획을 잃어버린 것이다.",
  "그리고 마르쿠스는 짧게 덧붙입니다. 소박함과 겸손으로 너를 꾸며라. [7.31]"]),
 (f"{W} walking alone along a quiet tree-lined path in the early morning in comfortable plain clothes, a light free step and a gentle smile", "m", [
  "보여 주기를 그만둔 사람은 초라해지지 않습니다. 오히려 남의 눈을 맞추느라 쓰던 힘이, 고스란히 내 삶으로 돌아옵니다.",
  "오늘 할 일. 남이 볼 때만 하던 일 하나를 멈추고, 아무도 보지 않을 때 하던 좋은 일 하나를 계속해 보십시오."]),

 # ── 정리
 ("a quiet ancient Roman courtyard garden at golden evening with a stone basin of still water, cypress trees and long soft shadows" + NOP, "r", [
  "다시 짚어 보겠습니다. 첫째, 비싼 것을 걸친다고 내가 귀해지지 않습니다. 둘째, 박수 소리는 내 값이 아닙니다.",
  "셋째, 남이 부러워한다고 내가 행복한 것은 아닙니다. 넷째, 칭찬은 누가 했느냐를 먼저 봅니다.",
  "다섯째, 바빠 보이는 것이 잘 사는 것이 아닙니다. 여섯째, 이름은 오래 남지 않습니다.",
  "일곱째, 보여 주기를 그만두어도 초라해지지 않습니다. 소박함이, 가장 좋은 옷입니다."]),
 # ── 맺음
 (f"{EMP} walking slowly along a quiet garden path at sunrise, without his red cloak, in a plain undyed wool tunic, a peaceful unhurried face", "e", [
  "남의 눈은 언젠가 꺼집니다. 그러나 내가 나를 보는 눈은, 끝까지 꺼지지 않습니다.",
  "아무도 보지 않을 때에도 좋은 일을 하는 사람, 그 사람이 가장 귀한 옷을 입은 사람입니다.",
  "매일 밤, 황제처럼 생각하라."]),
]

# 썸네일 전용 새 장면(황제 얼굴 0장) — 구도·빛 서로 다르게:
# t1 새벽 창빛·오른쪽 클로즈업(자줏빛 비단을 쥔 손) / t2 밤 등잔·넓은 가운데 전경(텅 빈 연회장) / t3 낮·왼쪽 인물 허리 위(사진만 찍는 손님)
THUMBS = {
 f"{PFX}r_t1": "extreme close-up on the right half of the frame of a richly ringed hand gripping and lifting a heavy fold of shimmering deep purple silk embroidered with gold thread, "
              "a single man's hand with one gold ring, seen from the wrist only, the silk spilling over the fingers, pale blue and soft pink dawn light falling from an open arched stone window on the right with no window frame and no glass, the left half of the frame a soft dark blurred stone wall, ancient Roman palace. "
              "Ancient Roman setting only. No modern objects, no glass, no text, no letters, no logos. Only one hand visible, no faces.",
 f"{PFX}t_2": "wide symmetrical view from the centre of a vast empty ancient Roman banquet hall at night: long low dining couches with crumpled purple cushions, tables scattered with "
              "half-eaten fruit, toppled bronze cups and spilled wine, dozens of small terracotta oil lamps burning low along the walls, painted columns, "
              "a deep warm golden glow and dark shadows above. Empty scene with no people at all. Ancient Roman setting only. No modern objects, no glass, no text, no letters, no logos.",
 f"{PFX}t_3": f"{W}, seen from the side at waist height on the left third of the frame, seated at a white tablecloth table in an elegant modern restaurant at bright midday, "
              "holding her smartphone high above a perfectly plated untouched dish to photograph it, her face blank and tired, "
              "the right side of the frame a softly blurred bright window. " + MODERN,
}

# 줄이 많은 장면은 뒤쪽 줄에 두 번째 그림을 붙인다(목록형 45~60장). {장면 번호: (나눌 줄 위치, 장면, 종류)}
ALT = {
 1: (2, f"close-up of a beautifully plated restaurant dish going cold on a white tablecloth, a phone lying beside it, warm candlelight" + NOP, "m"),
 2: (2, "a grand ancient Roman palace corridor with gilded statues, rich red hangings and polished marble floor in warm afternoon light" + NOP, "r"),
 5: (2, "close-up of a hand dipping a skein of white wool into a clay vat of deep purple dye in a sunny ancient Roman workshop." + HANDS, "r"),
 7: (1, "close-up of ancient Roman gold cups, crystal goblets and a folded gold-embroidered silk robe laid out on a wooden auction table in bright daylight" + NOP, "r"),
 11: (2, "an ancient Roman street at evening outside a theatre, a few people carrying a man on a plank stretcher out through a side door, others glancing back, warm dusk light", "r"),
 16: (1, f"{W} and {M} sitting on a hotel bed at night scrolling their phones without speaking, travel bags at their feet, dim lamplight", "m"),
 17: (2, "an ordinary ancient Greek citizen family in plain wool clothes sharing bread at a simple wooden table in a sunny courtyard, a grey-haired father smiling", "g"),
 23: (2, "a crowd of Roman courtiers in togas whispering and bowing in a bright marble palace hall, seen from a distance", "r"),
 24: (2, "the empty stone speaker's platform of an ancient Athenian assembly on a hillside at sunset" + NOP, "g"),
 28: (1, f"{M} walking quickly through a busy subway station at rush hour talking on his phone, a stressed face, crowds blurred around him", "m"),
 29: (2, "a Roman household atrium with a small household shrine, servants in tunics standing quietly with lowered heads, soft daylight from the open roof", "r"),
 30: (2, "an ancient Roman banquet scene at evening seen from a distance, guests reclining on couches, servants carrying platters, warm lamplight", "r"),
 31: (2, "close-up of a farmer's hands resting on the wooden handle of an old plough in a field at sunrise." + HANDS, "n"),
 35: (1, "a Roman marble portrait bust of an aged emperor with a crown of laurel on a pedestal in a dim stone hall, soft side light" + NOP, "r"),
 36: (2, "a crowd of Roman courtiers and family members in fine robes gathered in a sunlit palace hall, seen from a distance as if in a faded memory", "r"),
 37: (2, "an ancient Roman cemetery of weathered tombstones in tall dry grass at golden evening" + NOP, "r"),
 38: (2, f"{M} in his sixties carrying grocery bags for an elderly neighbour up the stairs of an old apartment building, morning light", "m"),
 41: (2, "an ancient Corinthian street in bright sunlight with a large overturned clay storage jar lying in the shade of a wall, a dog asleep beside it" + NOP, "g"),
 42: (2, "close-up of hands unrolling an old papyrus scroll on a rough wooden table in early morning light, the writing blurred and unreadable." + HANDS, "r"),
 43: (2, "a plain undyed wool tunic and a simple leather belt laid on a wooden bench in a bare stone room at dawn" + NOP, "r"),
 45: (2, "a peaceful ancient Roman garden path with cypress trees and a stone bench at golden evening light" + NOP, "r"),
}
# 12/10 격자 점검: 침상이 현대 소파(s_29) · 강단이 현대 연설대(s_24) · 학생들 민소매 티셔츠(s_43) · 썸네일 t1 유리창·손 모양 → 다시 만든다(lf10r_)
REDO = {
 f"{PFX}s_29": "an elderly Roman man in a white tunic lying on an ancient Roman wooden couch with carved legs and a simple wool blanket in a Roman house atrium, his household servants in plain wool tunics standing around him pretending to weep, daylight from the open roof over a small rain pool",
 f"{PFX}s_24": "an ancient Athenian assembly on a sunny rocky hillside, a stern older statesman in a plain wool cloak standing on a bare cut-stone speaker's platform with no lectern, a large crowd of citizens in wool cloaks below cheering and applauding",
 f"{PFX}s_43": "a limping old Greek teacher with a white beard in a plain wool cloak sitting on a stone bench in a sunny ancient courtyard, speaking gently to a few young men in long wool tunics and cloaks sitting on the stone ground before him",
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
    T_ = [{"id": k, "kind": "image", "endpoint": "z-image/turbo", "raw_prompt": True, "body": {"prompt": v, "aspect_ratio": "16:9"}} for k, v in THUMBS.items()]
    return E_, S_, T_


def gen():
    E_, S_, T_ = jobs(); R_ = rows(); gd = os.path.join(ROOT, "scripts/side/gen")
    if len(sys.argv) > 2 and sys.argv[2] == "redo":
        J = [j for j in E_ + S_ + T_ if j["id"].startswith(PFX + "r_")]
        json.dump(J, open(os.path.join(gd, f"EDL{DAY}-lf10{sys.argv[3] if len(sys.argv) > 3 else 'r'}.json"), "w"), ensure_ascii=False, indent=1)
        print(f"다시 만들 그림 {len(J)}장"); return
    if len(sys.argv) <= 2 or sys.argv[2] == "img":
        json.dump(E_, open(os.path.join(gd, f"EDL{DAY}-lf10e.json"), "w"), ensure_ascii=False, indent=1)
        json.dump(S_ + T_, open(os.path.join(gd, f"EDL{DAY}-lf10s.json"), "w"), ensure_ascii=False, indent=1)
    if len(sys.argv) <= 2 or sys.argv[2] == "voice":
        V = []
        for r in R_:
            rt = r["k"] in RETAKE
            V.append({"name": r["k"], "id": EMPV, "line": r["text"], "emotion": "tonedown",
                      "tempo": 0.9 if rt else TEMPO, **({"take": RETAKE[r["k"]]} if rt else {})})
        json.dump({"requested": "2026-12-10T09:30", "note": "lf10 보여 주려고 사는 7가지 착각 · 황제 명일 0.86", "tag": TAG, "keep": True,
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
         "id": "edl_lf10", "voice_dir": f"social/side/voice_samples/{TAG}", "voice_files": vf, "subs": subs,
         "monologue_voices": [r["k"] for r in R_], "music": mus, "shots": shots, "cast_voices": []}
    json.dump(S, open(os.path.join(HERE, "spec_lf10.json"), "w"), ensure_ascii=False, indent=1)
    print(f"장면 {n}개")


if __name__ == "__main__":
    {"gen": gen, "spec": spec}[sys.argv[1]]()
