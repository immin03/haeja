"""롱폼 B 목록 낭독 lf08 (12/8 17:30) 「죽음이 두려워질 때 기억할 7가지 | 명상록」
계획 ed_longform_plan 12/8 행: 12권 · 출발점 12.31 12.35 + 9.3 4.5 3.3. 12.32 는 12/11 행(작아질 때)에 남겨 두고 쓰지 않는다.
인용 절은 전부 ed_verse_use 장부에서 안 쓴 절(verse_pool.py pool). 황제(명일) 한 목소리, 속도 0.86 + 줄 사이 쉼 1.3초.
대표 12/6: 소개 없이 0초부터 본론, 항목마다 실제 사례(기록된 일화) + '예를 들어' 생활 장면 + 오늘 할 일 한 줄.
실제 사례 출처: 에픽테토스(명상록 11.34 · 『강의』 3.24), 안토니누스 역병과 가난한 이들의 장례(『로마 황제 전기』 마르쿠스 13),
 루키우스 베루스가 같은 수레에서 쓰러짐(169년, 『로마 황제 전기』 마르쿠스 14.8·베루스 9), 소크라테스의 마지막 변론(플라톤 『소크라테스의 변론』 40c~41a),
 세네카의 죽음 '내 삶의 모습을 남긴다'(타키투스 『연대기』 15.62), 안토니누스 피우스의 마지막 암호 '평정'(『로마 황제 전기』 안토니누스 12),
 마르쿠스의 마지막 날들 '떠오르는 해에게 가라'(『로마 황제 전기』 마르쿠스 28).
황제(e)와 현대 장면(m)은 한 화면에 섞지 않는다.

저장소 루트에서:
  python3 scripts/side/ed_long/lf08.py gen    → scripts/side/gen/EDL261208-lf08{e,s}.json(그림·썸네일) + voices_req.json(tag lf08)
  python3 scripts/side/ed_long/lf08.py spec   → spec_lf08.json
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
TAG = "lf08"
EMPV = "tc_62d66c2d1523be99355fda02"   # 명일(황제) — 한 목소리
TEMPO = 0.86
GAP = 1.3
RETAKE = {}
TITLE = "죽음이 두려워질 때 기억할 7가지 | 명상록"
THESIS = "죽음은 자연의 일이니, 등잔이 꺼질 때까지 오늘을 밝혀라"

LIGHT = ("Photorealistic cinematic film still, warm soft natural light, gentle amber and cream tones, medium contrast, bright, not dark, not gloomy, "
         "shallow depth of field, 35mm film look with subtle grain, horizontal 16:9.")
ROMAN = LIGHT + (" Ancient Roman setting only: stone, wood, clay, bronze, wool. No modern objects, no modern furniture, no glass, "
                 "no text, no letters, no readable writing, no logos.")
MODERN = LIGHT + (" Present-day Korea, ordinary real life, clear faces. No ancient or Roman elements, no text, no readable screens, no logos.")
NATURE = LIGHT + " Timeless natural landscape. No buildings, no modern objects, no people, no text, no logos."
LAMP = "small flat open terracotta oil lamp shaped like a shallow saucer with one tiny flame at its spout, no chimney, no lantern, no glass"
EMP_REF = "social/side/gen/ref_emp_face.jpeg"
EMP_ID = ("The man is exactly the person in the reference image: the same face, the same curly grey hair and grey curly beard, "
          "brown tunic and red cloak with a round bronze brooch. Keep his face identical to the reference.")
EMP = "the same man as the reference image (Roman emperor Marcus Aurelius)"
NOP = " Empty scene with no people at all."
P = "a Korean man about 62 with greying short hair"
W = "a Korean woman about 60 with a short permed bob"

CARDS = {1: ("죽음은 태어남과 같은 자연의 일", "A work of nature"),
         2: ("누구도 비켜 가지 못한다", "No one is passed over"),
         3: ("내일이든 먼 훗날이든", "Tomorrow or years from now"),
         4: ("두려워할 감각이 남지 않는다", "Nothing left to feel"),
         5: ("두려운 것은 '이것'을 잃는 일", "What you are afraid to lose"),
         6: ("등잔은 꺼질 때까지 빛난다", "Shine until the lamp goes out"),
         7: ("제때 끝나는 삶은 나쁘지 않다", "An ending in its season")}

# (장면, 종류, [줄...]) 종류: e=황제(grok+ref, 로마) / r=로마 배경·로마인(z-image, 황제 없음) / m=현대(z-image) / n=자연 / c=번호 카드
# 줄 끝 [권.절] = 화면 위 출처 표기. 한 줄 = 녹음 한 줄.
G = [
 # ── 0초: 핵심 한 줄
 (f"{P} standing alone at the edge of a quiet hillside cemetery path in soft afternoon light, looking at the distant hills, calm serious face", "m", [
  "죽음이 두렵다는 마음은, 부끄러운 마음이 아닙니다. 다만 그 두려움을 한 번도 똑바로 들여다보지 않았을 뿐입니다.",
  "부모님을 보내 드리고, 친구의 부고를 받고, 내 몸이 예전 같지 않다는 것을 느낄 때, 그 마음은 조용히 찾아옵니다."]),
 (f"{EMP} standing at the open flap of a leather army tent at dusk, looking at a long row of campfires on a frozen river plain, calm grave face", "e", [
  "역병과 전쟁 속에서, 날마다 죽음을 곁에 두고 살았던 한 황제가 있었습니다.",
  "그는 그 두려움을 피하지 않고, 몇 번이고 다시 꺼내어 글로 따져 보았습니다.",
  "그가 남긴 기록에서, 죽음이 두려워질 때 기억할 일곱 가지를 하나씩 짚어 보겠습니다."]),

 # ── 1. 자연의 일 [9.3][4.5][11.34][7.40]
 ("c1", "c", ["첫째. 죽음은 태어남과 같은, 자연의 일입니다."]),
 (f"{P} holding a newborn grandchild wrapped in a white blanket in a bright hospital room, tender smile, morning light", "m", [
  "예를 들어 이런 해가 있습니다. 봄에 첫 손주를 품에 안고, 가을에 어머니를 보내 드린 해.",
  "한 해 안에 태어남과 떠남을 같이 겪고 나면, 둘이 생각보다 가까이 붙어 있다는 것을 알게 됩니다."]),
 (f"{EMP} seated on a stone bench in a sunlit Roman villa garden, holding a half-open scroll on his knees, reading with calm eyes", "e", [
  "황제는 이렇게 적었습니다.",
  "죽음을 업신여기지 말고, 기꺼이 받아들여라. 이것 또한 자연이 원하는 일 가운데 하나다. [9.3]",
  "젊었다가 늙고, 자라서 무르익고, 이가 나고 흰머리가 나는 것처럼, 흩어지는 일도 그와 같다. [9.3]"]),
 ("ripe golden wheat being cut by hand with an iron sickle in a sunny ancient Roman field, sheaves tied with straw" + NOP, "r", [
  "죽음은 태어남처럼 자연의 신비다. 같은 것들이 모였다가, 같은 것들로 다시 풀려나는 일이다. [4.5]",
  "그러니 부끄러워할 일이 전혀 아니다. [4.5]"]),
 (f"an old Greek philosopher with a grey beard and a plain wool cloak, leaning on a wooden walking stick, gently kissing the forehead of a small child in a sunny ancient stone courtyard", "r", [
  "황제가 평생 곁에 두고 읽은 철학자는, 노예로 태어나 다리를 절던 에픽테토스였습니다.",
  "에픽테토스는 아이에게 입을 맞출 때, 속으로 이렇게 말하라고 가르쳤습니다. 내일, 너는 죽을지도 모른다. [11.34]",
  "누군가 그것은 불길한 말이라고 하자, 그는 대답했습니다. 자연이 하는 일을 말하는 것은 불길한 말이 아니다. 그렇다면 곡식을 거둔다는 말도 불길하겠지. [11.34]"]),
 ("a golden wheat field at harvest time under a soft warm sky, half of it already reaped, a few bundled sheaves standing" + NOP, "n", [
  "황제는 옛 시 한 줄도 옮겨 적었습니다. 삶은 익은 이삭처럼 거두어진다. 한 사람은 태어나고, 한 사람은 떠난다. [7.40]",
  "이삭이 익어 거두어지는 것을 보고, 불행하다고 말하는 사람은 없습니다."]),
 (f"{P} and {W} watering flowers together on a sunny apartment balcony garden, relaxed faces", "m", [
  "오늘 할 일. 죽음이라는 말을, 오늘 한 번은 피하지 말고 소리 내어 말해 보십시오. 이름을 불러 주면, 그것은 덜 낯설어집니다."]),

 # ── 2. 누구도 비켜 가지 못한다 [3.3][8.25]
 ("c2", "c", ["둘째. 누구도 죽음을 비켜 가지 못합니다."]),
 (f"{W} looking at her phone with a quiet sad face while sitting on a park bench in the late afternoon, autumn leaves", "m", [
  "예를 들어, 나이가 들수록 휴대폰에 오는 문자 가운데 부고가 조금씩 늘어납니다.",
  "같이 학교를 다닌 친구, 한 직장에서 이십 년을 함께한 선배.",
  "그럴 때마다 마음 한쪽에서, 다음은 나일까 하는 생각이 고개를 듭니다."]),
 ("a long line of ancient Roman townspeople in plain wool cloaks walking slowly behind a simple wooden bier on a sunlit stone road outside a town, cypress trees", "r", [
  "황제가 다스리던 시절, 동방에서 돌아온 군대를 따라 무서운 역병이 로마 전역에 번졌습니다.",
  "수많은 사람이 쓰러지자, 황제는 가난한 사람들의 장례를 나랏돈으로 치러 주었습니다."]),
 (f"{EMP} sitting beside an empty place in a covered wooden Roman travelling carriage on a winter road, looking down with deep sorrow, grey sky", "e", [
  "그리고 백육십구년 겨울, 북쪽 전선에서 돌아오던 길에, 같은 수레에 타고 있던 공동 황제 루키우스 베루스가 갑자기 쓰러져, 며칠 만에 세상을 떠났습니다."]),
 (f"{EMP} reading a scroll at a plain wooden table in a stone room in the late afternoon, a {LAMP} unlit beside him, sober thoughtful face", "e", [
  "황제는 이렇게 적었습니다.",
  "히포크라테스는 많은 병을 고친 뒤, 자신도 병들어 죽었다. [3.3]",
  "알렉산드로스도, 폼페이우스도, 카이사르도, 수많은 도시를 무너뜨린 뒤 결국 삶을 떠났다. [3.3]"]),
 ("an ancient Roman roadside of old stone tombs and family grave monuments under umbrella pines in soft golden afternoon light" + NOP, "r", [
  "또 이렇게도 적었습니다. 루킬라는 베루스가 죽는 것을 보았고, 그 뒤에 루킬라도 죽었다. [8.25]",
  "안토니누스는 파우스티나가 죽는 것을 보았고, 그 뒤에 안토니누스도 죽었다. 모든 것이 이와 같다. [8.25]",
  "루킬라와 베루스는 황제의 어머니와 아버지, 안토니누스와 파우스티나는 그를 길러 준 양부모입니다."]),
 ("a calm blue sea meeting a sandy shore at golden hour, a small wooden boat pulled up on the sand" + NOP, "n", [
  "황제는 그 이름들을 적은 뒤에, 자신에게 짧게 말합니다.",
  "너는 배에 올랐고, 항해를 했고, 이제 해안에 닿았다. 내려라. [3.3]"]),
 (f"{W} lighting a small incense stick before a framed family photo at a simple home altar, calm respectful face, soft morning light", "m", [
  "나만 당하는 일이 아니라는 것. 그것은 차가운 말 같지만, 이상하게도 마음을 덜 외롭게 합니다.",
  "오늘 할 일. 먼저 떠난 사람의 이름을 하나 불러 보고, 그 사람이 남긴 좋은 습관 하나를 오늘 따라 해 보십시오."]),

 # ── 3. 내일이든 먼 훗날이든 [4.47][9.33]
 ("c3", "c", ["셋째. 내일이든 먼 훗날이든, 크게 다르지 않습니다."]),
 (f"{P} sitting in a bright hospital waiting area holding a health check-up envelope, staring at it, tense face", "m", [
  "예를 들어 건강검진에서 다시 검사를 받으라는 연락을 받고, 결과를 기다리는 일주일.",
  "그 일주일 동안, 몇 년을 더 사느냐가 세상에서 가장 큰 문제처럼 느껴집니다."]),
 (f"{EMP} standing on a stone terrace of a Roman villa at dawn, watching the first light over the hills, a quiet steady face", "e", [
  "황제는 이렇게 묻습니다.",
  "어떤 신이 너에게, 내일이나 늦어도 모레 죽는다고 알려 준다면, 너는 그것이 내일인지 모레인지 크게 마음 쓰지 않을 것이다. [4.47]",
  "그러니 여러 해 뒤에 죽는 것과 내일 죽는 것도, 큰 차이로 여기지 마라. [4.47]"]),
 ("an ancient stone sundial on a pedestal in a sunny Roman courtyard, a long thin shadow crossing its face, laurel bushes" + NOP, "r", [
  "하루와 이틀의 차이가 작다면, 십 년과 이십 년의 차이도, 끝없는 시간 앞에서는 작습니다.",
  "가장 늙어서 죽는 사람도, 일찍 떠난 사람과 같은 곳으로 간다. [9.33]"]),
 ("rows of weathered ancient Roman stone grave markers and small marble tombs under cypress trees in a quiet sunny Roman cemetery, wildflowers in the grass" + NOP, "r", [
  "황제는 오래 산 사람들의 이름도 하나씩 떠올려 보았습니다.",
  "카디키아누스, 파비우스, 율리아누스, 레피두스. 많은 사람을 땅에 묻어 준 그들도, 결국 자신이 묻혔다. [4.51]",
  "뒤로 끝없는 시간이 있고, 앞으로도 끝없는 시간이 있다. 그 사이에서 사흘을 산 사람과 삼대를 산 사람이 무엇이 다르겠느냐. [4.51]"]),
 (f"{P} walking slowly along a riverside path at golden hour, hands behind his back, looking at the water, peaceful face", "m", [
  "그러니 몇 년이 남았는지를 세는 대신, 오늘 하루가 어떤 하루였는지를 세어야 합니다.",
  "남은 해를 세는 사람은 불안해지고, 오늘을 세는 사람은 조금씩 차분해집니다.",
  "오늘 할 일. 잠들기 전에 오늘 잘한 일 한 가지만 적어 보십시오. 그 한 줄이 오늘을 온전한 하루로 만들어 줍니다."]),

 # ── 4. 두려워할 감각이 남지 않는다 [8.58][6.28]
 ("c4", "c", ["넷째. 죽음 뒤에는, 두려워할 감각이 남지 않습니다."]),
 ("an elderly Greek philosopher Socrates, bald with a white beard and a plain cloak, standing calmly and speaking before a crowd of seated Athenian citizens on stone benches in a sunny open-air court", "r", [
  "황제보다 육백 년 앞서, 아테네의 소크라테스는 사형 판결을 받은 자리에서 배심원들에게 이렇게 말했다고, 제자 플라톤이 기록했습니다.",
  "죽음은 둘 중 하나다. 꿈도 꾸지 않는 깊은 잠이거나, 다른 곳으로 떠나는 길이다.",
  "꿈 없는 잠이라면, 그보다 편한 밤은 없을 것이다. 그러니 나는 죽음을 나쁜 것이라고 생각하지 않는다.",
  "일흔의 소크라테스는 감옥에서 독이 든 잔을 차분히 받아 마셨고, 울음을 터뜨린 친구들을 오히려 그가 달랬다고 전해집니다."]),
 (f"{EMP} reading a scroll by a {LAMP} in a quiet stone room at evening, a wool blanket over his shoulders, a calm thoughtful face", "e", [
  "황제도 같은 생각을 이어 갔습니다.",
  "죽음을 두려워하는 사람은, 감각을 잃는 것이나 다른 감각을 얻는 것을 두려워한다. [8.58]",
  "감각이 없다면 아무 해도 느끼지 못할 것이고, 다른 감각을 얻는다면 너는 다른 생명으로 사는 것이니, 삶이 멈추는 것이 아니다. [8.58]"]),
 ("a quiet ancient Roman bedroom in soft late afternoon light, a low wooden bed with neatly folded cream wool blankets, an open window with a view of olive trees" + NOP, "r", [
  "그리고 죽음을 이렇게 풀어 적었습니다.",
  "죽음이란, 감각이 받는 자극이 그치고, 욕망을 잡아당기던 줄이 그치고, 생각의 분주한 움직임이 그치고, 몸을 섬기는 수고가 그치는 것이다. [6.28]"]),
 (f"{W} lying on a sofa covered with a light blanket, peacefully napping in warm afternoon sunlight, calm relaxed face", "m", [
  "우리가 두려워하는 것은 대개 죽음 그 자체가 아니라, 죽음을 상상하는 내 머릿속의 그림입니다.",
  "그 그림 속의 고통은, 정작 그때가 오면 느낄 내가 없습니다.",
  "오늘 할 일. 죽음이 떠올라 가슴이 답답해지면, 그것이 사실인지, 내가 그린 그림인지 한 번 물어보십시오."]),

 # ── 5. 두려운 것은 '이것'을 잃는 일 [10.29][12.31]
 ("c5", "c", ["다섯째. 우리가 두려운 것은, 사실 '이것'을 잃는 일입니다."]),
 (f"{P} sitting alone on a sofa at night, watching TV with a remote control in hand and a bowl of snacks, blank tired face, warm lamp light", "m", [
  "예를 들어 밤마다 늦게까지 켜 두는 텔레비전, 습관처럼 넘기는 휴대폰 화면.",
  "죽음이 무섭다고 하면서도, 우리는 남은 시간의 많은 부분을 이런 일에 그냥 흘려보냅니다."]),
 (f"{EMP} pausing in the middle of a Roman marble corridor with a half-rolled scroll in his hand, looking aside as if asking himself a question, morning light", "e", [
  "황제는 자신에게 이런 연습을 시켰습니다.",
  "무엇을 할 때마다 멈추어 스스로 물어라. 죽음이 두려운 것이, 바로 이것을 빼앗기 때문인가. [10.29]"]),
 ("a simple ancient Roman wooden table with a half-eaten bread loaf, a clay cup and scattered dice in warm afternoon light, an empty stool" + NOP, "r", [
  "이 물음 앞에 서면, 많은 것이 대답 대신 부끄러움을 남깁니다.",
  "이것을 못 하게 되는 것이 그렇게 아까운가. 아니라면, 지금도 이렇게 붙들고 있을 이유가 없습니다."]),
 (f"{EMP} standing in a bright Roman library hall among wooden shelves of rolled scrolls, looking upward thoughtfully, morning light", "e", [
  "황제는 한 걸음 더 들어가 묻습니다.",
  "너는 무엇을 바라느냐. 계속 존재하기를? 느끼고, 움직이고, 자라고, 말하고, 생각하기를? 이 가운데 무엇이 그토록 바랄 만한가. [12.31]",
  "이성과 신을 따르는 일을 귀하게 여긴다면, 죽음이 다른 것들을 빼앗는다고 괴로워하는 것은 맞지 않다. [12.31]"]),
 (f"{W} putting on walking shoes at the front door of an apartment in the early evening, a small smile, warm light", "m", [
  "정말로 아까운 것만 남기고 나면, 죽음이 빼앗아 갈 것도 그만큼 줄어듭니다.",
  "오늘 할 일. 오늘 하는 일 가운데 하나를 골라 물어보십시오. 이것을 못 하게 되는 게 두려운가. 아니라면, 그 시간을 오늘 다른 데 써 보십시오."]),

 # ── 6. 등잔은 꺼질 때까지 빛난다 [12.15][3.1]
 ("c6", "c", ["여섯째. 등잔은 꺼질 때까지, 빛을 잃지 않습니다."]),
 (f"a {LAMP}, burning steadily on a rough wooden table in a dim stone room, its small warm flame lighting a rolled scroll" + NOP, "r", [
  "황제는 작은 등잔불을 보며 이렇게 적었습니다.",
  "등잔불은 꺼질 때까지 빛을 잃지 않고 비춘다. 그런데 네 안의 진실과 정의와 절제는, 네가 죽기도 전에 꺼져야 하겠느냐. [12.15]"]),
 ("Seneca, a balding Roman philosopher about 65 with a short white beard and a plain wool toga, sitting calmly and speaking to a few grieving friends in a bright ancient Roman villa room, stone walls", "r", [
  "황제보다 백 년 앞서, 세네카는 네로 황제에게서 목숨을 끊으라는 명을 받았습니다.",
  "유언장을 쓸 시간도 허락받지 못하자, 그는 울고 있는 친구들을 돌아보며 말했습니다.",
  "내가 가진 것 가운데 가장 아름다운 것, 내 삶의 모습을 너희에게 남긴다. 역사가 타키투스가 남긴 기록입니다."]),
 (f"{EMP} writing on a wax tablet with a bronze stylus at a camp table outside his tent in morning light, focused steady face", "e", [
  "황제는 또 서두르라고 적었습니다.",
  "우리는 날마다 죽음에 가까워질 뿐 아니라, 사물을 알아보고 판단하는 힘이 몸보다 먼저 꺼질 수도 있다. 그러니 서둘러야 한다. [3.1]"]),
 (f"{P} making a phone call by a sunny window, a gentle emotional smile, a cup of tea on the sill", "m", [
  "서두른다는 것은 더 많이 하라는 뜻이 아닙니다.",
  "미뤄 둔 고맙다는 말, 미뤄 둔 미안하다는 말, 언젠가 하겠다던 그 말을, 정신이 맑을 때 하라는 뜻입니다.",
  "오늘 할 일. 미뤄 둔 전화 한 통을 오늘 거십시오. 등잔이 아직 밝을 때."]),

 # ── 7. 제때 끝나는 삶 [12.35][12.23]
 ("c7", "c", ["일곱째. 제때 끝나는 삶은, 나쁜 것이 아닙니다."]),
 ("a peaceful ancient Roman country villa bedroom at Lorium in soft golden evening light, an old grey-haired Roman man resting on a bed with eyes closed, a calm faint smile, a few attendants standing quietly", "r", [
  "황제를 길러 준 양아버지 안토니누스 피우스는, 일흔넷에 열병으로 마지막 날을 맞았습니다.",
  "그는 나라와 딸을 마르쿠스에게 맡기고, 행운의 여신의 금빛 상을 마르쿠스의 방으로 옮기게 했습니다.",
  "경비 대장이 그날의 암호를 묻자, 그는 한 단어를 말했습니다. 평정. 그리고 잠들듯 돌아누워 숨을 거두었습니다."]),
 (f"{EMP} sitting very still on a stone bench in a quiet Roman garden at golden hour, eyes lowered, holding a closed scroll, a serene face", "e", [
  "황제는 양아버지의 그 마지막 모습을 잊지 않았습니다. 그리고 이렇게 적었습니다.",
  "어떤 일이든 제때 멈춘 일은, 멈추었다고 해서 나쁠 것이 없다. 우리의 삶도 제때 끝난다면, 끝났다고 해서 나쁜 것이 아니다. [12.23]",
  "제때 오는 것만을 좋게 여기고, 이 세상을 더 오래 보든 더 짧게 보든 다를 것이 없는 사람에게는, 죽음도 두려운 것이 아니다. [12.35]"]),
 (f"{EMP} lying on a simple camp bed inside a leather army tent in soft afternoon light, propped on a wool pillow, calmly speaking to two Roman officers standing at the bedside, a {LAMP} on a stool", "e", [
  "십구 년 뒤, 다뉴브 전선의 진영에서 이번에는 황제 자신이 병으로 누웠습니다.",
  "눈물을 흘리는 친구들에게 그는 말했습니다. 어째서 나를 위해 우는가. 역병과, 우리 모두에게 오는 죽음을 생각하라.",
  "그리고 그날 암호를 묻는 경비 대장에게 이렇게 답했다고 전해집니다. 떠오르는 해에게 가라. 나는 이미 지고 있다."]),
 ("a vast Roman legionary camp on a river plain at sunrise, rows of leather tents and a wooden palisade, golden light spreading over the land" + NOP, "r", [
  "양아버지는 평정이라는 한 단어를, 그는 떠오르는 해라는 한마디를 남겼습니다.",
  "두 사람 모두, 떠나는 순간까지 남은 사람들의 내일을 먼저 생각했습니다."]),
 (f"{P} and {W}, a couple in their sixties, walking slowly hand in hand on a path covered with autumn leaves in warm afternoon light, seen from behind", "m", [
  "제때 끝난다는 것은, 다 마치지 못해도 괜찮다는 뜻입니다.",
  "내가 할 몫을 오늘 해 두면, 나머지는 다음 사람이 이어 갑니다.",
  "오늘 할 일. 나를 이어 갈 사람에게 남기고 싶은 한마디를, 오늘 한 줄로 적어 두십시오."]),

 # ── 정리
 ("a quiet ancient Roman courtyard at golden evening with a stone fountain, olive trees and long soft shadows" + NOP, "r", [
  "다시 짚어 보겠습니다. 첫째, 죽음은 태어남과 같은 자연의 일입니다. 둘째, 누구도 비켜 가지 못합니다.",
  "셋째, 내일이든 먼 훗날이든 크게 다르지 않습니다. 넷째, 죽음 뒤에는 두려워할 감각이 남지 않습니다.",
  "다섯째, 두려운 것은 사실 이것을 잃는 일입니다. 여섯째, 등잔은 꺼질 때까지 빛을 잃지 않습니다.",
  "일곱째, 제때 끝나는 삶은 나쁜 것이 아닙니다."]),
 # ── 맺음
 (f"{EMP} standing on a hilltop above a Roman road at sunset, wind in his red cloak, looking toward the horizon with a gentle calm face", "e", [
  "죽음을 생각하는 것은, 삶을 어둡게 하는 일이 아니라 오늘을 또렷하게 하는 일입니다.",
  "두려움이 다 사라지지 않아도 괜찮습니다. 두려움을 안은 채로도, 오늘 할 일은 할 수 있습니다.",
  "오늘 밤 등잔이 아직 밝을 때, 오늘 하루를 다 살아 두십시오.",
  "매일 밤, 황제처럼 생각하라."]),
]

# 썸네일 전용 새 장면(황제 얼굴 0장) — 구도·빛 서로 다르게: t1 낮·전신 뒷모습 가운데 / t2 밤·클로즈업 사물 오른쪽 / t3 노을·넓은 풍경 왼쪽 길
THUMBS = {
 "lf8t_1": f"{P} and {W}, an elderly Korean couple seen from behind, full body, walking slowly arm in arm down the middle of a long tree-lined path covered with yellow and red autumn leaves, "
           "bright clear afternoon daylight, golden ginkgo trees, the path receding into the distance. " + MODERN,
 "lf8t_2": "extreme close-up of a short burning-down beeswax candle stub with a small wavering flame and a thin curl of smoke on a rough wooden table, placed on the right side of the frame, "
           "an empty plain wooden chair softly out of focus behind it, deep night darkness around, warm amber glow. Timeless still life. No modern objects, no glass, no text, no letters, no logos." + NOP,
 "lf8t_3": "wide landscape of the ancient Appian Way at sunset: an old stone-paved Roman road starting at the left foreground and curving into the distance, lined with weathered stone tombs and umbrella pines, "
           "a vivid orange and rose sunset sky over gentle Roman hills, long shadows. Ancient Roman setting only. No modern objects, no text, no letters, no logos." + NOP,
}

# 줄이 많은 장면은 뒤쪽 줄에 두 번째 그림을 붙인다(목록형 45~60장). {장면 번호: (나눌 줄 위치, 장면, 종류)}
ALT = {
 2: (2, "a quiet ancient Roman legionary camp beside a wide river on a cold clear winter morning, smoke rising from campfires, soldiers in brown wool cloaks walking between leather tents", "r"),
 7: (2, "a stone threshing floor with a heap of freshly cut golden grain ears and a wooden pitchfork in warm ancient Roman sunlight" + NOP, "r"),
 11: (2, "rows of white chrysanthemum flowers arranged neatly on a table in a bright, calm Korean funeral hall, soft morning light" + NOP, "m"),
 15: (2, "a weathered marble funerary relief on an ancient Roman tomb showing a carved husband and wife clasping right hands, soft golden afternoon light, moss in the cracks" + NOP, "r"),
 22: (2, "a vast twilight sky with the first stars appearing over a perfectly calm sea, soft violet and gold horizon" + NOP, "n"),
 23: (2, "a hand holding a pen over a small open paper notebook on a wooden bedside table beside a warm lamp, the page blank, cozy evening" + NOP, "m"),
 25: (3, "a simple ancient Greek clay cup resting on a stone ledge inside a plain stone room, a single beam of warm daylight falling through a small high opening" + NOP, "r"),
 28: (2, f"{W} sitting up in bed at night with one hand on her chest, taking a slow calm breath, a warm bedside lamp, a peaceful face", "m"),
 37: (2, "a plain wooden table with closed wooden wax tablets and a bronze stylus in a sunlit ancient Roman villa room, a folded wool cloak on a stool" + NOP, "r"),
 39: (2, "an elderly Korean mother hugging her middle-aged son at the front door of a bright apartment, both smiling with moist eyes, warm light", "m"),
 41: (2, "a small gilded golden statue of the goddess Fortuna holding a rudder and a horn of plenty, standing on a marble pedestal in a softly lit Roman bedchamber" + NOP, "r"),
 42: (2, f"{EMP} walking slowly and alone through an olive grove at golden hour, hands clasped behind his back, a peaceful face", "e"),
 43: (2, "a Roman officer in a bronze helmet and red cloak standing at the entrance of a large leather command tent at sunset, the low sun on the horizon behind the camp", "r"),
 46: (2, "a wide river winding through green hills and olive groves in warm golden evening light" + NOP, "n"),
 47: (2, "the sun rising over layers of misty hills, golden rays spreading across a quiet valley" + NOP, "n"),
}
# 12/8 격자 점검: 강 위에 뜬 막사(e_02) · 현대 원형 건초 더미(s_08) · 아스팔트 길(s_15) · 유리창(s_27) · 현대 방(s_37b·s_41b) · 갓 씌운 전등(s_41) → 다시 만든다(lf8r_)
REDO = {
 "lf8e_02": f"{EMP} standing at the open flap of a leather army tent at dusk on a snowy riverbank camp, a long row of small campfires and tents stretching along the solid frozen ground behind him, calm grave face",
 "lf8s_08": "a golden wheat field at harvest time in ancient Italy, half of it reaped by hand, small hand-tied upright sheaves of wheat stalks standing in rows, a wooden rake leaning on one, soft warm sky. No round bales, no machinery, no tractors" + NOP,
 "lf8s_15": "an ancient Roman roadside of old stone tombs and family grave monuments under umbrella pines in soft golden afternoon light, beside an old road of large worn grey basalt paving stones, dry grass. No asphalt, no modern road" + NOP,
 "lf8s_27": "a quiet ancient Roman bedroom with rough plastered stone walls in soft late afternoon light, a low wooden bed with neatly folded cream wool blankets, a small open window with wooden shutters and no glass, olive trees outside" + NOP,
 "lf8s_37b": "a rough wooden table with closed wooden wax tablets and a bronze stylus beside a stone wall of an ancient Roman villa, a folded wool cloak on a three-legged stool, warm sunlight from a doorway, terracotta floor tiles" + NOP,
 "lf8s_41": f"an ancient Roman country villa bedroom with stone walls and a terracotta floor in soft golden evening light, an old grey-haired Roman man resting on a low wooden bed under wool blankets with eyes closed and a calm faint smile, a few attendants in tunics standing quietly, a {LAMP} on a stone ledge. No lampshades, no modern furniture",
 "lf8s_41b": "a small gilded golden statue of the goddess Fortuna holding a rudder and a horn of plenty, standing on a marble pedestal beside a stone wall with a painted red fresco band in an ancient Roman bedchamber, a low wooden bed with wool covers, warm evening light. No modern furniture" + NOP,
}
# 다시 만든 그림에도 남은 원형 건초(r_08)·아스팔트(r_15) → 그 부분을 잘라 낸 사본(lf8c_)
CROP = {"lf8r_08": "lf8c_08", "lf8r_15": "lf8c_15"}
SRC_RE = re.compile(r"\s*\[([^\]]+)\]\s*$")


def prompt_of(scene, kind):
    if kind == "e": return EMP_ID + " " + scene + ". " + ROMAN
    return scene + ". " + {"r": ROMAN, "n": NATURE, "m": MODERN}[kind]


def rows():
    out = []; n = 0
    for g, (scene, kind, lines) in enumerate(G, 1):
        if kind == "c": img = scene
        else:
            img = f"lf8{'e' if kind == 'e' else 's'}_{g:02d}"
            if img in REDO: img, scene = "lf8r_" + img.split("_", 1)[1], REDO[img]
        for i, t in enumerate(lines):
            n += 1; gg, im, sc, kd = g * 10, img, scene, kind
            if g in ALT and i >= ALT[g][0]:
                _, sc, kd = ALT[g]; gg = g * 10 + 1; im = f"lf8{'e' if kd == 'e' else 's'}_{g:02d}b"
                if im in REDO: im, sc = "lf8r_" + im.split("_", 1)[1], REDO[im]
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
        J = [j for j in E_ + S_ + T_ if j["id"].startswith("lf8r_")]
        json.dump(J, open(os.path.join(gd, f"EDL261208-lf08{sys.argv[3] if len(sys.argv) > 3 else 'r'}.json"), "w"), ensure_ascii=False, indent=1)
        print(f"다시 만들 그림 {len(J)}장"); return
    if len(sys.argv) <= 2 or sys.argv[2] == "img":
        json.dump(E_, open(os.path.join(gd, "EDL261208-lf08e.json"), "w"), ensure_ascii=False, indent=1)
        json.dump(S_ + T_, open(os.path.join(gd, "EDL261208-lf08s.json"), "w"), ensure_ascii=False, indent=1)
    if len(sys.argv) <= 2 or sys.argv[2] == "voice":
        V = []
        for r in R_:
            rt = r["k"] in RETAKE
            V.append({"name": r["k"], "id": EMPV, "line": r["text"], "emotion": "tonedown",
                      "tempo": 0.9 if rt else TEMPO, **({"take": RETAKE[r["k"]]} if rt else {})})
        json.dump({"requested": "2026-12-08T09:30", "note": "lf08 죽음이 두려워질 때 7가지 · 황제 명일 0.86", "tag": TAG, "keep": True,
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
           for f, a, b in [("cinematic_5.mp3", 1, q), ("sad_1.mp3", q, 2 * q), ("cinematic_4.mp3", 2 * q, n)]]
    S = {"root": "../../..", "gen_dir": "social/side/gen", "sfx_dir": "social/side/ed_long/sfx", "music_dir": "social/side/ed_long/music", "out_dir": "_long",
         "intro": {"logo": "docs/emperor/profile_final.png"}, "monologue_fx": "highpass=f=70,", "narr_fx": "", "voice_gain": {"mono": 3.8, "narr": 1.2, "cast": 1.2},
         "cap_scale": 1.35, "corner_logo": "scripts/side/ed_long/corner_logo.png",
         "id": "edl_lf08", "voice_dir": f"social/side/voice_samples/{TAG}", "voice_files": vf, "subs": subs,
         "monologue_voices": [r["k"] for r in R_], "music": mus, "shots": shots, "cast_voices": []}
    json.dump(S, open(os.path.join(HERE, "spec_lf08.json"), "w"), ensure_ascii=False, indent=1)
    print(f"장면 {n}개")


if __name__ == "__main__":
    {"gen": gen, "spec": spec}[sys.argv[1]]()
