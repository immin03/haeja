"""롱폼 B 목록 낭독 lf23 (12/31 목 18:00) 「수술·이사 앞두고 망설일 때 절대 하지 마세요 | 명상록」
계획 ed_longform_plan 12/31 행: 10권 · '수술·이사 같은 큰일을 앞두고 망설일 때 7가지'(쇼츠 큰일 앞 망설임 1,567회 근거).
12/28 대표 결정: 연속 두 편 같은 틀 금지(lf21 '7가지', lf22 '진짜 이유') → 금지형('하지 마세요'), 항목 6개(하지 말 것 + 대신 할 일).
인용 절은 전부 장부에서 안 쓴 절: 9.7 11.23 3.13 10.23 8.45 4.22 10.11 11.7 10.22. 주인공 권 10권(앞 편 lf22 는 8권).
황제(명일) 한 목소리. 첫 8줄 속도 0.95 + 쉼 0.6초, 그 뒤 0.86 + 1.3초. 명상록·황제 소개 없음.
첫 20초 그림 3장(줄마다 한 장) · 검은 띠 없음(spec bar 0) · 자막 1.55.
항목마다 생활 장면(예를 들어 수준, 이름 없음): 수술 일주일 앞 밤의 상상 · 경로당의 수술 실패담·이사 뒤 외로움 소문 · 오 분 진료실 ·
 삼십 년 산 아파트 문틀의 키 눈금 · 일 년째 미룬 무릎 수술 · 수술 뒤 지팡이·이사 뒤 낯선 동네.
실제 사례 — 기록된 일화 3개(앞 편들에 안 쓴 것):
 세네카 『도덕 서한』 13 — 우리를 겁주는 것이 짓누르는 것보다 많고, 현실보다 상상 속에서 더 자주 괴로워한다·때가 오기 전에 불행해지지 말라,
 갈레노스 『예후에 대하여』 11 — 황제의 밤 배앓이·열, 다른 의사들은 열병이라 했으나 맥을 짚고 체한 것이라 함, 황제가 '바로 그렇다' 하고 처방을 따름,
 수에토니우스 『황제 열전』 카이사르 31~32 — 루비콘 강가에서 망설임, '지금이라도 돌아설 수 있다, 다리를 건너면 …', '주사위는 던져졌다'.
황제(e)와 현대 장면(m)은 한 화면에 섞지 않는다.

저장소 루트에서:
  python3 scripts/side/ed_long/lf23.py gen    → scripts/side/gen/EDL261231-lf23{e,s,q}.json(그림·썸네일) + voices_req.json(tag lf23)
  python3 scripts/side/ed_long/lf23.py spec   → spec_lf23.json
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
TAG = "lf23"
PFX = "lf23"
DAY = "261231"
EMPV = "tc_62d66c2d1523be99355fda02"   # 명일(황제) — 한 목소리
TEMPO = 0.86
GAP = 1.3
OPEN_N, OPEN_TEMPO, OPEN_GAP = 8, 0.95, 0.6   # 12/13 점검: 첫 30초에 절반이 나감 → 첫 8줄은 빠르고 촘촘하게
RETAKE = {"d002": 2, "d003": 2}   # 12/31 첫 계산에서 1번 카드가 26.4초 → 여는 2·3번째 줄을 줄여 새로 녹음(속도는 여는 줄 그대로 0.95)
RETAKE_FILE = {}
SKIP = set()
VOICE_ONLY = {"d002", "d003"}   # 이번 녹음 요청만
TITLE = "수술·이사 앞두고 망설일 때 절대 하지 마세요 | 명상록"
THESIS = "큰일 앞의 망설임은 상상과 남의 소문과 묻지 못한 질문과 정하지 않은 날짜가 키우니, 상상은 지우고 질문은 적고 날짜를 정하고, 자리를 옮겨도 바뀐 삶도 내 몫으로 살면 된다"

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

M = "a Korean man about 64 with short neat grey hair, clean-shaven, in a navy cardigan"
WF = "a Korean woman about 62 with a short grey permed bob in a soft beige cardigan"
NB = "a Korean man about 68 with a bald head and a white moustache, in a brown padded vest"
SEN = ("an elderly ancient Roman philosopher about 65, bald on top with short white hair at the sides and a short white beard, a lean thoughtful face, "
       "in a plain off-white wool toga")
GAL = "a Greek physician about 45 with short dark curly hair and a short dark beard, an intelligent attentive face, in a plain white wool himation"
CAE = "a lean Roman general about 50 with a high forehead and short thinning dark hair, clean-shaven, in a bronze cuirass and a red general's cloak"

CARDS = {1: ("최악의 장면부터, 그리지 마세요", "Wipe out imagination"),
         2: ("남의 무서운 이야기를, 다 담아 오지 마세요", "Bugbears to frighten children"),
         3: ("묻지도 않고, 빈손으로 들어가지 마세요", "Have thy principles ready"),
         4: ("지금 사는 집만이, 내 자리라 여기지 마세요", "This piece of land is like any other"),
         5: ("하자와 말자 사이를, 끝없이 오가지 마세요", "Do not be whirled about"),
         6: ("큰일 뒤의 삶을, 끝이라 여기지 마세요", "How all things change")}

# (장면, 종류, [줄...], 선택: (나눌 줄 위치, 두 번째 장면, 종류)) 종류: e=황제(grok+ref, 로마) / r=로마 / g=그리스 / n=자연 / m=현대 / c=번호 카드
# 줄 끝 [권.절] = 화면 위 출처 표기. 한 줄 = 녹음 한 줄.
G = [
 # ── 0초: 생활 장면 + 얻는 것 — 12/28 대표: 첫 20초 그림 3~4장(줄마다 한 장)
 (f"{M} sitting on the edge of his bed at night in a quiet bedroom, holding a paper wall calendar with one date circled in red pen, staring at the circle with a tense, uneasy, hesitant face, a warm small bedside lamp", "m", [
  "예순넷, 무릎 수술 날짜를 받아 놓고, 달력에 친 동그라미만 몇 번이고 들여다보던 밤이 있으셨을 겁니다."]),
 (f"{M} standing alone by the window of a living room full of half-packed cardboard moving boxes in the late afternoon, looking out with a wistful, undecided face, warm golden light", "m", [
  "큰일을 앞두고 망설일 때, 절대 하지 말아야 할 여섯 가지와 대신 할 일을 짚어 드리겠습니다."]),
 (f"{M} and {WF} sitting at a small kitchen table at night with two cups of barley tea, she looking at him kindly, he rubbing his knee with a heavy, torn, thoughtful face, warm pendant light", "m", [
  "집을 내놓을지, 무릎에 칼을 댈지. 마음은 오늘도 하자와 말자 사이를 오갑니다."]),

 # ── 1. 최악의 장면부터 그리지 마세요 [9.7] — 수술 일주일 앞의 밤 · 세네카 서한 13
 ("c1", "c", ["첫 번째. 최악의 장면부터, 그리지 마세요."]),
 (f"{M} lying awake in bed in a dark bedroom at midnight, eyes open, staring at the ceiling with a frightened, restless face, soft moonlight through the curtain, {WF} asleep beside him", "m", [
  "예를 들어 수술을 일주일 앞둔 밤, 눈을 감으면 수술대와 차가운 불빛부터 떠오릅니다.",
  "마취에서 못 깨면 어쩌나, 다시는 못 걸으면 어쩌나. 아직 일어나지도 않은 일이, 머릿속에서는 벌써 몇 번이고 일어납니다.",
  "그러고는 아침에 일어나면, 수술을 받고 나온 사람처럼 온몸이 지쳐 있습니다."],
  (2, f"{M} sitting at the kitchen table in grey early morning light, rubbing his tired eyes with one hand, a cold cup of tea in front of him, exhausted and drained", "m")),
 (f"{EMP} standing at an open stone window of a Roman villa at dawn, breathing out slowly, his hand resting on the stone sill, looking out over misty hills with a calm, steady, clear face, soft pink morning light", "e", [
  "황제는 짧게 이렇게 적었습니다.",
  "상상을 지워라. 욕망을 누르고, 갈망을 꺼라. 그리고 마음의 중심을, 제 손에 두어라. [9.7]",
  "상상을 지우라는 것은, 아무 생각도 하지 말라는 말이 아닙니다. 일어나지 않은 장면을, 혼자 키우지 말라는 말입니다.",
  "따져 보는 생각은 준비를 돕습니다. 그러나 최악의 장면을 되풀이하는 상상은, 아무것도 준비시키지 못한 채 사람을 지치게만 합니다.",
  "밤마다 떠오르는 그 장면은 대개, 의사가 말해 준 장면이 아니라, 내가 지어낸 장면입니다."],
  (2, "an open arched stone window of a Roman villa at dawn looking over soft misty green hills, a clay cup resting on the stone sill, pink morning light" + NOP, "r")),
 (f"{SEN} sitting at a wooden table in a sunlit Roman house courtyard, writing a letter on a wax tablet with a stylus, pausing to look up with a gentle, knowing, reassuring face, bright daylight", "r", [
  "황제보다 한 세대 앞선 로마의 철학자 세네카는, 친구 루킬리우스에게 보낸 열세 번째 편지에 이렇게 썼습니다.",
  "우리를 겁주는 것은, 우리를 짓누르는 것보다 많다. 우리는 현실에서보다, 상상 속에서 더 자주 괴로워한다.",
  "그리고 이렇게 덧붙였습니다. 때가 오기도 전에, 미리 불행해지지 말라.",
  "이천 년 전 사람들도, 오지 않은 내일을 미리 앓았습니다."],
  (2, "a wax writing tablet, a bronze stylus and a sealed scroll on a wooden table in a sunlit Roman courtyard with a small fountain" + NOP, "r")),
 (f"{M} sitting at a kitchen table in bright morning light, folding a sheet of plain white paper in half and writing on it with a pen, a calm, focused, slightly relieved face, a cup of tea beside him", "m", [
  "오늘 밤 그 장면이 또 떠오르면, 종이 한 장을 반으로 접으십시오.",
  "왼쪽에는 이미 일어난 일을, 오른쪽에는 아직 머릿속에만 있는 일을 적어 보십시오.",
  "왼쪽은 대개 몇 줄 안 됩니다. 오른쪽에 적은 것들은, 오늘 밤 내가 짊어지지 않아도 되는 짐입니다.",
  "그리고 그 종이를 접어 서랍에 넣고, 불을 끄십시오. 오른쪽의 짐은, 오늘 밤만큼은 서랍이 들고 있게 두십시오."]),

 # ── 2. 남의 무서운 이야기를 다 담아 오지 마세요 [11.23] — 경로당의 실패담
 ("c2", "c", ["두 번째. 남의 무서운 이야기를, 다 담아 오지 마세요."]),
 (f"Korean men and women in their late sixties sitting on the floor of a cosy senior centre room, talking and shaking their heads, {M} among them listening with a worried face, warm light", "m", [
  "예를 들어 경로당에서 무릎 수술 얘기를 꺼내면, 다들 한마디씩 보탭니다.",
  "누구는 수술하고 더 아파서 고생했다더라. 누구는 이사 가서 말 붙일 사람 하나 없어, 몸까지 상했다더라.",
  "집에 돌아오는 길에는, 그 이야기들이 전부 내 이야기처럼 들립니다.",
  "수술은 아직 하지도 않았는데, 그날 밤에는 무릎이 더 쑤시는 것만 같습니다."],
  (2, f"{M} walking home alone along a quiet apartment complex path in the late afternoon, head lowered, hands behind his back, a heavy, brooding face, long warm shadows", "m")),
 (f"{EMP} standing in a sunlit Roman courtyard as a few servants whisper together by a column in the background, he looking toward them with a calm, gently amused, unshaken face, warm afternoon light", "e", [
  "황제는 소크라테스의 말을, 이렇게 옮겨 적었습니다.",
  "소크라테스는 뭇사람의 생각을, 라미아라고 불렀다. 아이들을 겁주는 도깨비라는 뜻이다. [11.23]",
  "라미아는, 그리스 사람들이 우는 아이를 달랠 때 꺼내던 옛이야기 속 괴물입니다. 무섭기는 해도, 실제로 본 사람은 없습니다.",
  "남에게서 들은 실패담도 그렇습니다. 그 사람의 무릎과 내 무릎은 다르고, 그 집 사정과 우리 집 사정도 다릅니다.",
  "남의 이야기는 조심하라는 신호로만 받으십시오. 내 앞날을 알려 주는 예언으로는, 받지 마십시오."],
  (3, "a quiet ancient Greek house at dusk, a small clay oil lamp glowing beside a child's empty wooden cot with a wool blanket, long soft shadows on the plaster wall" + NOP, "g")),
 (f"{M} and {NB} walking briskly along a riverside path on a sunny morning, the older man laughing and patting his own knee, {M} listening with a hopeful face", "m", [
  "오늘은, 이야기를 들을 사람을 바꿔 보십시오.",
  "같은 수술을 받고 잘 걷고 있는 이웃, 이사 갈 동네에 실제로 사는 사람에게, 직접 물어보십시오.",
  "도깨비 이야기는 소문 속에서 자라고, 직접 물어본 이야기 앞에서는 작아집니다.",
  "그리고 무서운 이야기를 들은 날은, 식구에게 옮기기 전에 한 번만 물어보십시오. 이게 정말 내 얘기가 맞나."]),

 # ── 3. 묻지도 않고 빈손으로 들어가지 마세요 [3.13] — 오 분 진료실 · 갈레노스
 ("c3", "c", ["세 번째. 묻지도 않고, 빈손으로 진료실에 들어가지 마세요."]),
 (f"{M} sitting stiffly on a stool in a bright Korean hospital consultation room facing a doctor in a white coat, a monitor turned away from the camera, {M} nodding with a blank, overwhelmed face", "m", [
  "예를 들어 몇 주를 기다려 들어간 진료실, 의사 선생님 앞에 앉은 시간은 오 분이 채 안 됩니다.",
  "고개만 끄덕이다 나와서, 엘리베이터 앞에서야 생각이 납니다. 수술하면 언제부터 걸을 수 있는지, 안 하면 어떻게 되는지, 하나도 못 물어봤습니다.",
  "묻지 못한 질문은, 그날 밤 그대로 잠 못 드는 생각이 됩니다."],
  (2, f"{M} standing alone in front of closed elevator doors in a bright hospital corridor, holding a paper envelope, looking back over his shoulder with a regretful, flustered face", "m")),
 (f"{EMP} standing in a sunlit Roman physician's room, looking down with a focused, approving face at polished bronze surgical instruments laid out neatly in a row on a clean wool cloth on a wooden table, warm morning light", "e", [
  "황제는 이렇게 적었습니다.",
  "의사가 갑자기 손을 써야 할 일에 대비해, 늘 도구와 칼을 곁에 두듯이, 너도 원칙을 늘 곁에 준비해 두어라. [3.13]",
  "의사는 그날 아침에야 도구를 찾지 않습니다. 미리 닦아서, 손 닿는 곳에 둡니다.",
  "큰일을 앞둔 사람에게 그 도구는, 미리 적어 둔 질문입니다.",
  "적어 둔 질문이 있는 사람은, 진료실에서 덜 떨립니다. 무엇을 물을지 아는 것만으로도, 마음의 절반은 준비된 셈입니다."],
  (2, "polished ancient Roman bronze surgical instruments, probes and small knives laid out in a neat row on a clean folded wool cloth on a wooden table, with small clay medicine jars, sunlit" + NOP, "r")),
 (f"{GAL} standing in a lamplit room of a Roman palace at night, holding a small clay medicine jar, speaking calmly with a confident, reassuring face, a small clay oil lamp glowing on a stone niche, warm amber light", "r", [
  "황제 곁에는, 갈레노스라는 그리스 의사가 있었습니다. 그가 직접 남긴 『예후에 대하여』라는 책에, 이런 일이 나옵니다.",
  "어느 밤 황제가 배앓이와 열로 누웠을 때, 다른 의사들은 큰 열병이 시작된다고 했습니다. 갈레노스는 맥을 짚어 보고, 열병이 아니라 체한 것이라고 말했습니다.",
  "황제는, 바로 그렇다, 내 느낌이 꼭 그렇다고 답하고는, 그의 처방을 따랐습니다. 그리고 갈레노스를, 의사 가운데 으뜸이라 불렀습니다.",
  "로마를 다스리던 사람도, 제 몸에 대해서는 묻고, 듣고, 믿을 사람을 골랐습니다."],
  (2, "a quiet lamplit bedchamber of a Roman palace at night, a wooden bed with wool blankets, a clay cup of wine and a small medicine jar on a stool, a small terracotta oil lamp glowing" + NOP, "r")),
 (f"{M} and {WF} sitting together at the living room table in the evening, he writing three short lines in a small paper notebook while she points at the page and adds something, both calm and engaged, warm lamp light", "m", [
  "진료 가기 전날 밤, 수첩에 질문 세 가지만 적어 가십시오.",
  "안 하면 어떻게 되는지, 하면 언제부터 걸을 수 있는지, 집에서는 무엇을 준비해야 하는지.",
  "진료실에서는 수첩을 펴고, 적은 대로 읽으십시오. 그 수첩이, 내 손에 쥔 도구입니다.",
  "혼자 묻기 어려우면, 식구 한 사람과 같이 들어가서, 같이 들으십시오."]),

 # ── 4. 지금 사는 집만이 내 자리라 여기지 마세요 [10.23][8.45] — 삼십 년 산 아파트 문틀의 눈금
 ("c4", "c", ["네 번째. 지금 사는 집만이, 내 자리라고 여기지 마세요."]),
 (f"{M} kneeling in a nearly empty old apartment room full of taped cardboard boxes, touching faded pencil height marks on a white wooden door frame with his fingertips, a moved, lingering, sad face, soft afternoon light", "m", [
  "예를 들어 삼십 년 산 아파트를 정리하고, 자식 사는 동네의 작은 집으로 옮기기로 한 분이 있습니다.",
  "짐을 싸다 보니, 방문 틀에 아이들 키를 연필로 그어 놓은 눈금이, 그대로 남아 있습니다.",
  "그 눈금 앞에서 손이 멈춥니다. 여기를 떠나면, 내 삶까지 여기 두고 가는 것만 같습니다."],
  (2, "close-up of faded pencil height marks with small dates scribbled beside them on an old white wooden door frame in an empty sunlit apartment room, blurred cardboard boxes behind" + NOP, "m")),
 (f"{EMP} standing on a grassy mountain slope beside a simple stone shepherd's hut, a few sheep grazing nearby, looking out over the wide valley with a peaceful, open, contented face, bright clear morning light", "e", [
  "황제는 이렇게 적었습니다.",
  "이 땅은 다른 어느 땅과도 같다는 것을, 늘 분명히 알아 두어라. 여기 있는 모든 것은, 산꼭대기에서도, 바닷가에서도, 네가 있고 싶은 어디에서도 같다. [10.23]",
  "그리고 또 적었습니다. 나를 데려다 어디에 던져 두든, 거기서도 나는 내 안의 신성한 부분을 평온하게 지키리라. 자리를 옮긴 것이, 내 마음이 불행해지고 움츠러들 만한 까닭이 되는가. [8.45]",
  "문틀의 눈금은 그 집에 남습니다. 그러나 그 아이들을 키운 손은, 나와 함께 갑니다.",
  "삶을 담고 있던 것은 벽이 아니라, 그 안에서 산 사람입니다."],
  (3, "a wide sunlit view of a simple stone shepherd's hut on a green mountain slope above a valley, a wooden fence and grazing sheep, clear morning sky" + NOP, "n")),
 (f"{M} and {WF} walking slowly arm in arm along a tree-lined path in a small sunny neighbourhood park in a new town, she pointing at a small bakery across the street, both smiling with curiosity, bright autumn light", "m", [
  "이사를 앞두고 있다면, 이삿날 전에 새 동네를 한 번 걸어 보십시오.",
  "산책할 길 하나, 단골 삼을 가게 하나, 앉아 쉴 벤치 하나를, 미리 찾아 두십시오.",
  "그리고 문틀의 눈금은, 사진으로 찍어 가십시오. 추억은 가지고 가고, 집은 두고 가면 됩니다.",
  "새 동네에서 맞는 첫 아침에는, 미리 찾아 둔 그 벤치에 앉아 따뜻한 차 한 잔을 드십시오. 그 아침이, 새 집의 첫 추억이 됩니다."]),

 # ── 5. 하자와 말자 사이를 끝없이 오가지 마세요 [4.22] — 일 년째 미룬 수술 · 루비콘
 ("c5", "c", ["다섯 번째. 하자와 말자 사이를, 끝없이 오가지 마세요."]),
 (f"{M} standing at the bottom of a steep concrete apartment stairway, one hand on the railing, looking up at the steps with a pained, frustrated face, holding his knee, daylight", "m", [
  "예를 들어 의사가 수술을 권한 지, 벌써 일 년이 지났습니다.",
  "봄에는 날이 풀리면 하자고 했고, 가을에는 손주 돌잔치나 끝나고 하자고 했습니다.",
  "그사이 계단 앞에서 멈춰 서는 날이 늘었고, 밤마다 같은 고민을 처음부터 다시 했습니다."],
  (2, f"{M} sitting alone on a sofa at night, staring at a paper wall calendar hanging on the wall, flipping a page back and forth with a weary, stuck face, warm lamp light", "m")),
 (f"{EMP} standing on a riverbank at early dawn beside a narrow wooden bridge, his hand gripping his cloak, looking across the misty river with a firm, resolved, steady face, cool silver light with a warm sunrise glow", "e", [
  "황제는 이렇게 적었습니다.",
  "이리저리 휘둘리지 말라. 모든 움직임에서 옳음을 살피고, 무엇이 떠오르든, 그것을 제대로 알아보는 힘을 지켜라. [4.22]",
  "휘둘린다는 것은, 같은 자리를 빙빙 도는 것입니다. 오늘은 하자, 내일은 말자. 그러다 한 해가 갑니다.",
  "따져 볼 것을 다 따져 보고, 들을 말을 다 들은 뒤에는, 그 판단을 붙잡고 서야 합니다."],
  (2, "a narrow wooden bridge over a calm misty river at early dawn, reeds along the bank, the first warm sunrise glow on the water" + NOP, "n")),
 (f"{CAE} sitting on a horse at the edge of a small shallow river at dawn, Roman soldiers waiting behind him, looking at the water with a hesitant, deeply thoughtful face, mist rising, soft early light", "r", [
  "수에토니우스의 『황제 열전』에는, 율리우스 카이사르가 루비콘이라는 작은 강 앞에서 멈춰 선 장면이 나옵니다.",
  "그는 강가에서 한참을 망설이다가, 곁의 사람들에게 말했습니다. 지금이라도 돌아설 수 있다. 그러나 저 작은 다리를 건너면, 모든 것이 칼로 정해진다.",
  "그러고는, 주사위는 던져졌다고 말하며 강을 건넜습니다.",
  "그가 건넌 길이 옳았는지는, 역사가 따질 일입니다. 다만 그 사람도 망설였고, 그 망설임을 강가에서 끝낼 줄 알았습니다."],
  (2, "a small shallow river at dawn with mist over the water, hoof prints in the wet mud of the bank leading into the stream, an ancient Roman road on the far side" + NOP, "r")),
 (f"{M} standing at a wall calendar in a bright kitchen in the morning, drawing one firm circle around a date with a pen, a decided, relieved small smile, {WF} beside him nodding, warm daylight", "m", [
  "망설임이 길어진다면, 결정할 날짜부터 정하십시오.",
  "이달 말까지는 묻고 따져 보고, 그날이 오면 정한다. 달력에, 그 날짜 하나만 동그라미 치십시오.",
  "정할 날이 정해지면, 그 전까지의 망설임은, 헛도는 고민이 아니라 준비가 됩니다.",
  "그리고 그날 정한 것은, 다음 날 아침에 다시 뒤집지 마십시오. 바꿀 까닭이 새로 생겼을 때만, 다시 들여다보십시오."]),

 # ── 6. 큰일 뒤의 삶을 끝이라 여기지 마세요 [10.11][11.7] — 수술 뒤 지팡이 · 이사 뒤 낯선 동네
 ("c6", "c", ["여섯 번째. 큰일 뒤의 삶을, 끝이라고 여기지 마세요."]),
 (f"{M} walking slowly down a bright hospital corridor with a walking cane, in a patient gown with a cardigan over it, a careful, tired, uncertain face, soft daylight from tall windows", "m", [
  "예를 들어 수술을 마치고, 지팡이를 짚고 복도를 천천히 걷는 날이 옵니다. 예전처럼 산에 다니기는 어려울 것 같습니다.",
  "이사를 마친 작은 집에서는, 창밖 풍경도 이웃 얼굴도 낯섭니다.",
  "몸도 집도 바뀌었는데, 나만 옛날 자리에 혼자 서 있는 것 같습니다.",
  "그러면 이런 생각이 듭니다. 이제 내 좋은 날은, 다 갔구나."],
  (1, f"{M} standing alone at the window of a small unfamiliar new apartment in the evening, unpacked boxes behind him, looking out at strange buildings with a lonely, lost face, soft dusk light", "m")),
 (f"{EMP} standing by a clear flowing stream in a Roman villa garden in autumn, watching golden leaves drift on the water and float away, his face serene, wise and accepting, warm late afternoon light", "e", [
  "황제는 이렇게 적었습니다.",
  "모든 것이 어떻게 서로 다른 것으로 바뀌어 가는지, 그것을 보는 눈을 길러라. 늘 살피고, 익혀라. 이보다 마음을 크게 만드는 것은 없다. [10.11]",
  "그리고 이렇게도 적었습니다. 지금 네가 놓인 이 처지만큼, 지혜를 닦기에 알맞은 삶의 자리는 따로 없다. 이것이 얼마나 분명한가. [11.7]",
  "바뀌는 것은 끊기는 것이 아니라, 다른 모양으로 이어지는 것입니다. 산 대신 공원 둘레길이 오고, 옛 이웃 대신 새 이웃이 옵니다.",
  "그리고 황제의 말대로, 바로 지금의 처지가, 새로 배우기에 가장 알맞은 자리입니다."],
  (3, "golden autumn leaves floating on a clear stream flowing through a sunlit Roman villa garden past a low stone wall" + NOP, "r")),
 (f"{M} sitting on a bench in a small sunny park in a new neighbourhood, a walking cane leaning beside him, chatting and laughing with {NB} who sits next to him, warm afternoon light", "m", [
  "큰일을 마친 뒤에는, 다시 할 수 있게 된 일을 하나씩 세어 보십시오.",
  "오늘은 복도 끝까지, 다음 주에는 아파트 한 바퀴. 새 동네에서는, 인사를 나눈 이웃 한 사람.",
  "줄어든 것 대신 새로 생긴 것을 세면, 큰일 뒤의 삶도, 다시 내 삶이 됩니다.",
  "그 목록은 수첩 맨 뒷장에 적어 두십시오. 다음에 또 큰일을 앞두었을 때, 나에게 가장 좋은 답장이 되어 줍니다."]),

 # ── 정리
 (f"{EMP} sitting on a stone bench in a quiet sunlit villa garden in the late afternoon, an open scroll resting on his knee, looking toward the viewer with a warm, patient, encouraging face", "e", [
  "여섯 가지를 다시 짚어 보겠습니다.",
  "첫째, 최악의 장면부터 그리지 마세요. 둘째, 남의 무서운 이야기를 다 담아 오지 마세요.",
  "셋째, 묻지도 않고 빈손으로 진료실에 들어가지 마세요. 넷째, 지금 사는 집만이 내 자리라고 여기지 마세요.",
  "다섯째, 하자와 말자 사이를 끝없이 오가지 마세요. 그리고 여섯째, 큰일 뒤의 삶을 끝이라고 여기지 마세요."],
  (2, "a wide view of a peaceful sunlit Roman villa garden at golden hour with a stone bench, a pomegranate tree and long soft shadows" + NOP, "r")),
 # ── 맺음
 (f"{EMP} standing in the doorway of a simple Roman stone house at dusk, a {LAMP} glowing on a niche beside him, looking out at the evening road with a calm, kind, settled face, warm light", "e", [
  "황제는 이런 말도 남겼습니다. 너는 여기 살며 이미 익숙해졌거나, 스스로 원해 떠나거나, 제 몫을 다 마치고 떠난다. 이 밖에는 아무것도 없다. 그러니, 기운을 내라. [10.22]",
  "머물든 떠나든, 오늘 내 자리에서 내 몫을 하면 됩니다. 그 밖의 것까지, 내가 다 짊어지지 않아도 됩니다.",
  "여섯 가지를 다 기억하지 않으셔도 됩니다. 오늘 밤은 하나만 기억하십시오. 상상은 지우고, 질문은 적어라.",
  "망설이는 것은, 약해서가 아닙니다. 그만큼 내 삶을 아끼기 때문입니다. 다만 그 망설임이, 내 하루를 통째로 가져가게 두지는 마십시오.",
  "그러면 달력의 그 동그라미가, 조금은 덜 무섭게 보일 것입니다."],
  (2, "the warm glowing doorway of a simple ancient Roman stone house at dusk opening onto a quiet country road, a small terracotta oil lamp on a niche, the sky deep blue" + NOP, "r")),
 (f"{M} and {WF} sitting close together on a sofa at home in warm evening light, she holding his hand on his knee, both smiling gently, peaceful and reassured", "m", [
  "큰일을 앞두고 계시다면, 오늘은 곁에 있는 사람에게 먼저 말해 보십시오. 나, 사실 좀 무서워. 그 한마디가, 큰일을 둘이서 드는 일로 바꿉니다."]),
]

ALT = {g: e[3] for g, e in enumerate(G, 1) if len(e) > 3}
G = [e[:3] for e in G]

# 썸네일 — 12/28 대표: t1 = 상황 속 황제 · t2 = 현대 인물(50~60대 실사 한 명) · t3 = 문구만. 밝기 상한 1.3.
# 황제 후보 4장: 지난 썸네일 색(lf22 청록 황혼·밀밭·황토 등잔·라일락 등)과 다르게 — 은빛 새벽 강둑·장밋빛 노을 막사·밤 진영 지도·복숭앗빛 아침 성문.
THV_TAIL = (" Ancient Roman setting only: stone, wood, clay, bronze, wool. No modern objects, no modern furniture, no glass. Photorealistic cinematic film still, shallow depth of field. "
            "Composition for a horizontal 16:9 frame: the man is on the right side, his head and shoulders large, his face filling the right 40 percent of the frame with eyes in the upper third; "
            "the left 55 percent of the frame is a soft out-of-focus darker background with no objects and no people. Rich warm colours, crisp sharp detail on the skin and eyes, strong readable emotion on his face. No text, no letters, no logos.")
THV_TAIL_BRIGHT = THV_TAIL.replace("soft out-of-focus darker background", "soft out-of-focus bright sunlit background")
THUMBS = {
 f"{PFX}te_1": ("He stands on a misty riverbank at early dawn before crossing, gripping his red cloak at his chest, looking toward the camera with a hesitant, anxious yet steady face, "
                "pale silver mist and the first soft gold of sunrise over the water behind him." + THV_TAIL),
 f"{PFX}te_2": ("He stands at the entrance of a leather army tent at sunset, taking a deep breath before going in, looking toward the camera with a tense, weighing, serious face, "
                "deep rose and copper sunset sky behind him." + THV_TAIL),
 f"{PFX}te_3": ("He sits at night in a military camp beside a " + LAMP + ", one hand on an unrolled blank parchment map, looking up toward the camera with a troubled, deciding, thoughtful face, "
                "warm amber lamplight and dark brown tent cloth behind him." + THV_TAIL),
 f"{PFX}te_4": ("He stands in the arch of a stone city gate in the morning, about to set out on a long road, looking back toward the camera with a calm, resolved, faintly hopeful smile, "
                "soft peach morning light behind him." + THV_TAIL_BRIGHT),
}
TM_TAIL = (" Photorealistic cinematic portrait photo, present-day Korea. Composition for a horizontal 16:9 frame: the man is on the right side, his head and shoulders large, "
           "his face filling the right 40 percent of the frame with eyes in the upper third; the left 55 percent of the frame is a soft out-of-focus dark background with no objects and no people. "
           "Crisp sharp detail on the skin and eyes, strong readable emotion. No text, no letters, no logos, no phone, no money.")
THUMBS_M = {   # t2 후보 — 현대 인물(황제와 한 화면에 섞지 않음)
 f"{PFX}tm_1": "A Korean man about 64 with short neatly combed grey hair, clean-shaven, in a navy knit cardigan, sitting alone on a hospital waiting room bench, looking toward the camera with an anxious, hesitant, heavy face, soft cool hospital light with a warm accent." + TM_TAIL,
 f"{PFX}tm_2": "A Korean man about 64 with short grey hair in a grey sweater, standing in an emptied apartment among taped moving boxes in the evening, looking back toward the camera with a wistful, undecided, lingering face, warm golden dusk light." + TM_TAIL,
 f"{PFX}tm_3": "A Korean woman about 62 with a short grey permed bob in a beige cardigan, sitting by a window at night with her hands clasped, looking toward the camera with a worried, torn, thoughtful face, soft warm lamp light." + TM_TAIL.replace("the man is", "the woman is").replace("his head", "her head").replace("his face", "her face"),
}
REDO = {   # 12/31 격자: 문틀 눈금이 안 보임(s_19b)
 "lf23s_19b": "close-up of the edge of an old white painted wooden door frame in an empty sunlit apartment room, with six short horizontal pencil lines drawn at different heights on the frame like a child's growth chart, tiny handwritten numbers beside each line, soft afternoon light. Empty scene with no people at all",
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
    return [r for r in out if r["k"] not in SKIP]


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
    T_ += [{"id": k, "kind": "image", "endpoint": "z-image/turbo", "raw_prompt": True, "body": {"prompt": v, "aspect_ratio": "16:9"}} for k, v in THUMBS_M.items()]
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
                      "tempo": (OPEN_TEMPO if r["n"] <= OPEN_N else 0.9) if rt else (OPEN_TEMPO if r["n"] <= OPEN_N else TEMPO), **({"take": RETAKE[r["k"]]} if rt else {})})
        json.dump({"requested": "2026-12-31T09:40", "note": "lf23 수술·이사 앞 망설임 금지형 6가지 · 황제 명일 첫 8줄 0.95 뒤 0.86", "tag": TAG, "keep": True,
                   "lang": "kor", "model": "ssfm-v30", "emotion": "tonedown", "tempo": 1.0, "voices": [v for v in V if v["name"] in VOICE_ONLY] if VOICE_ONLY else [v for v in V if not RETAKE or v["name"] in RETAKE]},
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
         "cap_scale": 1.55, "bar": 0, "corner_logo": "scripts/side/ed_long/corner_logo.png",
         "id": f"edl_{TAG}", "voice_dir": f"social/side/voice_samples/{TAG}", "voice_files": vf, "subs": subs,
         "monologue_voices": [r["k"] for r in R_], "music": mus, "shots": shots, "cast_voices": []}
    json.dump(S, open(os.path.join(HERE, f"spec_{TAG}.json"), "w"), ensure_ascii=False, indent=1)
    print(f"장면 {n}개")


if __name__ == "__main__":
    {"gen": gen, "spec": spec}[sys.argv[1]]()
