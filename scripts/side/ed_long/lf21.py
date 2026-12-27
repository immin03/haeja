"""롱폼 B 목록 낭독 lf21 (12/27 17:30) 「벽에 대고 말하는 것 같을 때 덜 지치는 7가지 | 명상록」
계획 ed_longform_plan 12/27 행: 6권 · '말이 안 통하는 사람을 대하는 7가지'(쇼츠 '말 안 통하는 사람' 1,275회 근거).
계획 제목은 쇼츠 ep37「말이 안 통하는 사람을 대하는 4가지 방법」과 100% 같고 '말 안 통함' 60일 묶음(ep15·ep37)에 걸림
→ '벽에 대고 말하는 것 같을 때' 각도로 바꿈.
인용 절은 전부 장부에서 안 쓴 절: 6.53 8.14 4.38 4.6 6.55 6.35 4.12 7.70 6.22 6.39. 주인공 권 6권(앞 편 lf20 은 9권).
황제(명일) 한 목소리. 첫 8줄 속도 0.95 + 쉼 0.6초, 그 뒤 0.86 + 1.3초. 명상록·황제 소개 없음.
항목마다 생활 장면 하나: 동창 모임 뒤 버스 · 친구 아들 가게 얘기 끊기 · 무릎 영상 올리는 동창 대화방 · 기침에도 병원 안 가는 아흔 아버지 ·
 물 샌다고 문 두드린 아랫집 · 보증 서 달라는 사십 년 지기 · 이사 권하는 마흔 아들 · 밭 경계로 몇 해째인 옆집 어르신.
실제 사례 — 기록된 일화 3개(앞 편들에 안 쓴 것):
 제논 '귀가 둘이고 입이 하나인 것은 더 듣고 덜 말하라는 뜻'(디오게네스 라에르티오스 7.23),
 하인에게 화가 나 손을 든 채 멈춘 플라톤 '화난 사람을 벌하는 중이네', 벌은 다른 이에게 맡김(세네카 『화에 대하여』 3.12),
 시르미움 법정에서 원망을 쏟고 나가 버린 헤로데스 아티쿠스 앞에서 얼굴빛을 바꾸지 않은 황제(필로스트라토스 『소피스트 전기』 2.1).
황제(e)와 현대 장면(m)은 한 화면에 섞지 않는다.

저장소 루트에서:
  python3 scripts/side/ed_long/lf21.py gen    → scripts/side/gen/EDL261227-lf21{e,s,q}.json(그림·썸네일) + voices_req.json(tag lf21)
  python3 scripts/side/ed_long/lf21.py spec   → spec_lf21.json
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
TAG = "lf21"
PFX = "lf21"
DAY = "261227"
EMPV = "tc_62d66c2d1523be99355fda02"   # 명일(황제) — 한 목소리
TEMPO = 0.86
GAP = 1.3
OPEN_N, OPEN_TEMPO, OPEN_GAP = 8, 0.95, 0.6   # 12/13 점검: 첫 30초에 절반이 나감 → 첫 8줄은 빠르고 촘촘하게
RETAKE = {"d069": 2}   # 12/27 조각 검사: d069 소리 끌림 0.70초 → take 2·0.9
RETAKE_FILE = {}
TITLE = "벽에 대고 말하는 것 같을 때 덜 지치는 7가지 | 명상록"
THESIS = "말이 안 통하는 사람 앞에서는 끝까지 듣고 그가 두려워하는 것을 보며, 놀라지도 화난 때 설명하지도 말고, 원칙만 지킨 채 나부터 돌아본 뒤, 끝내 안 통하면 내 할 일만 하고 놓아 주라"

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

M = "a Korean man about 64 with short grey hair and thin metal glasses, a navy quilted vest over a light blue shirt"
FR = "a Korean man about 64 with a bald head and a grey moustache, in a brown padded jacket"
W = "a Korean woman about 62 with short curly grey hair in a mustard cardigan"
FA = "a frail Korean man about 91 with thin white hair, in a beige knitted vest"
SON = "a Korean man about 40 with short black hair in a dark green sweater"
NB = "a Korean woman about 58 with short dark hair in a grey zip-up fleece"
OLD = "a Korean countryside farmer about 76 with a weathered tanned face and white stubble, in a straw hat and a faded work jacket"

CARDS = {1: ("이기려 하기 전에, 끝까지 들어라", "Be in the speaker's mind"),
         2: ("그가 무엇을 두려워하는지 먼저 보라", "What opinions has this man about good and bad?"),
         3: ("그런 사람은 그렇게 한다, 놀라지 마라", "He will not allow the fig-tree to have juice"),
         4: ("화가 났을 때는, 오늘 설명하지 마라", "Would they listen to anybody else?"),
         5: ("맞춰 주되, 기둥은 내주지 마라", "They cling to the principles of their art"),
         6: ("말이 안 통하는 사람이, 나는 아닌가", "Change your opinion, if anyone sets you right"),
         7: ("끝내 안 통하면, 내 할 일만 하라", "I do my duty: other things trouble me not")}

# (장면, 종류, [줄...], 선택: (나눌 줄 위치, 두 번째 장면, 종류)) 종류: e=황제(grok+ref, 로마) / r=로마 / g=그리스 / n=자연 / m=현대 / c=번호 카드
# 줄 끝 [권.절] = 화면 위 출처 표기. 한 줄 = 녹음 한 줄.
G = [
 # ── 0초: 생활 장면 한 컷 + 얻는 것 한 줄 (빠르게, 그림 두 장)
 (f"{M} sitting alone by the window of a city bus at night, staring out at the passing street lights with a tired, frustrated, deflated face, warm interior light of the bus", "m", [
  "예순넷, 동창 모임에서 한 친구와 한 시간을 얘기하고 돌아오는 버스 안, 벽에 대고 말한 것 같아 창밖만 보던 밤이 있으셨을 겁니다.",
  "아무리 설명해도 안 통하는 사람 앞에서, 덜 다투고 덜 지치는 일곱 가지를, 황제의 문장과 실제 있었던 일로 짚어 드리겠습니다."],
  (1, f"{M} walking alone up a quiet apartment complex path at night under warm street lamps, hands in his vest pockets, shaking his head slightly with a weary sigh", "m")),

 # ── 1. 이기려 하기 전에, 끝까지 들어라 [6.53] — 친구 아들 가게 얘기 · 제논
 ("c1", "c", ["첫 번째. 이기려 하기 전에, 끝까지 들으십시오."]),
 (f"{M} and {FR} sitting across from each other at a small Korean restaurant table with soju glasses, the bald friend talking earnestly while the man with glasses cuts in, raising a finger with an impatient face, warm evening light", "m", [
  "예를 들어 동창 친구가, 아들이 가게를 차린다는 얘기를 꺼냅니다. 그 친구가 말을 다 하기도 전에, 나는 벌써 그건 안 된다는 말을 준비하고 있습니다.",
  "중간에 말을 자르고 내 생각을 늘어놓자, 친구 목소리도 커지고, 결국 둘 다 자기 말만 하다 헤어집니다."],
  (1, f"{FR} sitting alone at the restaurant table with his arms crossed and a hurt, closed face, an empty seat across from him, warm evening light", "m")),
 ("an ancient Greek philosopher about 60, lean and tanned, with a short grey beard, in a plain worn cloak, standing in a sunlit painted stone colonnade in Athens, raising one finger to his ear with a calm, wry smile while a talkative young man in a chiton gestures wildly in front of him, bright daylight", "g", [
  "스토아 철학을 연 제논 앞에서, 한 젊은이가 쉬지 않고 떠들어 댄 적이 있습니다.",
  "디오게네스 라에르티오스의 『철학자 열전』에 따르면, 제논은 이렇게 말했습니다. 우리에게 귀가 둘이고 입이 하나인 것은, 더 많이 듣고 덜 말하라는 뜻이라네."],
  (1, "a sunlit painted stone colonnade in ancient Athens with tall columns and long soft shadows on the stone floor" + NOP, "g")),
 (f"{EMP} sitting on a stone bench in a sunlit portico, leaning forward with his elbows on his knees, listening intently to someone off-frame with a patient, attentive, open face, warm morning light", "e", [
  "황제는 이렇게 적었습니다.",
  "남이 하는 말에 주의 깊게 귀 기울이는 버릇을 들여라. 할 수 있는 한, 말하는 사람의 마음속에 들어가 보라. [6.53]",
  "말이 안 통한다는 느낌은, 대개 상대가 다 말하기도 전에, 내가 대답을 정해 버렸을 때 생깁니다.",
  "들으면서 반박할 말을 고르면, 귀는 열려 있어도 마음은 닫혀 있습니다.",
  "끝까지 들어 주면, 이상하게도 상대가 먼저 목소리를 낮춥니다."],
  (2, "a quiet sunlit Roman portico with a plain stone bench and a potted olive tree, soft morning shadows" + NOP, "r")),
 (f"{M} and {FR} sitting on a park bench in bright autumn daylight, the man with glasses listening and nodding with a gentle face while his bald friend talks and smiles, paper cups of coffee in their hands", "m", [
  "오늘 누군가와 말이 막히면, 내 생각을 말하기 전에 한 번만 되물어 보십시오. 그러니까 자네 말은, 이런 뜻이지.",
  "그 한마디를 들으면, 상대는 비로소 내 말을 들을 자리를 엽니다."]),

 # ── 2. 그가 무엇을 두려워하는지 먼저 보라 [8.14][4.38] — 무릎 영상 올리는 동창
 ("c2", "c", ["두 번째. 고집을 꺾으려 하기 전에, 그 사람이 무엇을 두려워하는지 먼저 보십시오."]),
 (f"{M} sitting on his living room sofa frowning at his smartphone, typing a long reply with an irritated, exasperated face, soft afternoon light", "m", [
  "예를 들어 동창 대화방에 한 친구가, 이것만 먹으면 무릎이 낫는다는 영상을 날마다 올립니다.",
  "근거가 없다고 몇 번을 써도, 그 친구는 더 긴 영상을 올리며, 너는 몰라서 그런다고 합니다.",
  "말이 안 통하는 사람이라고, 대화방을 나가 버리고 싶어집니다."],
  (2, f"{FR} sitting alone on the edge of his bed rubbing his sore knee with a worried, anxious face, a walking stick leaning against the bed, soft morning light", "m")),
 (f"{EMP} standing in a sunlit villa garden, studying the face of a worried old Roman man in a grey wool cloak who is speaking anxiously, the emperor's face thoughtful, searching and understanding, warm afternoon light", "e", [
  "황제는 이렇게 적었습니다.",
  "누구를 만나든 곧바로 스스로에게 물어라. 이 사람은 무엇을 좋다고, 무엇을 나쁘다고 여기는가. 즐거움과 괴로움, 명예와 치욕, 삶과 죽음에 대해 그가 이러이러한 생각을 가졌다면, 그가 이러이러한 일을 하는 것은 조금도 놀랍지 않다. 그는 그렇게 할 수밖에 없다는 것을, 나는 기억할 것이다. [8.14]",
  "그리고 또 적었습니다. 사람들을 이끄는 생각을 살펴보라. 그들이 무엇을 피하고, 무엇을 좇는지. [4.38]",
  "그 친구가 좇는 것은 영상이 아니라, 다시 성큼성큼 걷고 싶은 마음입니다. 피하는 것은, 수술대와 지팡이입니다.",
  "두려움에서 나온 고집은, 근거를 아무리 대도 꺾이지 않습니다. 근거가 아니라 두려움이 붙들고 있기 때문입니다.",
  "무엇이 두려운지 보이면, 그 고집은 더 이상 이상해 보이지 않습니다."],
  (3, "a sunlit Roman villa garden path with low clipped hedges and a stone bench under a fig tree, warm afternoon light" + NOP, "r")),
 (f"{M} and {FR} walking slowly together along a flat riverside path in bright daylight, the man with glasses matching his friend's careful pace, both smiling, the friend's hand on his own knee", "m", [
  "오늘 고집을 부리는 사람이 있다면, 맞다 틀리다 대신, 이렇게 물어 보십시오. 그게 왜 그렇게 마음에 걸렸나.",
  "무릎이 그렇게 아팠구나. 그 한마디가, 열 개의 근거보다 먼저 닿습니다."]),

 # ── 3. 그런 사람은 그렇게 한다, 놀라지 마라 [4.6] — 병원 안 가는 아흔 아버지
 ("c3", "c", ["세 번째. 그런 사람은 그렇게 합니다. 놀라지 마십시오."]),
 (f"{FA} sitting in an old armchair in a modest Korean home, waving his hand dismissively with a stubborn, proud face while {SON} kneels beside him pleading, soft daylight from the window", "m", [
  "예를 들어 아흔 넘은 아버지가, 기침이 한 달째인데도 병원에는 안 가신다고 합니다.",
  "자식이 몇 번을 말씀드려도 대답은 같습니다. 내 몸은 내가 안다, 괜찮다.",
  "돌아서 나오면, 속상함보다 화가 먼저 올라옵니다. 왜 저렇게 말이 안 통하실까."],
  (2, f"{SON} sitting alone in his parked car outside an old house, both hands on the steering wheel, head bowed with a frustrated, helpless face, soft evening light", "m")),
 (f"{EMP} standing beside an old gnarled fig tree heavy with ripe purple figs in a sunlit Roman orchard, holding a broken fig in his hand with milky sap on the stem, looking at it with a calm, accepting, wry face, warm late afternoon light", "e", [
  "황제는 이렇게 적었습니다.",
  "이런 사람들이 이런 일을 하는 것은 자연스러운 일이다. 어쩔 수 없는 일이다. 그렇게 되지 않기를 바라는 사람은, 무화과나무에 즙이 없기를 바라는 사람이다. [4.6]",
  "무화과나무에서 즙이 나온다고 화를 내는 사람은 없습니다. 원래 그런 나무이기 때문입니다.",
  "아흔 해를 그렇게 살아오신 분이, 자식 말 몇 마디에 바뀌기를 바라는 것이, 어쩌면 더 무리한 바람입니다.",
  "놀라지 않으면, 화낼 일이 줄어듭니다. 그리고 화가 줄면, 다른 길이 보입니다."],
  (3, "close-up of ripe purple figs and broad green leaves on an old fig tree branch in warm late afternoon sunlight" + NOP, "n")),
 (f"{SON} helping {FA} put on his coat at the front door of an old house, the old father smiling a little, softened, as if agreeing to go out together, bright soft morning light", "m", [
  "오늘 그 고집을 꺾으려 하지 말고, 고집은 그대로 두고, 길을 바꿔 보십시오.",
  "아버지, 병원에 가시라는 말 대신, 아버지, 제가 검사를 받는데 같이 좀 가 주세요.",
  "자식을 도와 달라는 부탁이면, 고집 센 분도 신발을 신으십니다."]),

 # ── 4. 화가 났을 때는, 오늘 설명하지 마라 [6.55] — 아랫집 누수 · 플라톤
 ("c4", "c", ["네 번째. 둘 중 하나라도 화가 나 있을 때는, 오늘 설명하지 마십시오."]),
 (f"{NB} standing in an apartment hallway outside an open front door, red-faced and shouting angrily, pointing downward at the floor, while {M} in the doorway tries to explain with both palms raised, harsh but warm hallway light", "m", [
  "예를 들어 아랫집에서 물이 샌다며, 이웃이 문을 두드립니다. 얼굴은 이미 붉게 달아올라 있습니다.",
  "우리 집 탓이 아닐 수도 있다고 차근차근 설명할수록, 이웃의 목소리는 더 커집니다.",
  "결국 복도에서 둘 다 언성을 높이고, 그날 일은 더 꼬여 버립니다."],
  (2, "a quiet Korean apartment hallway with closed front doors and a damp water stain spreading on the pale ceiling, soft light" + NOP, "m")),
 (f"{EMP} standing on a wooden ship deck under a grey windy sky beside the helmsman at the steering oar, watching angry sailors shouting at the helmsman, the emperor's face grave, calm and wise", "e", [
  "황제는 이렇게 적었습니다.",
  "선원들이 키잡이를 욕하고, 환자들이 의사를 욕한다면, 그들이 누구의 말인들 듣겠는가. 키잡이가 어떻게 배에 탄 사람들을 지키고, 의사가 어떻게 환자를 낫게 하겠는가. [6.55]",
  "화가 난 사람은, 바른말도 욕으로 듣습니다. 그때 하는 설명은, 아무리 옳아도 불에 기름입니다."],
  (2, "the wooden steering oar and stern of an ancient Roman merchant ship on a choppy grey-blue sea under a windy sky" + NOP, "n")),
 ("an ancient Greek philosopher about 60 with a broad forehead, a full greying beard and a wool himation, standing frozen in a sunlit stone courtyard of a Greek house with his right hand raised in the air and an expression of sudden self-awareness, a young servant kneeling before him with bowed head, a friend entering through a doorway with a puzzled face, bright daylight", "g", [
  "세네카의 『화에 대하여』에는 플라톤의 이야기가 나옵니다. 잘못을 저지른 하인에게 화가 난 플라톤이, 직접 벌을 주려고 손을 들었다가, 그대로 멈춰 섰습니다.",
  "마침 들어온 친구가 무엇을 하느냐고 묻자, 플라톤은 답했습니다. 화가 난 사람을 벌하는 중이라네.",
  "그리고 그 일을 다른 사람에게 맡겼습니다. 지금은 내가 화가 나 있으니, 내가 하면 지나치게 될 것이라고."],
  (2, "an empty sunlit courtyard of an ancient Greek house with a stone doorway, a wooden stool and a clay jar in the shade" + NOP, "g")),
 (f"{M} and {NB} standing calmly together in an apartment hallway the next morning, looking up at the ceiling stain together, both faces cooled and cooperative, bright soft daylight", "m", [
  "상대가 화가 나 있으면 내 말이 들리지 않고, 내가 화가 나 있으면 내 말이 칼이 됩니다.",
  "오늘 둘 중 한 사람이라도 얼굴이 달아올랐다면, 설명은 내일로 미루십시오.",
  "지금은 서로 속이 상했으니, 내일 같이 한번 봅시다. 그 한마디로, 싸움 대신 약속이 남습니다."]),

 # ── 5. 맞춰 주되, 기둥은 내주지 마라 [6.35] — 보증 서 달라는 사십 년 지기
 ("c5", "c", ["다섯 번째. 맞춰 줄 데까지는 맞춰 주되, 기둥은 내주지 마십시오."]),
 (f"{FR} leaning across a coffee shop table toward {M}, pleading with pressed palms and an anxious, insistent face, a folded document on the table between them, the man with glasses leaning back uncomfortably, soft daylight", "m", [
  "예를 들어 사십 년 지기 친구가, 이번 한 번만 보증을 서 달라고 찾아옵니다.",
  "형편이 안 된다고 해도, 친구 좋다는 게 뭐냐, 너까지 이러냐며, 같은 부탁을 일주일째 되풀이합니다.",
  "거절할 이유를 길게 늘어놓을수록, 친구는 그 이유 하나하나를 붙들고 다시 조릅니다."],
  (2, f"{M} sitting alone at his kitchen table late at night with his reading glasses pushed up, rubbing his eyes with a torn, exhausted face, his phone face down beside a cup of tea, warm lamp light", "m")),
 (f"{EMP} standing in a sunlit Roman building site beside a master builder with a measuring rod, both looking at a half-built stone wall with a firm, steady, principled face, the emperor's hand resting on a solid stone column, warm morning light", "e", [
  "황제는 이렇게 적었습니다.",
  "장인들을 보지 못하는가. 그들은 기술을 모르는 사람들에게 어느 정도까지는 맞춰 준다. 그러면서도 자기 기술의 원칙은 꽉 붙들고, 거기서 벗어나기를 견디지 않는다. [6.35]",
  "솜씨 좋은 목수는, 집주인이 바라는 대로 창문 자리도 바꿔 주고 색도 바꿔 줍니다. 하지만 기둥을 빼 달라는 말에는 고개를 젓습니다.",
  "말이 안 통하는 사람과의 실랑이는, 대개 내가 기둥까지 내줄 듯 흔들릴 때 길어집니다.",
  "들어줄 것과 들어줄 수 없는 것이 내 안에서 분명하면, 말은 짧아집니다."],
  (2, "a sturdy stone column and a half-built Roman brick wall with wooden scaffolding in warm morning light" + NOP, "r")),
 (f"{M} and {FR} sitting at a simple Korean restaurant sharing a hot stew, the man with glasses calmly pouring a drink for his friend with a kind but firm face, the friend nodding, resigned but warm, warm evening light", "m", [
  "오늘 끝없이 조르는 사람이 있다면, 들어줄 수 있는 것부터 먼저 내밀고, 안 되는 것은 한 문장으로만 말하십시오.",
  "밥은 내가 사겠네. 그런데 보증은 못 서네.",
  "이유를 덧붙이지 말고, 그 한 문장을, 같은 목소리로 몇 번이고 되풀이하면 됩니다."]),

 # ── 6. 말이 안 통하는 사람이, 나는 아닌가 [4.12][7.70] — 이사 권하는 마흔 아들
 ("c6", "c", ["여섯 번째. 혹시 말이 안 통하는 사람이, 나는 아닌지 보십시오."]),
 (f"{SON} sitting at a dining table with his father {M}, showing him a printed apartment floor plan and explaining earnestly, while the father turns his face away with crossed arms and a stubborn, dismissive look, soft afternoon light", "m", [
  "예를 들어 마흔 아들이 몇 달째 권합니다. 아버지, 계단 많은 이 집 말고, 엘리베이터 있는 데로 옮기시지요.",
  "아버지는 그때마다 같은 말로 자릅니다. 내 집은 내가 안다. 너는 신경 쓰지 마라.",
  "어느 날 아들이 현관을 나서며, 지나가듯 말합니다. 아버지하고는 말이 안 통해요. 그 말이 오래 귀에 남습니다."],
  (2, f"{M} standing alone at the bottom of a steep outdoor concrete stairway of an old hillside apartment, one hand on the railing, looking up the stairs with a quiet, self-questioning face, soft evening light", "m")),
 (f"{EMP} sitting alone in a quiet stone room with a scroll open on his knees, looking up from it with a humble, self-questioning, slightly ashamed face, warm afternoon light through a high window", "e", [
  "황제는 늘 준비해 둘 규칙 두 가지를 적었습니다. 그 가운데 하나는 이것입니다.",
  "누가 곁에서 너를 바로잡아 주고 네 생각을 돌려놓으면, 생각을 바꾸어라. 다만 그것이 옳고 모두에게 이롭다는 납득에서 바꾸어야지, 듣기 좋거나 체면이 서서 바꾸어서는 안 된다. [4.12]",
  "그리고 스스로에게 이렇게 물었습니다. 죽지 않는 신들도 그 오랜 세월 이런 사람들을 참아 주며 오히려 돌보는데, 곧 끝날 너는 남을 견디는 데 지쳤는가. 너 자신도 그들 가운데 하나이면서. [7.70]",
  "로마를 다스린 사람도, 자기를, 남이 견디기 힘든 사람 가운데 하나로 셌습니다.",
  "내 말이 안 통한다고 느낄 때, 상대도 똑같이 느끼고 있을 때가 많습니다."],
  (2, "a quiet Roman stone room with a wooden chair, a closed scroll on a small table and a shaft of warm afternoon light from a high window" + NOP, "r")),
 (f"{M} and {SON} walking together through a bright new apartment lobby with an open elevator, the father looking around with a curious, softened face while the son smiles with relief, bright soft daylight", "m", [
  "오늘 식구나 친구가 같은 말을 세 번 넘게 했다면, 한 번은 이렇게 답해 보십시오. 그래, 네 말에도 일리가 있다. 한번 같이 알아보자.",
  "당장 생각을 바꾸지 않아도 됩니다. 들어 볼 문만 열어 두어도, 나는 말이 통하는 사람이 됩니다."]),

 # ── 7. 끝내 안 통하면, 내 할 일만 하라 [6.22][6.39] — 밭 경계 옆집 어르신 · 헤로데스 아티쿠스
 ("c7", "c", ["일곱 번째. 끝내 안 통하면, 내 할 일만 하고 놓아 주십시오."]),
 (f"{M} in a work cap standing in a small countryside vegetable field beside a wooden boundary stake, arguing with {OLD} who points stubbornly at the ground, both faces stiff and annoyed, bright daylight", "m", [
  "예를 들어 시골 밭 경계를 두고, 옆집 어르신과 몇 해째 말이 안 통합니다.",
  "측량한 서류를 보여 드려도, 내 아버지 때부터 여기까지였다는 말만 되풀이하십니다.",
  "밭에 갈 때마다 그 말뚝이 눈에 밟혀, 농사짓는 즐거움까지 사라졌습니다."],
  (2, "a small Korean countryside vegetable field with rows of red pepper plants and a lone wooden boundary stake in bright daylight" + NOP, "m")),
 (f"{EMP} seated on a raised judgment chair in a stone hall of a Roman military town, his face perfectly composed and unmoved, watching a wealthy grey-bearded Greek nobleman in a fine white himation storm angrily out of the hall with his arm raised, officials standing aside, warm daylight from high windows", "e", [
  "필로스트라토스의 『소피스트 전기』에는, 황제 자신이 겪은 일이 나옵니다.",
  "아테네의 이름난 부자 헤로데스 아티쿠스가 시르미움의 황제 법정에 섰을 때, 그는 변론 대신 황제를 향해 원망을 쏟아 냈습니다. 루키우스를 그렇게 대접했는데, 이것이 내가 받는 보답입니까.",
  "그러고는 판결도 기다리지 않고, 법정을 나가 버렸습니다.",
  "황제는 얼굴빛 하나 바꾸지 않았고, 미간도 찌푸리지 않았습니다. 그리고 아테네 사람들을 향해 말했습니다. 헤로데스가 허락하지 않더라도, 여러분은 변론을 하십시오."],
  (3, "a grand empty stone judgment hall of a Roman town with a raised seat, tall columns and warm daylight falling from high windows" + NOP, "r")),
 (f"{EMP} walking alone along a sunlit country path between green fields in early morning, his red cloak over his shoulders, his face calm, unburdened and kind, warm golden light", "e", [
  "황제는 이렇게 적었습니다.",
  "나는 내 할 일을 한다. 다른 것들은 나를 어지럽히지 못한다. 그것들은 생명이 없는 것이거나, 이성이 없는 것이거나, 길을 잃고 헤매며 길을 모르는 것이기 때문이다. [6.22]",
  "그리고 또 적었습니다. 네 몫으로 함께하게 된 사람들을 사랑하라. 다만 참으로, 진심으로. [6.39]",
  "모든 사람과 말이 통할 수는 없습니다. 통하지 않는 사람은, 길을 잃은 사람이지, 나를 해치러 온 사람이 아닙니다.",
  "할 말을 분명히 한 번 했다면, 그다음은 그 사람의 몫입니다."],
  (2, "a sunlit country path between green fields and low stone walls in early morning mist with soft golden light" + NOP, "n")),
 (f"{M} in a work cap tending his pepper plants in a sunny countryside field, waving a friendly greeting to {OLD} on the field path, who nods back with a small smile, warm morning light", "m", [
  "오늘 끝내 안 통하는 사람이 있다면, 할 말은 한 번 분명히 해 두고, 그다음은 내 밭을 가꾸십시오.",
  "그리고 인사만은 끊지 마십시오. 어르신, 올해 고추가 잘됐네요.",
  "말은 안 통해도, 인사는 통합니다."]),

 # ── 정리
 (f"{EMP} standing in a sunlit villa courtyard in late afternoon beside a stone well, looking toward the viewer with a warm, patient, composed face", "e", [
  "일곱 가지를 다시 짚어 보겠습니다.",
  "첫째, 이기려 하기 전에 끝까지 들으십시오. 둘째, 그 사람이 무엇을 두려워하는지 먼저 보십시오.",
  "셋째, 그런 사람은 그렇게 합니다. 놀라지 마십시오. 넷째, 화가 나 있을 때는 오늘 설명하지 마십시오.",
  "다섯째, 맞춰 줄 데까지는 맞춰 주되 기둥은 내주지 마십시오. 여섯째, 혹시 말이 안 통하는 사람이 나는 아닌지 보십시오.",
  "그리고 일곱째, 끝내 안 통하면 내 할 일만 하고 놓아 주십시오."],
  (3, "a wide view of a peaceful Roman villa courtyard at golden hour with a stone well, a fig tree and long soft shadows" + NOP, "r")),
 # ── 맺음
 (f"{EMP} standing on a stone terrace at sunset with his red cloak around his shoulders, looking out over a wide river valley with a calm, steady, gentle face, golden light", "e", [
  "말이 안 통하는 사람은 어디에나 있습니다. 황제의 법정에도 있었습니다.",
  "귀가 둘인 까닭을 말한 제논처럼, 들었던 손을 멈춘 플라톤처럼, 얼굴빛 하나 바꾸지 않은 황제처럼, 이기는 말보다 지치지 않는 마음을 고르면 됩니다.",
  "일곱 가지를 다 하지 않으셔도 됩니다. 오늘은 하나만 골라 해 보십시오.",
  "벽 같은 사람 앞에서, 나까지 벽이 되지 않으면, 그것으로 충분합니다."],
  (2, "a wide calm river valley at sunset seen from a stone terrace, soft golden haze over the water and distant hills" + NOP, "n")),
 (f"{M} and {FR} laughing together on a sunny park bench, the man with glasses listening with a warm smile while his bald friend tells a story, bright golden afternoon light", "m", [
  "오늘 말이 막히는 사람을 만나면, 반박하기 전에, 숨 한 번, 되묻기 한 번을 먼저 해 보십시오."]),
]
ALT = {g: e[3] for g, e in enumerate(G, 1) if len(e) > 3}
G = [e[:3] for e in G]

# 썸네일 후보 9장 — 모두 황제(그 편 상황 속: 말이 안 통하는 사람 앞). 머리말·꼬리말은 scripts/side/gen/EDL261213-thv.json 과 같고 가운데 상황 문장만 바꾼다.
# 지난 썸네일과 색·빛이 겹치지 않게: 사프란 노을·은록 올리브·짙은 남색 횃불 밤·장밋빛 새벽·구리빛 너도밤나무 숲·연한 모래빛 군영 천막·이끼 낀 초록 돌벽·청회색 폭풍 하늘·버건디 휘장.
THV_TAIL = (" Ancient Roman setting only: stone, wood, clay, bronze, wool. No modern objects, no modern furniture, no glass. Photorealistic cinematic film still, shallow depth of field. "
            "Composition for a horizontal 16:9 frame: the man is on the right side, his head and shoulders large, his face filling the right 40 percent of the frame with eyes in the upper third; "
            "the left 55 percent of the frame is a soft out-of-focus darker background with no objects and no people. Rich warm colours, crisp sharp detail on the skin and eyes, strong readable emotion on his face. No text, no letters, no logos.")
THV_TAIL_BRIGHT = THV_TAIL.replace("soft out-of-focus darker background", "soft out-of-focus bright sunlit background")
THUMBS = {
 f"{PFX}te_1": ("He stands in a council hall while a general shouts at him off-frame, his lips firmly closed, jaw set, listening in patient, weary silence, looking toward the camera, "
                "deep saffron-orange sunset light pouring through the columns behind him." + THV_TAIL),
 f"{PFX}te_2": ("He raises one open palm calmly as if to stop an argument, looking toward the camera with a firm, composed, quietly exhausted face, "
                "silver-green olive grove in bright midday sun behind him." + THV_TAIL_BRIGHT),
 f"{PFX}te_3": ("He stands alone after a long argument, exhaling a deep sigh with his eyes half closed and his hand on his chest, looking toward the camera, "
                "deep navy night with warm torchlight flickering on his face." + THV_TAIL),
 f"{PFX}te_4": ("He presses two fingers to his temple with a tired, long-suffering half-smile, as if he has explained the same thing ten times, looking toward the camera, "
                "soft rose-pink dawn sky behind him." + THV_TAIL_BRIGHT),
 f"{PFX}te_5": ("He stands in an autumn beech forest, looking toward the camera with a patient, listening, slightly frustrated face, his head tilted as if hearing stubborn words, "
                "glowing copper and rust-brown autumn leaves." + THV_TAIL_BRIGHT),
 f"{PFX}te_6": ("He stands at the entrance of a pale sand-coloured army tent at a frontier camp, looking toward the camera with a stern, restrained, unmoved face after hearing insults, "
                "pale beige canvas and dusty warm afternoon light." + THV_TAIL_BRIGHT),
 f"{PFX}te_7": ("He leans against an old mossy green stone wall, looking toward the camera with a weary, resigned but kind face, as if talking to a wall, "
                "deep moss green and soft diffused daylight." + THV_TAIL_BRIGHT),
 f"{PFX}te_8": ("He stands on a hill under a dramatic blue-grey storm sky, his red cloak blowing, looking toward the camera with a calm, unshaken face while the wind roars, "
                "slate blue clouds and a thin bright gap of light." + THV_TAIL),
 f"{PFX}te_9": ("He sits in a judgment chair before deep burgundy wool curtains, his chin resting on his hand, looking toward the camera with a composed, patient, unreadable face, "
                "rich burgundy and warm bronze light." + THV_TAIL),
}
REDO = {   # 12/27 격자: 상대가 황제와 닮음(e_09·e_17) · 격자창 유리(e_26·s_26b·s_30b) · 배에 현대식 조타륜(s_17b) · 말뚝이 십자가 모양(s_29b) · 농부가 둘(s_32)
 "lf21e_09": f"{EMP} standing in a sunlit villa garden, listening to a worried bald old Roman man with a white fringe of hair and a clean-shaven wrinkled face in a grey wool cloak who speaks anxiously, the emperor's face thoughtful and understanding, warm afternoon light",
 "lf21e_17": f"{EMP} standing alone at the stern rail of an ancient wooden ship under a grey windy sky, looking toward the shouting crew off-frame with a grave, calm, wise face, a long wooden steering oar beside him, no other people visible",
 "lf21e_26": f"{EMP} sitting alone in a quiet stone room with a scroll open on his knees, looking up from it with a humble, self-questioning face, warm afternoon light falling through a small open square window hole in the thick stone wall with no frame and no panes",
 "lf21s_17b": "the curved wooden stern of an ancient Roman merchant ship with one long wooden steering oar hanging over the side into a choppy grey-blue sea under a windy sky, no wheel. Empty scene with no people at all",
 "lf21s_26b": "a quiet Roman stone room with a wooden chair, a closed scroll on a small table and a shaft of warm afternoon light from a small open window hole in the thick stone wall with no frame and no panes. Empty scene with no people at all",
 "lf21s_29b": "a small Korean countryside vegetable field with rows of red pepper plants and one short thick plain wooden stake post about knee high marking the boundary at the edge of the field, bright daylight. Empty scene with no people at all",
 "lf21s_30b": "a grand empty stone judgment hall of a Roman town with a raised stone seat, tall columns and warm daylight falling from high open arched openings with no windows and no panes. Empty scene with no people at all",
 "lf21s_32": f"{M} in a work cap tending pepper plants in a sunny field, waving a friendly greeting to one old Korean farmer in a straw hat on the field path, who nods back with a small smile, only two people, warm morning light",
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
            assert len(p) <= 780, (r["img"], len(p))
            S_.append({"id": r["img"], "kind": "image", "endpoint": "z-image/turbo", "raw_prompt": True, "body": {"prompt": p, "aspect_ratio": "16:9"}})
    T_ = [{"id": k, "kind": "image", "endpoint": "xai/grok-imagine-image-2.0", "ref": [EMP_REF], "body": {"aspect_ratio": "16:9", "prompt": EMP_ID + " " + v}}
          for k, v in THUMBS.items()]
    return E_, S_, T_


def gen():
    E_, S_, T_ = jobs(); R_ = rows(); gd = os.path.join(ROOT, "scripts/side/gen")
    if len(sys.argv) > 2 and sys.argv[2] == "redo":
        J = [j for j in E_ + S_ + T_ if j["id"].startswith(PFX + "r_")]
        json.dump(J, open(os.path.join(gd, f"EDL{DAY}-{PFX}{sys.argv[3] if len(sys.argv) > 3 else 'r'}.json"), "w"), ensure_ascii=False, indent=1)
        print(f"다시 만들 그림 {len(J)}장"); return
    if len(sys.argv) <= 2 or sys.argv[2] == "img":
        # side-gen 1회 상한 $3 → 한 파일 25장 이하
        json.dump(E_ + T_, open(os.path.join(gd, f"EDL{DAY}-{PFX}e.json"), "w"), ensure_ascii=False, indent=1)
        json.dump(S_[:25], open(os.path.join(gd, f"EDL{DAY}-{PFX}s.json"), "w"), ensure_ascii=False, indent=1)
        if S_[25:]: json.dump(S_[25:], open(os.path.join(gd, f"EDL{DAY}-{PFX}q.json"), "w"), ensure_ascii=False, indent=1)
    if len(sys.argv) <= 2 or sys.argv[2] == "voice":
        V = []
        for r in R_:
            rt = r["k"] in RETAKE
            V.append({"name": r["k"], "id": EMPV, "line": r["text"], "emotion": "tonedown",
                      "tempo": 0.9 if rt else (OPEN_TEMPO if r["n"] <= OPEN_N else TEMPO), **({"take": RETAKE[r["k"]]} if rt else {})})
        json.dump({"requested": "2026-12-27T09:30", "note": "lf21 벽에 대고 말하는 것 같을 때 7가지 · 황제 명일 첫 8줄 0.95 뒤 0.86", "tag": TAG, "keep": True,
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
    vf.update(RETAKE_FILE)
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
         "id": f"edl_{TAG}", "voice_dir": f"social/side/voice_samples/{TAG}", "voice_files": vf, "subs": subs,
         "monologue_voices": [r["k"] for r in R_], "music": mus, "shots": shots, "cast_voices": []}
    json.dump(S, open(os.path.join(HERE, f"spec_{TAG}.json"), "w"), ensure_ascii=False, indent=1)
    print(f"장면 {n}개")


if __name__ == "__main__":
    {"gen": gen, "spec": spec}[sys.argv[1]]()
