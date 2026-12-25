"""롱폼 B 목록 낭독 lf20 (12/25 17:30) 「식구끼리 자꾸 언성이 높아질 때 기억할 7가지 | 명상록」
계획 ed_longform_plan 12/25 행: 9·11권 · '가족과 덜 싸우고 자식 걱정을 내려놓는 7가지'(쇼츠 '가족 싸움' 1,081회 근거).
계획 제목은 쇼츠 ep29「가족과 덜 싸우는 4가지 방법」과 61% 비슷하고 '가족' 60일 묶음(ep29·ep60)에 걸림
→ '식구끼리 언성이 높아질 때' 각도로 바꿈(자식 걱정은 7번 항목·썸네일 t3 에).
인용 절은 전부 장부에서 안 쓴 절: 9.37 11.29 9.11 9.22 9.24 6.57 9.9 8.56 7.41. 주인공 권 9권(앞 편 lf19 는 7권).
황제(명일) 한 목소리. 첫 8줄 속도 0.95 + 쉼 0.6초, 그 뒤 0.86 + 1.3초. 명상록·황제 소개 없음.
12/24 점검 반영: lf19 첫 그림이 20.6초 유지 → 여는 두 줄과 1번 항목 첫 장면을 각각 두 장으로 나눔.
항목마다 생활 장면 하나: 아들과 언성 높인 전화 · 딸에게 해마다 같은 '결혼은 언제' · 아들에게 술 줄이라며 나는 매일 반주 ·
 삼십 년 뒤집어 벗은 양말 · 며느리가 사양한 김장 김치 · 에어컨 온도로 사흘 말 안 한 부부 · 부모님 집 정리로 연락 끊은 동생 · 회사 그만둔다는 마흔 아들.
실제 사례 — 기록된 일화 3개(앞 편들에 안 쓴 것):
 크산티페가 소리치다 물을 끼얹자 소크라테스 '천둥 뒤엔 비가 온다 하지 않았나', 알키비아데스에게 '도르래 소리처럼 익숙해졌다'(디오게네스 라에르티오스 2.36~37) + 명상록 11.28 가죽옷 일화,
 메가라의 에우클레이데스가 '복수 못 하면 죽겠다'는 형제에게 '너를 달래 다시 사랑하게 하지 못하면 내가 죽겠다'(플루타르코스 『형제 우애에 대하여』),
 아픈 딸을 차마 못 보고 집을 뛰쳐나간 아버지에게 에픽테토스가 '사랑이라면 곁에 남았어야 한다'(에픽테토스 『강의』 1.11).
황제(e)와 현대 장면(m)은 한 화면에 섞지 않는다.

저장소 루트에서:
  python3 scripts/side/ed_long/lf20.py gen    → scripts/side/gen/EDL261225-lf20{e,s,q}.json(그림·썸네일) + voices_req.json(tag lf20)
  python3 scripts/side/ed_long/lf20.py spec   → spec_lf20.json
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
TAG = "lf20"
PFX = "lf20"
DAY = "261225"
EMPV = "tc_62d66c2d1523be99355fda02"   # 명일(황제) — 한 목소리
TEMPO = 0.86
GAP = 1.3
OPEN_N, OPEN_TEMPO, OPEN_GAP = 8, 0.95, 0.6   # 12/13 점검: 첫 30초에 절반이 나감 → 첫 8줄은 빠르고 촘촘하게
RETAKE = {"d032": 2, "d039": 2, "d078": 2}   # 12/25 조각 검사: 소리 끌림 0.67~0.73초 → take 2·0.9
TITLE = "식구끼리 자꾸 언성이 높아질 때 기억할 7가지 | 명상록"
THESIS = "식구 싸움은 늘 같은 장면의 되풀이이니, 나부터 지키고 한 번 가르친 뒤엔 너그러이, 몰라서인지 먼저 묻고, 먼저 화해의 말을 건네며, 다 큰 자식의 몫은 자식에게 맡겨라"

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

M = "a Korean man about 63 with thinning grey hair, a grey cardigan over a checked shirt"
W = "a Korean woman about 61 with permed shoulder-length dark grey hair and a plum-coloured knit sweater"
SON = "a Korean man about 40 with short black hair in a plain dark sweater"
DAU = "a Korean woman about 35 with long dark hair tied back, in a cream blouse"

CARDS = {1: ("늘 같은 싸움이라면, 새로울 것이 없다", "What is there new in this?"),
         2: ("바라는 것은 내가 먼저 지켜라", "First learn to obey rules thyself"),
         3: ("한 번 가르치고, 안 되면 너그러이", "Indulgence is given to thee for this"),
         4: ("몰라서 그랬는지 먼저 물어라", "Whether he has acted ignorantly"),
         5: ("지나고 보면 아이들 다툼이다", "To little children the ball is a fine thing"),
         6: ("등 돌린 식구에게 먼저 손을 내밀어라", "Their nature is too strong for them"),
         7: ("다 큰 자식의 몫은 자식에게 맡겨라", "My unhappiness may not depend on another")}

# (장면, 종류, [줄...], 선택: (나눌 줄 위치, 두 번째 장면, 종류)) 종류: e=황제(grok+ref, 로마) / r=로마 / g=그리스 / n=자연 / m=현대 / c=번호 카드
# 줄 끝 [권.절] = 화면 위 출처 표기. 한 줄 = 녹음 한 줄.
G = [
 # ── 0초: 생활 장면 한 컷 + 얻는 것 한 줄 (빠르게, 그림 두 장)
 (f"{M} sitting alone on a small sofa in a dim apartment living room late at night, gripping his mobile phone in both hands after a call has just ended, his face flushed with anger and regret, a single warm floor lamp", "m", [
  "예순셋, 아들과 전화로 언성을 높이고 끊은 뒤, 한참을 휴대폰만 쥐고 앉아 있던 밤이 있으셨을 겁니다.",
  "식구끼리 자꾸 언성이 높아질 때, 덜 다투고 덜 상처 주는 일곱 가지를, 황제의 문장과 실제 있었던 일로 짚어 드리겠습니다."],
  (1, f"{M} standing alone on an apartment balcony at night looking out at the lit windows of the building opposite, his shoulders slumped, a regretful face, soft warm light from the room behind him", "m")),

 # ── 1. 늘 같은 싸움이라면, 새로울 것이 없다 [9.37] — 딸에게 해마다 같은 말
 ("c1", "c", ["첫 번째. 늘 같은 싸움이라면, 새로울 것이 없습니다."]),
 (f"{W} and {DAU} sitting across from each other at a small dining table in a bright apartment, the mother leaning forward and talking insistently while the daughter turns her face away with a tired, annoyed look, soft daylight", "m", [
  "예를 들어 서른다섯 딸이 집에 올 때마다, 어머니는 같은 말을 꺼냅니다. 너는 결혼 생각이 있기는 하니.",
  "딸은 또 그 얘기냐며 얼굴을 굳히고, 어머니는 걱정해서 하는 말인데 왜 화를 내느냐고 목소리를 높입니다."],
  (1, f"{DAU} putting on her coat at the front door of an apartment with a hurt, closed face, her mother standing behind her in the hallway with her arms crossed, soft warm light", "m")),
 (f"{W} sitting alone at the same dining table after her daughter has left, two cups of tea in front of her, one untouched, staring at it with a weary, sad face, warm afternoon light", "m", [
  "딸은 밥도 덜 먹고 일찍 일어서고, 어머니는 빈 찻잔 앞에서 한숨을 쉽니다.",
  "그런데 이 장면은 처음이 아닙니다. 작년 설에도, 지난 추석에도, 대사 하나 다르지 않았습니다."]),
 (f"{EMP} sitting on a stone bench in a quiet garden courtyard, holding a half-open scroll on his knee and looking up from it with a weary, knowing, slightly rueful face, soft late morning light", "e", [
  "황제는 이렇게 적었습니다.",
  "투덜거림과 원숭이 같은 짓은 이제 그만두어라. 무엇이 너를 어지럽히는가. 여기에 무슨 새로운 것이 있는가. 그 일의 모양인가, 들여다보라. 그 재료인가, 들여다보라. 그 밖에는 아무것도 없다. [9.37]",
  "늘 같은 말로 시작해서, 늘 같은 자리에서 터지는 싸움이라면, 그것은 사건이 아니라 이미 다 아는 장면입니다.",
  "다 아는 장면이라면, 끝도 미리 압니다. 그러니 그 대사를 내가 먼저 꺼내지 않으면 됩니다.",
  "딸이 결혼을 할지 말지는, 어머니가 해마다 묻는다고 바뀌지 않습니다. 바뀌는 것은, 딸이 집에 오는 횟수뿐입니다."],
  (2, "a quiet Roman garden courtyard with a plain stone bench, a small fountain basin and potted laurel in soft late morning light" + NOP, "r")),
 (f"{W} and {DAU} walking side by side in a bright park in autumn, the mother smiling and pointing at something ahead while the daughter laughs, soft golden light", "m", [
  "오늘 식구와 늘 부딪히던 그 말이 목까지 올라오면, 속으로 한 번 말해 보십시오. 아, 또 그 장면이구나.",
  "그리고 그 대사 대신 다른 말을 하나 건네십시오. 요즘 뭐가 제일 재미있니. 그 한마디에, 그날의 끝이 달라집니다."]),

 # ── 2. 바라는 것은 내가 먼저 지켜라 [11.29] — 술 줄이라는 아버지의 반주
 ("c2", "c", ["두 번째. 식구에게 바라는 것은, 내가 먼저 지키십시오."]),
 (f"{M} at a family dinner table pointing his finger and lecturing {SON}, who looks down at his plate with a stiff, resentful face, a bottle of soju and a small glass in front of the father, warm indoor light", "m", [
  "예를 들어 아버지가 아들에게 말합니다. 너는 술 좀 줄여라, 그러다 몸 상한다.",
  "아들이 대답합니다. 아버지는 매일 저녁 드시면서요.",
  "그 말에 아버지는 버릇없다고 소리를 높이고, 식탁은 그대로 얼어붙습니다."],
  (2, "a family dinner table left half-finished in a quiet Korean apartment, a small soju glass beside an empty rice bowl, chopsticks laid down, warm lamp light" + NOP, "m")),
 (f"{EMP} standing in a sunlit Roman schoolroom beside a young pupil who traces letters on a wax tablet, the emperor watching with a humble, thoughtful face, warm morning light", "e", [
  "황제는 이렇게 적었습니다.",
  "쓰기에서도 읽기에서도, 네가 먼저 규칙을 따르는 법을 배우기 전에는 남에게 규칙을 정해 줄 수 없다. 삶에서는 더욱 그렇다. [11.29]",
  "식구는 내 말보다 내 하루를 봅니다. 매일 보는 사이라서, 말과 하루가 다르면 금방 압니다.",
  "그래서 식구 사이의 잔소리는, 내가 이미 지키고 있는 것만 힘을 가집니다.",
  "지키지 못하는 말을 하면, 식구는 그 말보다 먼저, 말하는 사람을 믿지 않게 됩니다."],
  (2, "close-up of a wooden wax tablet with a bronze stylus resting on a plain stone table in a sunlit Roman room" + NOP, "r")),
 (f"{M} and {SON} walking together along a riverside path in the evening, both holding paper cups of warm tea, the father talking calmly and the son listening with a relaxed face, soft golden light", "m", [
  "오늘 식구에게 하고 싶은 잔소리가 있다면, 그것 하나를 내가 먼저 일주일만 해 보십시오.",
  "술을 줄이라고 하고 싶으면 내 잔을 먼저 줄이고, 휴대폰을 그만 보라고 하고 싶으면 내가 먼저 식탁에서 내려놓으십시오.",
  "일주일 뒤에는 말하지 않아도, 식구가 먼저 알아봅니다."]),

 # ── 3. 한 번 가르치고, 안 되면 너그러이 [9.11] — 삼십 년 뒤집어 벗은 양말
 ("c3", "c", ["세 번째. 한 번 가르쳐 보고, 그래도 안 되면 너그러이 넘기십시오."]),
 (f"{W} in a bright laundry corner of an apartment holding up a pair of inside-out grey socks with an exasperated, half-angry face, a laundry basket at her feet, soft daylight", "m", [
  "예를 들어 남편은 삼십 년째 양말을 뒤집어 벗어 놓습니다.",
  "아내는 그때마다 말합니다. 몇 번을 말해야 알아들어요. 남편은 그깟 양말 하나로 왜 그러느냐고 받아칩니다.",
  "양말 한 짝으로 시작한 말이, 어느새 지난 삼십 년의 서운함까지 끌고 나옵니다."],
  (2, f"{M} and {W} sitting at opposite ends of a living room sofa, both turned away from each other with stiff, sulking faces, the television on but neither watching, soft evening light", "m")),
 (f"{EMP} sitting at a wooden table in a sunlit villa room, patiently explaining something to a young servant with open, gentle hands and a kind, forbearing face, warm afternoon light", "e", [
  "황제는 이렇게 적었습니다.",
  "할 수 있거든, 잘못하는 사람을 가르쳐 바로잡아라. 그럴 수 없거든, 너그러움은 바로 이런 때를 위해 너에게 주어졌음을 기억하라. 신들조차 그런 사람들에게 너그럽다. 너에게도 그럴 힘이 있다. 누가 너를 막는가. [9.11]",
  "황제는 두 가지 길만 말했습니다. 가르치거나, 너그러이 넘기거나.",
  "같은 말을 삼십 년 되풀이하는 것은, 그 둘 중 어느 쪽도 아닙니다. 그것은 가르침도 아니고 너그러움도 아니고, 그냥 다툼입니다."]),
 (f"{W} folding laundry at a sunny window and laughing softly to herself as she turns a sock right side out, a light, amused face, bright soft morning light", "m", [
  "오늘 식구의 오래된 버릇 하나를 골라, 딱 한 번만 부드럽게 말해 보십시오. 이렇게 해 주면 내가 참 편하겠어요.",
  "그래도 안 바뀌면, 그 일은 내 몫으로 웃으며 가져오십시오. 양말 한 짝 뒤집는 데는 삼 초면 됩니다. 싸움은 사흘을 갑니다."]),

 # ── 4. 몰라서 그랬는지 먼저 물어라 [9.22] — 며느리가 사양한 김장 김치
 ("c4", "c", ["네 번째. 서운하면 따지기 전에, 몰라서 그랬는지 먼저 물으십시오."]),
 (f"{W} standing in her kitchen beside several large plastic containers of freshly made kimchi, holding her phone to her ear with a hurt, offended face, warm afternoon light", "m", [
  "예를 들어 며느리에게 김장 김치를 보내겠다고 했더니, 어머님 이번에는 괜찮아요, 하는 대답이 돌아옵니다.",
  "며칠을 허리 굽혀 담근 김치입니다. 우리 집 김치가 싫은가, 나를 멀리하려는 건가, 서운한 생각이 꼬리를 뭅니다.",
  "아들에게 전화해 한마디 하려다, 겨우 참습니다."],
  (2, f"{W} sitting at her kitchen table with her chin in her hand, staring at the kimchi containers with a sulking, wounded face, soft warm light", "m")),
 (f"{EMP} standing at a window in a stone villa, looking down thoughtfully at people in the courtyard below, his brow gently furrowed with a searching, understanding face, soft afternoon light", "e", [
  "황제는 이렇게 적었습니다.",
  "네 이웃의 마음을 서둘러 살펴라. 그가 모르고 그랬는지 알고 그랬는지 알기 위해, 또 그의 마음이 네 마음과 한 뿌리라는 것을 생각하기 위해. [9.22]",
  "서운함은 대개, 상대의 속을 내가 정해 버릴 때 생깁니다.",
  "알고 보니 며느리 집 냉장고는 작았고, 무엇보다 어머님 손목이 또 아프실까 봐, 올해는 사 먹겠다고 한 것이었습니다.",
  "황제의 말대로, 며느리의 마음도 내 마음과 한 뿌리였습니다. 나라도 시어머니 손목이 걱정됐을 것입니다."]),
 (f"{W} and her daughter-in-law about 36 sitting together at a kitchen table sharing a plate of sliced fruit, both smiling warmly, a small kimchi container between them, bright soft light", "m", [
  "오늘 식구에게 서운한 일이 생기면, 따지는 말 대신 묻는 말을 먼저 하십시오. 혹시 무슨 사정이 있었니.",
  "물어보면 열에 아홉은, 나를 미워해서가 아니라 나를 생각해서였거나, 그냥 몰라서였습니다."]),

 # ── 5. 지나고 보면 아이들 다툼이다 [9.24][6.57] — 에어컨 온도 · 소크라테스와 크산티페
 ("c5", "c", ["다섯 번째. 지나고 보면, 아이들 다툼입니다."]),
 (f"{M} and {W} in a bright summer living room, he reaching for the air conditioner remote with an irritated face while she holds it away from him with a stubborn, offended look, soft daylight", "m", [
  "예를 들어 여름밤, 남편은 덥다고 에어컨을 켜고, 아내는 춥다고 끕니다.",
  "리모컨을 몇 번 뺏고 뺏기다가, 결국 그날부터 사흘 동안, 한집에서 말을 하지 않습니다.",
  "사흘째 되는 날에는, 왜 싸웠는지보다 누가 먼저 말을 거느냐가 더 큰 문제가 됩니다."],
  (2, f"{M} and {W} eating breakfast in silence at opposite sides of a small kitchen table, avoiding each other's eyes with stiff, stubborn faces, soft morning light", "m")),
 ("an ancient Athenian philosopher about 65, short, bald with a broad snub nose and a bushy grey beard, in a worn plain cloak, standing calmly in the courtyard of a simple Greek house, his hair and beard dripping wet, smiling serenely, while an angry middle-aged woman in a plain chiton stands in the doorway holding an empty clay water jar, bright daylight", "g", [
  "소크라테스의 아내 크산티페는, 성미가 급하기로 이름난 사람이었습니다.",
  "디오게네스 라에르티오스의 『철학자 열전』에 따르면, 크산티페가 한참을 소리치다가 끝내 그에게 물을 끼얹은 날, 소크라테스는 이렇게 말했습니다. 크산티페가 천둥을 치면 비가 올 거라고, 내가 말하지 않았던가.",
  "알키비아데스가 그 잔소리를 어떻게 견디느냐고 묻자, 그는 우물 도르래 소리처럼 익숙해졌다고 답했습니다. 자네도 거위 우는 소리는 참고 살지 않는가.",
  "황제도 이 집안의 한 장면을 적어 두었습니다. 크산티페가 그의 겉옷을 들고 나가 버리자, 소크라테스가 짐승 가죽을 두르고 친구들 앞에 섰던 일을 생각해 보라고. [11.28]"],
  (2, "an ancient Greek stone well in a sunlit courtyard with a wooden pulley and rope and a clay water jar on its rim" + NOP, "g")),
 (f"{EMP} watching two small children squabbling over a leather ball in a sunlit villa courtyard, the emperor smiling gently with an amused, tender, wise face, warm afternoon light", "e", [
  "황제는 이렇게 적었습니다.",
  "어린아이들의 다툼과 장난, 모든 것이 그와 같다. [9.24]",
  "그리고 또 적었습니다. 황달 든 사람에게는 꿀도 쓰고, 어린아이들에게는 공 하나가 대단한 보물이다. 그런데 나는 왜 화를 내는가. [6.57]",
  "아이들은 공 하나로 울고불고 싸웁니다. 어른 눈에는 그 공이 하찮아 보입니다.",
  "지나고 나서 보면, 리모컨 하나로 사흘을 버틴 우리도, 그 아이들과 크게 다르지 않습니다."],
  (3, "a worn leather ball lying alone on the warm sunlit stones of a Roman villa courtyard beside a potted lemon tree" + NOP, "r")),
 (f"{M} handing {W} a light knitted shawl in a cool living room with a sheepish smile, she takes it and laughs, both faces softening, warm soft light", "m", [
  "오늘 식구와 냉전 중이라면, 누가 먼저냐를 따지지 말고, 그냥 먼저 말을 거십시오. 밥 먹었어요, 한마디면 됩니다.",
  "소크라테스처럼 웃어넘길 수 있다면, 그 싸움은 거기서 끝납니다."]),

 # ── 6. 등 돌린 식구에게 먼저 손을 내밀어라 [9.9] — 연락 끊은 동생 · 에우클레이데스
 ("c6", "c", ["여섯 번째. 등 돌린 식구에게, 먼저 손을 내미십시오."]),
 (f"{M} standing alone in an empty old Korean country house being cleared out, cardboard boxes and an old wooden cabinet around him, holding a framed family photo and looking at it with a bitter, sad face, soft dusty afternoon light", "m", [
  "예를 들어 부모님이 돌아가시고 시골집을 정리하다가, 동생과 크게 다툰 형이 있습니다.",
  "누가 더 모셨느니, 누가 더 가져갔느니, 끝내 험한 말이 오가고, 그 뒤로 삼 년째 연락이 없습니다.",
  "명절에 동생 이름이 휴대폰에 뜨지 않을 때마다, 화가 나기보다 가슴 한쪽이 서늘합니다."],
  (2, "an old Korean countryside house with a tiled roof and an empty courtyard in late autumn, a persimmon tree with a few orange fruits left, soft lonely light" + NOP, "m")),
 ("two ancient Greek brothers in plain himations standing face to face in a sunlit stone street of Megara, the younger one shouting angrily with a clenched fist, the older one about 50 with a short grey beard answering with an open hand and a calm, warm, pleading face, bright daylight", "g", [
  "플루타르코스의 『형제 우애에 대하여』에는, 메가라의 철학자 에우클레이데스의 이야기가 나옵니다.",
  "다툼 끝에 그의 형제가 소리쳤습니다. 너에게 갚아 주지 못하면, 내가 죽어도 좋다.",
  "에우클레이데스는 이렇게 답했습니다. 나는 너를 달래서, 네가 나를 예전처럼 사랑하게 만들지 못하면, 내가 죽어도 좋다."]),
 (f"{EMP} standing at the edge of a sunlit hillside watching a small stream flowing down to join a wider river below, his face reflective and warm, bright golden afternoon light", "e", [
  "황제는 이렇게 적었습니다.",
  "흙은 흙으로, 물은 물로 흘러 모인다. 이성을 가진 존재에게는 우정과 가족과 모임이 있다. 사람들이 이 결합을 피하려 해도 결국 거기에 붙들린다. 본성이 그들보다 강하기 때문이다. 다른 흙에 전혀 닿지 않는 흙을 찾는 것이, 사람에게서 완전히 떨어진 사람을 찾는 것보다 빠를 것이다. [9.9]",
  "삼 년을 등 돌려도, 동생은 여전히 같은 어머니의 아들입니다. 그 끈은 내가 놓는다고 끊어지지 않습니다.",
  "부모님이 남긴 것 가운데 가장 큰 것은, 집도 땅도 아니고, 서로라는 형제였습니다.",
  "끊어지지 않는 끈이라면, 먼저 당기는 사람이 지는 것이 아니라, 먼저 당기는 사람이 형입니다."],
  (2, "a small clear mountain stream flowing over smooth stones and joining a wider river in a green valley, bright golden afternoon light" + NOP, "n")),
 (f"{M} sitting on a bench outside a small countryside bus stop, holding his phone and typing a short message with a hesitant but hopeful face, soft warm evening light", "m", [
  "오늘 연락이 끊긴 식구가 있다면, 길게 쓰지 말고 한 줄만 보내십시오. 잘 지내니. 날이 춥다, 감기 조심해라.",
  "누가 옳았는지는 묻지 마십시오. 에우클레이데스처럼, 이기는 것보다 다시 가까워지는 것을 고르십시오."]),

 # ── 7. 다 큰 자식의 몫은 자식에게 맡겨라 [8.56][7.41] — 회사 그만둔다는 마흔 아들 · 에픽테토스와 아픈 딸의 아버지
 ("c7", "c", ["일곱 번째. 다 큰 자식의 몫은, 자식에게 맡기십시오."]),
 (f"{W} lying awake in bed at night beside her sleeping husband, holding her phone face down on her chest, staring at the ceiling with a deeply worried face, faint warm light from the hallway", "m", [
  "예를 들어 마흔 된 아들이 어느 날 전화로 말합니다. 어머니, 저 회사 그만두려고요.",
  "그날부터 어머니는 잠을 못 이룹니다. 무슨 말을 해야 말릴 수 있을까, 밤마다 휴대폰을 들었다 놓습니다.",
  "결국 전화를 걸어 다그치고, 아들은 저도 마흔이에요, 하고 전화를 끊습니다."],
  (2, f"{SON} standing alone by the window of a small apartment at night, holding his phone and looking out with a tense, frustrated face, soft city light", "m")),
 (f"{EMP} sitting by a {LAMP} at night in a quiet stone room, holding a small wooden toy horse in his hands and looking at it with a tender, worried, fatherly face, warm lamp light", "e", [
  "에픽테토스의 『강의』에는, 어린 딸이 몹시 아프자 차마 지켜보지 못하고 집을 뛰쳐나간 아버지가 나옵니다. 딸이 나았다는 소식을 듣고서야 돌아왔습니다.",
  "그는 그것이 자식을 너무 사랑해서라고 했습니다. 에픽테토스가 물었습니다. 그렇다면 어머니도, 유모도 모두 집을 나갔어야 하는가. 사랑이라면, 곁에 남아 할 일을 했어야 하지 않는가.",
  "걱정이 너무 크면, 사랑이 오히려 자식 곁을 떠나게 만듭니다. 다그치는 전화도, 어쩌면 그런 뛰쳐나감입니다."],
  (2, f"a {LAMP} burning on a plain wooden table in a quiet Roman room at night beside a small wooden toy horse" + NOP, "r")),
 (f"{EMP} standing at the doorway of a sunlit villa, watching a young man in a travelling cloak walk away down the road, his hand raised in a quiet blessing, his face loving and letting go, warm golden morning light", "e", [
  "황제는 이렇게 적었습니다.",
  "내 이웃의 뜻은, 그의 숨과 살이 그렇듯 내 뜻과는 따로 있다. 우리는 서로를 위해 태어났지만, 저마다의 마음은 제 몫이 있다. 그렇지 않으면 남의 잘못이 곧 나의 불행이 될 것인데, 신은 내 불행이 남에게 달려 있지 않도록 그렇게 하지 않았다. [8.56]",
  "그리고 옛 시인의 한 줄을 옮겨 적었습니다. 신들이 나와 내 아이들을 돌보지 않는다 해도, 거기에는 까닭이 있다. [7.41]",
  "자식의 길은 자식의 몫입니다. 내 걱정이 그 길을 대신 걸어 줄 수는 없습니다."],
  (2, "a sunlit ancient Roman country road lined with cypress trees leading away from a villa gate into green hills, warm golden morning light" + NOP, "n")),
 (f"{W} and {SON} sitting at a small neighbourhood restaurant table sharing a simple warm meal, the mother listening with a calm, trusting smile while the son talks openly, warm soft light", "m", [
  "오늘 자식 걱정에 잠이 안 오면, 말릴 말을 고르지 말고, 밥 한 끼를 청하십시오.",
  "그리고 그 자리에서는 묻기만 하십시오. 네 생각은 어떠니. 마지막에 한마디만 보태십시오. 엄마는 너를 믿는다.",
  "걱정은 자식을 붙잡지만, 믿음은 자식이 돌아올 자리를 만듭니다."]),

 # ── 정리
 (f"{EMP} standing in a sunlit villa courtyard in late afternoon beside a fig tree, looking toward the viewer with a warm, fatherly, composed face", "e", [
  "일곱 가지를 다시 짚어 보겠습니다.",
  "첫째, 늘 같은 싸움이라면 새로울 것이 없습니다. 둘째, 식구에게 바라는 것은 내가 먼저 지키십시오.",
  "셋째, 한 번 가르쳐 보고 안 되면 너그러이 넘기십시오. 넷째, 따지기 전에 몰라서 그랬는지 먼저 물으십시오.",
  "다섯째, 지나고 보면 아이들 다툼입니다. 여섯째, 등 돌린 식구에게 먼저 손을 내미십시오.",
  "그리고 일곱째, 다 큰 자식의 몫은 자식에게 맡기십시오."],
  (3, "a wide view of a peaceful Roman villa courtyard at golden hour with a fig tree, a stone well and a long wooden family table under a vine pergola" + NOP, "r")),
 # ── 맺음
 (f"{EMP} standing on a stone terrace at sunset with his red cloak around his shoulders, looking out over a valley dotted with small farmhouses with a calm, tender, steady face, golden light", "e", [
  "식구는 가장 가까워서, 가장 쉽게 언성이 높아지는 사이입니다.",
  "크산티페의 물벼락에도 웃었던 소크라테스처럼, 형제에게 먼저 화해를 청한 에우클레이데스처럼, 이기는 것보다 곁에 남는 것을 고르면 됩니다.",
  "일곱 가지를 다 하지 않으셔도 됩니다. 오늘은 하나만 골라 해 보십시오.",
  "식구 사이에 이긴 말은 남지 않습니다. 건넨 말만 남습니다."],
  (2, "a wide calm valley at sunset seen from a stone terrace, small farmhouses with thin smoke rising from their roofs and soft golden haze" + NOP, "n")),
 ("a Korean family of four, grey-haired parents in their sixties with their son about 40 and daughter about 35, laughing together around a warm dinner table with simple home-cooked food, warm golden indoor light", "m", [
  "오늘 저녁 식구에게, 따지는 말 대신 밥 먹었니, 한마디를 먼저 건네 보십시오."]),
]
ALT = {g: e[3] for g, e in enumerate(G, 1) if len(e) > 3}
G = [e[:3] for e in G]

# 썸네일 후보 9장 — 모두 황제(그 편 상황 속: 식구 다툼·자식 걱정). 머리말·꼬리말은 scripts/side/gen/EDL261213-thv.json 과 같고 가운데 상황 문장만 바꾼다.
# 지난 썸네일과 색·빛이 겹치지 않게: 라벤더 저녁·레몬 과수원·청록 바다·석류 주황·하얀 설산·포도 넝쿨·아몬드꽃·밤 등잔·푸른 수국.
THV_TAIL = (" Ancient Roman setting only: stone, wood, clay, bronze, wool. No modern objects, no modern furniture, no glass. Photorealistic cinematic film still, shallow depth of field. "
            "Composition for a horizontal 16:9 frame: the man is on the right side, his head and shoulders large, his face filling the right 40 percent of the frame with eyes in the upper third; "
            "the left 55 percent of the frame is a soft out-of-focus darker background with no objects and no people. Rich warm colours, crisp sharp detail on the skin and eyes, strong readable emotion on his face. No text, no letters, no logos.")
THV_TAIL_BRIGHT = THV_TAIL.replace("soft out-of-focus darker background", "soft out-of-focus bright sunlit background")
THUMBS = {
 f"{PFX}te_1": ("He sits at a long wooden family table in a courtyard at dusk, lips pressed tightly together, swallowing angry words he wanted to shout, eyes heavy with regret, looking toward the camera, "
                "soft lavender and violet evening sky behind him." + THV_TAIL),
 f"{PFX}te_2": ("He stands in a bright lemon orchard, looking toward the camera with a tired but forgiving, gently exasperated half-smile, as if he has just let a family quarrel go, "
                "vivid lemon yellow fruit and fresh green leaves in clear daylight." + THV_TAIL_BRIGHT),
 f"{PFX}te_3": ("He stands on a sunlit cliff above a turquoise sea, looking toward the camera with a weary, sighing face after a bitter family argument, eyes moist, "
                "intense turquoise water and white foam in bright daylight." + THV_TAIL_BRIGHT),
 f"{PFX}te_4": ("He stands beside a pomegranate tree heavy with split orange-red fruit, his jaw tight and eyes softening, holding back anger toward someone he loves, looking toward the camera, "
                "warm orange and deep green in late afternoon sun." + THV_TAIL_BRIGHT),
 f"{PFX}te_5": ("He stands in a cold bright winter landscape with snow-covered white mountains behind him, wrapped in his red cloak, looking toward the camera with a deeply worried fatherly face, thinking of his grown son far away, "
                "crisp white snow and pale blue sky." + THV_TAIL_BRIGHT),
 f"{PFX}te_6": ("He stands under a grapevine pergola heavy with purple grapes, looking toward the camera with a warm, reconciling, open face, one hand slightly raised as if reaching out to an estranged brother, "
                "deep purple grapes and bright green leaves in dappled sunlight." + THV_TAIL_BRIGHT),
 f"{PFX}te_7": ("He stands beneath blossoming pale pink almond trees in early spring, looking toward the camera with a tender, patient, loving face, as if listening to a grown child, "
                "soft pastel pink blossoms and fresh light." + THV_TAIL_BRIGHT),
 f"{PFX}te_8": (f"He sits alone at night beside a {LAMP}, his hands clasped, looking toward the camera with a sleepless, anxious, worried father's face, the warm flame lighting his face, "
                "deep blue night shadows and warm amber lamplight." + THV_TAIL),
 f"{PFX}te_9": ("He stands in a garden of bright blue hydrangeas, looking toward the camera with a calm, letting-go, quietly sad but peaceful face, "
                "vivid cornflower blue flowers and soft white daylight." + THV_TAIL_BRIGHT),
}
REDO = {   # 12/25 격자: 빈 식탁에 아이·가족 · 밀랍판이 현대 쟁반 · 며느리가 시어머니 또래 · 남편 대신 젊은 남자 · 등잔에 유리 갓
 "lf20s_08b": "an empty family dinner table after an argument in a quiet Korean apartment, half-eaten dishes, a small soju glass beside a rice bowl, two pairs of chopsticks laid down, chairs pushed back, warm lamp light. Empty scene with no people at all, no children",
 "lf20s_09b": "close-up of an ancient Roman wax writing tablet: two hinged wooden leaves filled with dark yellow beeswax with scratched lines, a pointed bronze stylus lying on it, on a rough stone table in morning sunlight. Empty scene with no people at all",
 "lf20s_18": f"{W} and her young daughter-in-law about 33 with long straight black hair and a light blue blouse, clearly much younger, sitting together at a kitchen table sharing a plate of sliced fruit, both smiling warmly, a small kimchi container between them, bright soft light",
 "lf20s_30": f"{W} lying awake in bed at night, her grey-haired husband about 64 asleep with his back to her, she holds her phone face down on her chest and stares at the ceiling with a deeply worried face, faint warm light from the hallway, no young people",
 "lf20s_31b": f"a {LAMP} burning on a plain wooden table in a quiet Roman room at night beside a small carved wooden toy horse, open flame only, no chimney, no glass. Empty scene with no people at all",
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
        json.dump({"requested": "2026-12-25T09:40", "note": "lf20 식구끼리 언성 높아질 때 7가지 · 황제 명일 첫 8줄 0.95 뒤 0.86", "tag": TAG, "keep": True,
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
         "id": f"edl_{TAG}", "voice_dir": f"social/side/voice_samples/{TAG}", "voice_files": vf, "subs": subs,
         "monologue_voices": [r["k"] for r in R_], "music": mus, "shots": shots, "cast_voices": []}
    json.dump(S, open(os.path.join(HERE, f"spec_{TAG}.json"), "w"), ensure_ascii=False, indent=1)
    print(f"장면 {n}개")


if __name__ == "__main__":
    {"gen": gen, "spec": spec}[sys.argv[1]]()
