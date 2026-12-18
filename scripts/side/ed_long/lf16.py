"""롱폼 B 목록 낭독 lf16 (12/18 17:30) 「지난 일로 자꾸 자책할 때 내려놓는 7가지 | 명상록」
계획 ed_longform_plan 12/18 행: 8권 · '자꾸 떠오르는 후회를 끊는 7가지'(쇼츠 '후회' 1,539회 근거).
계획 제목은 쇼츠 ep65「자꾸 떠오르는 후회를 끊는 4가지 방법」(12/7)과 거의 같고 '후회' 큰 소재 60일 규칙에 걸림
→ 50~60대가 밤마다 하는 '자책' 각도로 바꿈('후회'는 썸네일 t2, 설명란, 태그에).
인용 절은 전부 장부에서 안 쓴 절: 8.29 8.17 8.10 8.2 8.42 12.16 6.27 5.31 8.51 8.44. 주인공 권 8권(앞 편 lf15 는 2권).
황제(명일) 한 목소리. 첫 8줄 속도 0.95 + 쉼 0.6초, 그 뒤 0.86 + 1.3초. 명상록·황제 소개 없음.
항목마다 생활 장면 하나: 새벽 세 시 되감기 · 연락 끊긴 동생과 돌아가신 어머니 · 운동회에 못 간 아버지 · 전화 사기 뒤 자책 · 자식 진로를 정해 준 어머니 · 해낸 일 장부 · 손주와 걷는 아침.
실제 사례 — 기록된 일화 2개(앞 편들에 안 쓴 것):
 아우구스투스 — 바루스의 패전 뒤 몇 달 수염·머리를 깎지 않고 머리를 문에 찧으며 '퀸틸리우스 바루스여, 내 군단을 돌려다오', 해마다 그날을 슬픔의 날로(수에토니우스 『아우구스투스』 23),
 마르쿠스 — 카시우스 반란 뒤 가담자들의 편지를 읽지 않고 태우게 함(『히스토리아 아우구스타』 마르쿠스 전 · 아비디우스 카시우스 전).
황제(e)와 현대 장면(m)은 한 화면에 섞지 않는다.

저장소 루트에서:
  python3 scripts/side/ed_long/lf16.py gen    → scripts/side/gen/EDL261218-lf16{e,s}.json(그림·썸네일) + voices_req.json(tag lf16)
  python3 scripts/side/ed_long/lf16.py spec   → spec_lf16.json
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
TAG = "lf16"
PFX = "lf16"
DAY = "261218"
EMPV = "tc_62d66c2d1523be99355fda02"   # 명일(황제) — 한 목소리
TEMPO = 0.86
GAP = 1.3
OPEN_N, OPEN_TEMPO, OPEN_GAP = 8, 0.95, 0.6   # 12/13 점검: 첫 30초에 절반이 나감 → 첫 8줄은 빠르고 촘촘하게
RETAKE = {"d014": 2, "d034": 2}   # 12/18 조각 검사: d014 소리 끌림 0.68초 · d034 중간 끌기 1.80초 → take 2 · 0.9
TITLE = "지난 일로 자꾸 자책할 때 내려놓는 7가지 | 명상록"
THESIS = "되감아도 끝은 바뀌지 않으니, 고칠 수 있는 일은 오늘 고치고 고칠 수 없는 일은 그때 아는 만큼 한 나를 용서해 내려놓아라"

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

M = "a Korean man about 64 with short thinning grey hair and a navy knit sweater over a collared shirt"
W = "a Korean woman about 62 with a short grey bob and a beige cardigan"

CARDS = {1: ("같은 장면을 다시 돌려 보지 마라", "Wipe out thy imaginations"),
         2: ("고칠 수 있는 것과 없는 것을 나눠라", "Correct it, or blame nobody"),
         3: ("후회는 다음 걸음에만 써라", "Shall I repent of it?"),
         4: ("남에게 안 할 모진 말을 나에게 하지 마라", "Give not thyself pain"),
         5: ("그때의 나는 그때 아는 만큼 했다", "They move toward what seems good"),
         6: ("잘한 일도 같이 세어 보라", "How much thou hast endured"),
         7: ("지난 일은 흘려보내고 지금을 붙잡아라", "A perpetual fountain")}

# (장면, 종류, [줄...], 선택: (나눌 줄 위치, 두 번째 장면, 종류)) 종류: e=황제(grok+ref, 로마) / r=로마 / n=자연 / m=현대 / c=번호 카드
# 줄 끝 [권.절] = 화면 위 출처 표기. 한 줄 = 녹음 한 줄.
G = [
 # ── 0초: 생활 장면 한 컷 + 얻는 것 한 줄 (빠르게)
 (f"{M} sitting up alone on the edge of a bed in a quiet bedroom before dawn, soft bluish light from the window on his face, staring at the floor with a tired, regretful, replaying look, his wife asleep behind him", "m", [
  "예순넷, 새벽 세 시에 눈이 떠져, 이십 년 전 그 결정을 또 처음부터 돌려 보신 적이 있으실 겁니다.",
  "그때 왜 그랬을까. 그 자책을 오늘 내려놓게 해 줄 일곱 가지를, 황제가 남긴 문장과 실제 있었던 일로 짚어 드리겠습니다."]),

 # ── 1. 같은 장면을 다시 돌려 보지 마라 [8.29] — 새벽 세 시 · 아우구스투스
 ("c1", "c", ["첫 번째. 같은 장면을, 다시 돌려 보지 마십시오."]),
 (f"{M} sitting alone at a kitchen table late at night with a cup of barley tea gone cold in front of him, an old closed shop-key ring on the table, rubbing his eyes with one hand, warm small lamp light", "m", [
  "예를 들어 그때 가게를 넘기지 말았어야 했는데, 그 집을 팔지 말았어야 했는데.",
  "장면은 늘 똑같습니다. 그날의 날씨, 그 사람의 말투, 내가 고개를 끄덕이던 순간까지 또렷합니다.",
  "그런데 아무리 여러 번 돌려 봐도, 끝은 한 번도 바뀐 적이 없습니다. 바뀌는 것은 오늘 밤의 내 잠뿐입니다.",
  "어떤 날은 그 장면 하나 때문에, 창밖이 밝아 올 때까지 눈을 붙이지 못합니다."],
  (2, "a single cup of cold barley tea on a wooden kitchen table at night beside an old brass key ring, a small warm lamp glowing" + NOP, "m")),
 ("an aging ancient Roman ruler about 70 with thin short grey hair, several weeks of untrimmed grey stubble and a plain dark wool toga, in a stone palace corridor, pressing his forehead and one fist against a heavy wooden door, eyes shut in anguish, warm lamplight", "r", [
  "로마의 첫 황제 아우구스투스도 그랬습니다. 게르마니아의 숲에서 세 개 군단을 잃었다는 소식을 들은 뒤였습니다.",
  "역사가 수에토니우스에 따르면, 그는 몇 달 동안 수염도 머리도 깎지 않았고, 이따금 머리를 문에 찧으며 외쳤습니다.",
  "퀸틸리우스 바루스여, 내 군단을 돌려다오.",
  "그리고 해마다 그날이 돌아오면, 슬픔에 잠겨 하루를 보냈다고 합니다. 세상을 다스린 사람도, 지난 장면 앞에서는 이렇게 무너졌습니다."],
  (2, "a misty old forest of tall dark trees with a dropped ancient Roman bronze eagle standard lying on mossy ground, cold grey morning light" + NOP, "r")),
 (f"{EMP} standing on a stone terrace at dawn with his eyes closed, one hand on his chest, taking a slow deep breath, a calm, collected face, soft pale gold light", "e", [
  "아우렐리우스 황제는 그런 순간에 쓸 말을, 스스로에게 이렇게 적어 두었습니다.",
  "네 상상을 지워라. 자주 스스로에게 말하라. 지금 이 영혼 안에 어떤 나쁜 것도, 어떤 동요도 들이지 않는 것은 내 힘 안에 있다. [8.29]",
  "되풀이해 돌려 보는 장면은 기억이 아니라 상상입니다. 그날 그대로가 아니라, 오늘의 후회가 덧칠한 장면이기 때문입니다.",
  "그 상영을 멈추는 손잡이는, 이미 내 손 안에 있다는 말입니다."],
  (2, "a quiet stone terrace of a Roman villa at dawn, a low stone wall and misty hills beyond, pale gold light" + NOP, "r")),
 (f"{M} standing at an open apartment window at dawn holding a cup of water, breathing in the cool morning air with a calmer, lighter face, soft first sunlight", "m", [
  "오늘부터 그 장면이 또 시작되면, 자리에서 일어나 물 한 잔을 드십시오.",
  "그리고 소리 내어 한 번 말하십시오. 그건 그때 일이고, 나는 지금 여기 있다. 몸을 움직이면, 머릿속 상영도 끊깁니다."]),

 # ── 2. 고칠 수 있는 것과 없는 것을 나눠라 [8.17] — 연락 끊긴 동생 · 돌아가신 어머니
 ("c2", "c", ["두 번째. 고칠 수 있는 것과 없는 것을, 나누십시오."]),
 (f"{W} sitting on a sofa in the afternoon holding her phone in both hands, her thumb hovering, hesitating to call, a conflicted, wistful face, soft window light", "m", [
  "예를 들어 십 년 전 부모님 집 문제로 크게 다툰 뒤, 연락을 끊은 동생이 있습니다.",
  "명절마다 생각은 납니다. 내가 그때 그 말만 안 했어도. 그런데 전화기를 들었다가, 다시 내려놓습니다.",
  "또 하나, 돌아가신 어머니께 끝내 하지 못한 말도 있습니다. 두 후회는 비슷해 보여도, 전혀 다른 후회입니다."],
  (2, f"{W} sitting quietly on a bench in a calm memorial park with a small bunch of white chrysanthemums on her lap, looking down gently, soft autumn light", "m")),
 (f"{EMP} at a plain wooden table in a sunlit stone room, sorting a pile of wooden wax tablets into two separate stacks with both hands, a clear, deliberate, practical face", "e", [
  "황제는 이 둘을 가르는 법을, 아주 짧게 적었습니다.",
  "그 일이 네 힘 안에 있다면, 왜 그렇게 하는가. 남의 힘 안에 있다면, 누구를 탓하는가. 아무도 탓하지 마라. [8.17]",
  "할 수 있다면 원인을 고쳐라. 그럴 수 없다면 그 일 자체를 고쳐라. 그것도 할 수 없다면, 탓해서 무슨 소용이 있는가.",
  "살아 있는 동생과의 일은, 아직 고칠 수 있는 쪽입니다. 돌아가신 어머니와의 일은, 이제 고칠 수 없는 쪽입니다.",
  "고칠 수 있는 일을 붙들고 한숨만 쉬는 것도, 고칠 수 없는 일을 붙들고 밤을 새우는 것도, 둘 다 힘만 빠지는 일입니다."],
  (3, "two neat stacks of wooden wax tablets on a sunlit plain wooden table in a Roman room, a bronze stylus lying between them" + NOP, "r")),
 (f"{W} talking on the phone by a bright window, smiling with relief, her other hand resting over her heart, eyes glistening, warm daylight", "m", [
  "오늘은 종이 한 장을 반으로 접어, 왼쪽에는 아직 고칠 수 있는 일을, 오른쪽에는 이제 고칠 수 없는 일을 적으십시오.",
  "망설이는 사이에 또 한 해가 가면, 고칠 수 있던 일도 고칠 수 없는 쪽으로 넘어갑니다.",
  "왼쪽 일은 문자 한 통이면 시작됩니다. 잘 지내니, 그 한마디면 됩니다.",
  "오른쪽 일은, 그 종이를 접어 서랍에 넣으십시오. 어머니께 못 한 말은, 이제 마음속으로 전하는 것까지가 내 몫입니다."]),

 # ── 3. 후회는 다음 걸음에만 써라 [8.10][8.2] — 운동회에 못 간 아버지
 ("c3", "c", ["세 번째. 후회는, 다음 걸음에만 쓰십시오."]),
 (f"{M} sitting alone in the back row of an empty school gymnasium among folding chairs, looking at a small stage hung with children's paper decorations, a quiet, remorseful face, afternoon light", "m", [
  "예를 들어 아이들 어릴 때, 일하느라 운동회 한 번, 학예회 한 번을 못 가 본 아버지가 있습니다.",
  "다 큰 자식이 지나가듯 말합니다. 아버지는 그때 늘 없었지. 그 한마디가, 몇 년째 가슴에 박혀 있습니다.",
  "미안하다고 말하려 해도, 그 시절은 이미 지나갔습니다. 그래서 더 아픕니다."]),
 (f"{EMP} walking slowly through a Roman military camp in the morning between rows of leather tents, looking ahead with a thoughtful, determined face", "e", [
  "황제는 후회가 무엇인지, 이렇게 적었습니다.",
  "후회란, 쓸모 있는 무언가를 소홀히 한 데 대해, 스스로를 꾸짖는 것이다. [8.10]",
  "그러니 후회는 쓸모 있는 것을 가리키는 손가락입니다. 그 손가락을 깨물고 있으라는 것이 아니라, 가리키는 쪽으로 걸어가라는 것입니다.",
  "그래서 그는 무슨 일을 하든 먼저 물었습니다. 이 일은 나에게 어떤가. 나는 이 일을 후회하게 될까. 조금 있으면 나는 죽고, 모든 것은 사라진다. [8.2]",
  "끝을 떠올린 사람은, 지난 일을 곱씹는 데가 아니라, 남은 시간을 쓰는 데 후회를 씁니다."],
  (2, "a wide view of a Roman legion camp at sunrise with rows of leather tents, a wooden palisade and thin smoke from cooking fires, soft golden light" + NOP, "r")),
 (f"{M} sitting in the front row of a bright small school recital hall, clapping and beaming at a little granddaughter in a costume on the stage, warm happy light", "m", [
  "자식의 운동회는 다시 오지 않지만, 손주의 학예회는 다음 달에 있습니다.",
  "오늘은 후회 하나 옆에, 다음에는, 으로 시작하는 문장을 한 줄 적으십시오.",
  "그 한 줄이 생기면, 후회는 등에 진 짐이 아니라, 앞길을 비추는 등불이 됩니다."]),

 # ── 4. 남에게 안 할 모진 말을 나에게 하지 마라 [8.42][12.16] — 전화 사기 뒤의 자책
 ("c4", "c", ["네 번째. 남에게 안 할 모진 말을, 나에게 하지 마십시오."]),
 (f"{W} sitting at a kitchen table in daylight with a crumpled paper slip in front of her and a phone lying face down, pressing her palm to her forehead, a self-blaming, ashamed face", "m", [
  "예를 들어 아들이라는 문자 한 통에 속아 돈을 보내고 난 뒤, 육십 평생 이런 바보가 없다고 스스로를 몰아세웁니다.",
  "친구가 똑같은 일을 당했다면, 그럴 수 있다, 네 잘못이 아니다, 하고 손을 잡아 주었을 사람이 말입니다.",
  "남에게는 그렇게 너그러운 사람이, 왜 나에게만은 이렇게 모질까요.",
  "그 뒤로는 밥을 먹다가도, 길을 걷다가도, 내가 그렇지 뭐, 하는 말이 저절로 튀어나옵니다."],
  (2, f"{W} standing alone at a window in the evening with her arms wrapped around herself, a heavy, downcast face, soft warm light" + "", "m")),
 (f"{EMP} sitting beside a small round stone fountain in a quiet courtyard in soft afternoon light, looking down at his own open palm with a gentle, forgiving, slightly sad face", "e", [
  "황제는 자기 자신에게 이렇게 적었습니다.",
  "내가 나 자신에게 고통을 주는 것은 마땅하지 않다. 나는 일부러 남에게 고통을 준 적도 없으니까. [8.42]",
  "잘못한 사람을 두고는 이런 말도 남겼습니다. 그가 이미 스스로를 꾸짖고 있지 않은지 내가 어찌 아는가. 그렇다면 그것은 제 얼굴을 할퀴는 것과 같다. [12.16]",
  "자책은 반성이 아닙니다. 이미 아픈 얼굴을, 한 번 더 할퀴는 일입니다."],
  (2, "a small round stone fountain in a quiet Roman courtyard with clear water spilling softly, ivy on the old wall, warm afternoon light" + NOP, "r")),
 (f"{W} sitting on a park bench by a small stream in warm afternoon light, eyes closed, one hand resting gently on her own shoulder as if comforting herself, a soft, peaceful face", "m", [
  "오늘 나를 몰아세우는 말이 나오면, 그 말을 가장 아끼는 친구에게 한다고 생각해 보십시오. 차마 그렇게는 못 하실 겁니다.",
  "그러면 친구에게 해 줄 말로 바꿔서, 나에게 해 주십시오. 그럴 수 있었다. 이제 됐다.",
  "잘못을 알았으면, 반성은 그걸로 충분합니다. 벌은, 그만 주셔도 됩니다."]),

 # ── 5. 그때의 나는 그때 아는 만큼 했다 [6.27] — 자식 진로를 정해 준 어머니
 ("c5", "c", ["다섯 번째. 그때의 나는, 그때 아는 만큼 했습니다."]),
 (f"{W} and her grown daughter about 34 sitting at a dining table in the evening, the daughter looking away tiredly, the mother looking at her with a pained, unspoken face, warm pendant light", "m", [
  "예를 들어 딸의 진로를 엄마가 정해 준 집이 있습니다. 그림 그리고 싶다던 아이에게, 안정된 직장이 최고라며 다른 길을 고르게 했습니다.",
  "서른이 넘은 딸이 어느 날 말합니다. 엄마, 나는 그때 정말 그림이 하고 싶었어.",
  "그 말을 들은 뒤로, 내가 아이 인생을 망쳤나, 그 생각이 머리를 떠나지 않습니다.",
  "그러나 그 시절 그 엄마는, 남편 회사가 하루아침에 문을 닫는 것을 겪은 사람이었습니다. 딸만은 흔들리지 않기를 바랐습니다."]),
 (f"{EMP} standing by an open stone window at dusk beside a {LAMP}, looking out with a thoughtful, understanding, compassionate face, violet and gold evening sky", "e", [
  "황제는 남의 잘못을 볼 때, 이렇게 생각하자고 적었습니다.",
  "사람들은 자기에게 맞고 이롭다고 여기는 것을 향해 움직인다. [6.27]",
  "그 사람도 나쁜 줄 알고 한 것이 아니라, 좋은 줄 알고 했다는 말입니다. 이 너그러움을, 왜 지난날의 나에게는 주지 않습니까.",
  "지금의 나는, 그때의 내가 몰랐던 결말을 알고 있습니다. 결말을 아는 사람이, 결말을 몰랐던 사람을 재판하는 것은 공정하지 않습니다."],
  (2, f"a {LAMP}, glowing on a stone windowsill at dusk, a violet and gold sky beyond" + NOP, "r")),
 (f"{W} and her grown daughter about 34 sitting side by side on a sofa looking at a small sketchbook together, the daughter smiling, the mother laughing with moist eyes, warm afternoon light", "m", [
  "오늘은 그때의 나에게, 짧은 한 줄을 써 보십시오. 그때 너는 아는 만큼 했다.",
  "그리고 미안한 사람이 아직 곁에 있다면, 변명 말고 한 문장만 건네십시오. 그때는 그게 맞는 줄 알았어, 미안하다.",
  "그 한 문장이, 이십 년 동안 닫혀 있던 문을 여는 일이 많습니다."]),

 # ── 6. 잘한 일도 같이 세어 보라 [5.31] — 해낸 일 장부
 ("c6", "c", ["여섯 번째. 잘한 일도, 같이 세어 보십시오."]),
 (f"{M} and his wife about 62 sitting at a dining table at night turning the pages of an old family photo album together, the husband touching a photo with a quiet, moved face, warm lamp light", "m", [
  "예를 들어 후회를 세라고 하면, 십 년 전 일까지 줄줄이 기억이 납니다.",
  "그런데 잘한 일을 물으면, 글쎄요, 한 게 있나요, 하고 말끝을 흐립니다.",
  "식구들 먹여 살린 삼십 년, 아이 둘 공부시킨 일, 부모님 마지막 병간호를 끝까지 한 일은, 마음의 장부에 한 줄도 적혀 있지 않습니다."],
  (2, "an old family photo album lying open on a wooden table under warm lamp light, faded photographs of a young family at a beach" + NOP, "m")),
 (f"{EMP} sitting on a stone bench in a sunlit garden in the morning, an unrolled scroll on his knees, looking up from it with a faint, grateful smile as if remembering many people", "e", [
  "황제는 스스로에게 이렇게 물었습니다.",
  "네가 지금까지 얼마나 많은 일을 겪어 왔는지, 얼마나 많은 일을 견뎌 낼 수 있었는지 떠올려라. [5.31]",
  "그리고 덧붙였습니다. 네가 얼마나 많은 아름다운 것을 보아 왔는지도 떠올려라.",
  "후회만 적힌 장부는, 반쪽짜리 장부입니다. 견뎌 낸 일과 보아 온 아름다운 것까지 적어야, 그것이 내 인생의 진짜 장부입니다.",
  "전쟁과 전염병과 배신을 다 겪은 황제가, 스스로에게 내 준 숙제가 바로 이것이었습니다."],
  (2, "a sunlit Roman garden in the morning with a stone bench, rosemary bushes and an old fig tree, dew sparkling" + NOP, "r")),
 (f"{M} sitting at a small desk by a morning window writing in a plain notebook with a pencil, a calm, slightly proud half-smile, a cup of tea beside him, bright soft light", "m", [
  "오늘 밤 공책에, 내가 해낸 일을 세 가지만 적으십시오. 아주 작은 일이어도 괜찮습니다.",
  "후회 하나가 떠오를 때마다, 해낸 일 하나를 그 옆에 같이 적으십시오. 기울어 있던 저울이, 조금씩 바로 섭니다."]),

 # ── 7. 지난 일은 흘려보내고 지금을 붙잡아라 [8.51][8.44] — 읽지 않고 태운 편지
 ("c7", "c", ["일곱 번째. 지난 일은 흘려보내고, 지금을 붙잡으십시오."]),
 (f"{EMP} standing beside a bronze brazier in a stone hall in daylight, dropping a tied bundle of sealed papyrus letters into the flames without opening them, a calm, firm, unburdened face", "e", [
  "황제 자신에게도 이런 일이 있었습니다. 동방을 맡겼던 장군 카시우스가 반란을 일으켰다가, 석 달 만에 무너진 뒤였습니다.",
  "반란에 가담한 사람들의 편지 꾸러미가 황제 앞에 놓였습니다. 누가 무슨 말을 했는지, 다 알 수 있는 편지였습니다.",
  "그런데 황제는 그 편지를 읽지 않고, 불에 태우게 했다고 전해집니다. 지난 일을 뒤적여서, 새 원한을 만들지 않겠다는 뜻이었습니다.",
  "누구를 미워할지 가려낼 수 있는 편지를, 그는 끝내 펼치지 않았습니다. 지난 일 앞에서, 읽지 않을 자유를 고른 것입니다."],
  (2, "close-up of a tied bundle of sealed papyrus letters curling in the flames of a bronze brazier, warm orange firelight" + NOP, "r")),
 (f"{EMP} kneeling beside a clear spring bubbling up between mossy stones in a sunlit forest glade, cupping fresh water in one hand, a serene, renewed face, morning light", "e", [
  "그리고 그는 맑은 샘 하나를 떠올렸습니다.",
  "누가 맑은 샘에 흙이나 오물을 던져 넣어도, 샘은 곧 그것을 흩어 씻어 내고, 조금도 더럽혀지지 않는다. [8.51]",
  "샘이 맑은 것은 흙이 한 번도 안 들어와서가 아닙니다. 새 물이 쉬지 않고 솟아나기 때문입니다.",
  "그래서 황제는 또 적었습니다. 지금 이 시간을, 네 것으로 붙잡아라. [8.44]"],
  (2, "a clear spring bubbling up between mossy stones in a sunlit forest glade, sparkling clean water flowing away" + NOP, "n")),
 (f"{M} walking hand in hand with a small grandson along a sunny riverside path in the morning, both laughing, golden light on the water", "m", [
  "지난 일은 흙이고, 오늘 하는 일은 새 물입니다. 손주와 걷는 한 시간, 아내와 마주 앉은 저녁 한 끼가, 샘을 다시 맑게 합니다.",
  "샘물은 어제의 물로 흐르지 않습니다. 오늘 솟은 물로 흐릅니다.",
  "오늘은 지난 일을 떠올린 횟수 대신, 지금 하는 일에 마음을 다 둔 순간을, 하나만 세어 보십시오."]),

 # ── 정리
 (f"{EMP} standing in a sunlit villa courtyard in late afternoon beside a stone water basin, looking toward the viewer with a composed, kindly face", "e", [
  "일곱 가지를 다시 짚어 보겠습니다.",
  "첫째, 같은 장면을 다시 돌려 보지 마십시오. 둘째, 고칠 수 있는 것과 없는 것을 나누십시오.",
  "셋째, 후회는 다음 걸음에만 쓰십시오. 넷째, 남에게 안 할 모진 말을, 나에게 하지 마십시오.",
  "다섯째, 그때의 나는 그때 아는 만큼 했습니다. 여섯째, 잘한 일도 같이 세어 보십시오.",
  "그리고 일곱째, 지난 일은 흘려보내고, 지금을 붙잡으십시오."],
  (3, "a wide view of a peaceful Roman villa courtyard at golden hour with a round stone water basin, gravel paths and laurel hedges" + NOP, "r")),
 # ── 맺음
 (f"{EMP} standing on a hillside at sunset with his red cloak around his shoulders, looking out over a wide valley with a calm, warm, released face, golden light", "e", [
  "후회가 남는다는 것은, 그만큼 잘 살고 싶었다는 뜻입니다.",
  "후회 없는 인생은 없습니다. 다만 후회에 끌려다니는 인생과, 후회를 길잡이로 쓰는 인생이 있을 뿐입니다.",
  "다만 그 마음이, 남은 날까지 지난 장면에 묶여 있지 않게 하십시오.",
  "지난 장면은 바꿀 수 없어도, 그 장면을 몇 번 돌려 볼지는, 오늘의 내가 정합니다."],
  (2, "a wide calm river valley at sunset with a slow shining river and soft golden haze" + NOP, "n")),
 (f"{M} lying peacefully in bed in the early morning with a relaxed, rested face as soft sunlight comes through a curtain, his wife opening the curtain with a smile", "m", [
  "새벽 세 시의 그 장면 대신, 오늘 해낸 일 하나를 떠올리며, 하루를 닫으시기 바랍니다."]),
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
 f"{PFX}te_1": ("He holds a tied bundle of sealed papyrus letters above the flames of a bronze brazier at night and looks back over his shoulder toward the camera with heavy, regretful, pained eyes, "
                "strong warm orange firelight on his face." + THV_TAIL),
 f"{PFX}te_2": ("He stands on a misty riverbank at cool blue dawn looking down at the slowly flowing water with glistening eyes and a sorrowful, haunted expression, lips pressed together, "
                "pale blue morning mist and soft silver light on his face, bright and airy." + THV_TAIL_BRIGHT),
 f"{PFX}te_3": ("He sits on a stone bench in a brilliant white marble courtyard at noon and turns toward the camera with a warm, kind, reassuring half-smile, one open palm raised gently toward the viewer, "
                "clear blue sky, high-key sunlight." + THV_TAIL_BRIGHT),
 f"{PFX}te_4": (f"He sits alone inside a leather army tent at night beside a {LAMP}, his eyes shut tight and jaw clenched, his face tight with remorse, "
                "the tiny warm flame lighting one side of his face." + THV_TAIL),
 # 12/18 thumbs 검사: te_1·te_4(어두운 주황)가 lf14_t1·lf15_t1 과 색감이 같아 초록·은청 두 장을 더 만든다
 f"{PFX}te_5": ("He kneels beside a clear spring in a lush green sunlit forest, water dripping from his cupped hand, and looks up toward the camera with glistening remorseful eyes that are just beginning to soften, "
                "vivid fresh green leaves and dappled golden sunlight, emerald and gold colours." + THV_TAIL_BRIGHT),
 f"{PFX}te_6": ("He stands in a moonlit stone courtyard at night holding a bundle of sealed papyrus letters against his chest, looking at the camera with a heavy, regretful, searching face, "
                "cold silver-blue moonlight on his face, deep blue night sky." + THV_TAIL),
}
REDO = {   # 12/18 격자: 등잔에 유리병·뚜껑 · 딸이 엄마와 같은 나이로 보임 · 부부 장면에 다른 사람 하나 더
 "lf16s_21b": f"a {LAMP}, alone on a rough stone windowsill at dusk, the open terracotta saucer clearly visible with a single tiny flame at its spout, a violet and gold sky beyond" + NOP,
 "lf16s_20": f"{W} sitting at a dining table in the evening across from her daughter, a young Korean woman of about 32 with long straight black hair and a youthful face in a white blouse, the daughter looking away tiredly, the mother looking at her with a pained, unspoken face, warm pendant light, exactly two people",
 "lf16s_22": f"{W} sitting on a sofa beside her daughter, a young Korean woman of about 32 with long straight black hair and a youthful face, looking at a small sketchbook of watercolour drawings together, the daughter smiling, the mother laughing with moist eyes, warm afternoon light, exactly two people",
 "lf16s_24": f"{M} and his wife, a Korean woman about 62 with short permed grey hair, only the two of them, sitting side by side at a dining table at night turning the pages of an old family photo album, the husband touching a photo with a quiet, moved face, warm lamp light, exactly two people",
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
        json.dump(J, open(os.path.join(gd, f"EDL{DAY}-lf16{sys.argv[3] if len(sys.argv) > 3 else 'r'}.json"), "w"), ensure_ascii=False, indent=1)
        print(f"다시 만들 그림 {len(J)}장"); return
    if len(sys.argv) <= 2 or sys.argv[2] == "img":
        json.dump(E_, open(os.path.join(gd, f"EDL{DAY}-lf16e.json"), "w"), ensure_ascii=False, indent=1)
        json.dump(S_ + T_, open(os.path.join(gd, f"EDL{DAY}-lf16s.json"), "w"), ensure_ascii=False, indent=1)
    if len(sys.argv) <= 2 or sys.argv[2] == "voice":
        V = []
        for r in R_:
            rt = r["k"] in RETAKE
            V.append({"name": r["k"], "id": EMPV, "line": r["text"], "emotion": "tonedown",
                      "tempo": 0.9 if rt else (OPEN_TEMPO if r["n"] <= OPEN_N else TEMPO), **({"take": RETAKE[r["k"]]} if rt else {})})
        json.dump({"requested": "2026-12-18T10:00", "note": "lf16 지난 일로 자책할 때 7가지 · 황제 명일 첫 8줄 0.95 뒤 0.86", "tag": TAG, "keep": True,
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
         "id": "edl_lf16", "voice_dir": f"social/side/voice_samples/{TAG}", "voice_files": vf, "subs": subs,
         "monologue_voices": [r["k"] for r in R_], "music": mus, "shots": shots, "cast_voices": []}
    json.dump(S, open(os.path.join(HERE, "spec_lf16.json"), "w"), ensure_ascii=False, indent=1)
    print(f"장면 {n}개")


if __name__ == "__main__":
    {"gen": gen, "spec": spec}[sys.argv[1]]()
