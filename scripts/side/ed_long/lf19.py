"""롱폼 B 목록 낭독 lf19 (12/23 17:30) 「나를 깔보는 사람 앞에서 품위를 지키는 7가지 | 명상록」
계획 ed_longform_plan 12/23 행: 7권 · '나를 무시하는 사람 앞에서 품위를 지키는 7가지'(쇼츠 '무시하는 사람' 1,186회 근거).
계획 제목은 쇼츠 ep19「나를 무시하는 사람을 이기는 5가지 방법」과 62% 비슷하고 '무례·무시·뒷말' 60일 묶음에 걸림
→ '깔보는 사람 앞의 품위' 각도로 바꿈('무시당할 때'는 설명란·태그·썸네일 t3 에).
인용 절은 전부 장부에서 안 쓴 절: 7.14 4.11 7.37 7.61 7.66 9.27 7.26 7.36 6.20 7.68 5.3. 주인공 권 7권(앞 편 lf18 은 4권).
황제(명일) 한 목소리. 첫 8줄 속도 0.95 + 쉼 0.6초, 그 뒤 0.86 + 1.3초. 명상록·황제 소개 없음.
항목마다 생활 장면 하나: 휴대폰 매장 직원의 말 끊기 · 명절 식탁 사위의 농담 · 주차장 젊은 운전자의 고함 · 주민 회의의 '가만 계세요' ·
 은퇴 뒤 경비 일과 반말 · 십 년 전 손윗동서의 한마디 · 퇴직 뒤 결혼식장의 건성 인사.
실제 사례 — 기록된 일화 3개(앞 편들에 안 쓴 것):
 아비디우스 카시우스가 마르쿠스를 '철학이나 하는 늙은 여자'라 비웃음, 베루스가 편지로 경계를 권하자 마르쿠스는 짐작만으로 벌하지 않겠다고 답함(『히스토리아 아우구스타』 아비디우스 카시우스 전 1~2),
 페리클레스가 광장에서 하루 종일 욕한 사람을 밤에 하인 횃불로 집까지 바래다줌(플루타르코스 『페리클레스 전』 5),
 소 카토가 목욕탕에서 맞고 사과를 받자 '맞은 기억이 없다', 세네카 '용서보다 모르는 척을 더 낫게 여겼다'(세네카 『화에 대하여』 2.32).
황제(e)와 현대 장면(m)은 한 화면에 섞지 않는다.

저장소 루트에서:
  python3 scripts/side/ed_long/lf19.py gen    → scripts/side/gen/EDL261223-lf19{e,s,q}.json(그림·썸네일) + voices_req.json(tag lf19)
  python3 scripts/side/ed_long/lf19.py spec   → spec_lf19.json
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
TAG = "lf19"
PFX = "lf19"
DAY = "261223"
EMPV = "tc_62d66c2d1523be99355fda02"   # 명일(황제) — 한 목소리
TEMPO = 0.86
GAP = 1.3
OPEN_N, OPEN_TEMPO, OPEN_GAP = 8, 0.95, 0.6   # 12/13 점검: 첫 30초에 절반이 나감 → 첫 8줄은 빠르고 촘촘하게
RETAKE = {"d034": 2}   # 12/23 조각 검사: 소리 끌림 0.64초 → take 2·0.9
TITLE = "나를 깔보는 사람 앞에서 품위를 지키는 7가지 | 명상록"
THESIS = "깔보는 말은 그 사람의 생각일 뿐이니 받아 들지도 맞받아치지도 말고, 마음을 먼저 가다듬어 그 속을 측은히 본 뒤 조용히 비켜서서 내 걸음으로 가라"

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

M = "a Korean man about 64 with short grey hair, rimless glasses and a navy quilted jacket over a grey sweater"
W = "a Korean woman about 62 with a short grey bob and a beige knit cardigan"

CARDS = {1: ("깔보는 말은 그 사람의 생각일 뿐", "Unless I think it an evil, I am not injured"),
         2: ("얼굴보다 마음을 먼저 가다듬어라", "Let the mind compose itself"),
         3: ("같은 말로 맞받아치지 마라", "Not to feel towards them as they feel"),
         4: ("깔보는 사람의 속을 들여다보라", "Approach their poor souls"),
         5: ("바르게 살다 받는 무시는 부끄럽지 않다", "It is royal to do good and to be abused"),
         6: ("깔본 말을 오래 들고 다니지 마라", "Quietly get out of the way"),
         7: ("누가 뭐라 해도 내 걸음으로 가라", "Even if all the world cry out")}

# (장면, 종류, [줄...], 선택: (나눌 줄 위치, 두 번째 장면, 종류)) 종류: e=황제(grok+ref, 로마) / r=로마 / g=그리스 / n=자연 / m=현대 / c=번호 카드
# 줄 끝 [권.절] = 화면 위 출처 표기. 한 줄 = 녹음 한 줄.
G = [
 # ── 0초: 생활 장면 한 컷 + 얻는 것 한 줄 (빠르게)
 (f"{M} standing at the counter of a bright mobile phone shop holding out his phone, while a young male clerk in his twenties has already turned away toward another customer, the older man's face embarrassed, hurt and flushed, soft indoor light", "m", [
  "예순넷, 휴대폰 매장에서 젊은 직원이 어르신은 이거 어려우실 거예요, 하며 말을 끊던 날이 있으셨을 겁니다.",
  "나를 깔보는 사람 앞에서, 화내지도 작아지지도 않고 품위를 지키는 일곱 가지를, 황제의 문장과 실제 있었던 일로 짚어 드리겠습니다."]),

 # ── 1. 깔보는 말은 그 사람의 생각일 뿐 [7.14][4.11] — 휴대폰 매장
 ("c1", "c", ["첫 번째. 깔보는 말은, 그 사람의 생각일 뿐입니다."]),
 (f"{M} sitting alone at his kitchen table in the evening with his phone lying face down in front of him, staring at nothing with a hurt, brooding face, warm lamp light", "m", [
  "그 직원은 내 질문이 끝나기도 전에, 옆의 젊은 손님에게 고개를 돌렸습니다.",
  "집에 와서도 그 말투가 귀에 남습니다. 내가 정말 그렇게 뒤처진 사람인가.",
  "그런데 그 직원이 한 일은, 말 한마디를 한 것뿐입니다.",
  "나를 작게 만든 것은 그 한마디보다, 그 말을 집까지 들고 와 곱씹은 내 생각이었습니다."],
  (2, "close-up of a mobile phone lying face down on a wooden kitchen table at night beside a cup of barley tea gone cold, warm lamp light" + NOP, "m")),
 (f"{EMP} standing under a stone archway while a light rain falls on the courtyard beyond, the drops striking the stones but not him, watching calmly with a composed, untroubled face, soft silver daylight", "e", [
  "황제는 이렇게 적었습니다.",
  "밖에서 무엇이 떨어지든, 그것을 느끼는 부분에 떨어지게 두라. 느낀 부분은 원하면 불평할 것이다. 그러나 나는 일어난 일을 나쁜 것이라 생각하지 않는 한, 해를 입지 않는다. 그리고 그렇게 생각하지 않는 것은, 내 힘에 달려 있다. [7.14]",
  "그리고 또 적었습니다. 너에게 잘못하는 사람이 가진 생각을, 또 그가 너에게 심어 주고 싶은 생각을 갖지 마라. 있는 그대로 보라. [4.11]",
  "깔보는 사람은, 내가 작은 사람이라고 믿어 주기를 바랍니다. 그 생각을 받아 들지 않으면, 그 말은 그 사람 입에서 끝납니다."],
  (2, "rain falling on the worn stones of an empty Roman courtyard seen from under a stone archway, small puddles catching soft silver light" + NOP, "r")),
 (f"{M} back at the phone shop counter speaking calmly and clearly to an attentive young clerk who is now listening, the older man upright and composed, soft bright light", "m", [
  "오늘 그런 말을 들으면, 속으로 한 번 말해 보십시오. 저건 저 사람 생각이다. 내 사실이 아니다.",
  "그리고 필요한 것은 다시 물으십시오. 천천히 설명해 주세요. 그 말은 부끄러운 말이 아니라, 손님으로서 당연한 부탁입니다.",
  "그리고 그 직원이 다음에 친절하게 설명해 주면, 고맙다고 말해 주십시오. 깔보는 말은 받지 않되, 사람까지 미워할 필요는 없습니다."]),

 # ── 2. 얼굴보다 마음을 먼저 가다듬어라 [7.37][7.61] — 명절 식탁의 사위
 ("c2", "c", ["두 번째. 얼굴보다, 마음을 먼저 가다듬으십시오."]),
 (f"{W} sitting at a crowded family holiday dinner table with dishes of Korean food, forcing a stiff smile while her face is flushed red, gripping her chopsticks tightly, her son-in-law in his thirties laughing beside her, warm indoor light", "m", [
  "예를 들어 명절 식탁에서, 사위가 웃으며 말합니다. 장모님은 이런 거 잘 모르시잖아요.",
  "다들 따라 웃는데, 얼굴이 화끈 달아오릅니다. 애써 웃어 보지만, 젓가락 끝이 떨립니다.",
  "웃는 얼굴을 만들어도, 마음은 이미 그 말에 끌려가 있습니다.",
  "그날 밤 혼자 설거지를 하며, 그때 왜 아무 말도 못 했을까, 하고 몇 번이고 되씹습니다."],
  (2, f"{W} alone at the kitchen sink late at night washing dishes, her hands paused in the water, staring at the dark window with a hurt, brooding face, warm dim light", "m")),
 (f"{EMP} sitting very upright on a stone bench in a quiet colonnade, his hands resting still on his knees, eyes half closed, breathing slowly with a settled, dignified face, soft warm morning light", "e", [
  "황제는 이렇게 적었습니다.",
  "얼굴은 마음이 시키는 대로 고분고분 표정을 고치는데, 정작 마음은 스스로를 다스리지 못한다면, 그것은 부끄러운 일이다. [7.37]",
  "그리고 또 적었습니다. 몸은 반듯해야 하고, 움직임에도 자세에도 흐트러짐이 없어야 한다. 마음이 얼굴에 지혜와 단정함을 드러내듯, 온몸에도 그것이 드러나야 한다. 다만 꾸밈없이. [7.61]",
  "품위는 억지로 짓는 미소가 아닙니다. 가라앉은 마음이, 몸으로 배어 나오는 것입니다."],
  (2, "a quiet sunlit Roman colonnade in the morning with a plain stone bench and long soft shadows between the columns" + NOP, "r")),
 (f"{W} at the same holiday table sitting up straight with her shoulders relaxed, setting down her chopsticks gently and speaking with a calm, kind, composed face, warm light", "m", [
  "오늘 그런 말을 들으면, 대답하기 전에 허리를 한 번 펴고, 천천히 숨을 한 번 내쉬십시오.",
  "가볍게 들리는 말이면 가볍게 넘기고, 무겁게 남는 말이면 나중에 둘이 있을 때 조용히 말하십시오.",
  "식탁에서 목소리를 높이는 사람보다, 숨 한 번 고르고 말하는 사람이 그 자리의 어른입니다."],
  (1, f"{W} and her son-in-law in his thirties standing together in a quiet kitchen, she speaks to him gently and he listens with a respectful, slightly sheepish face, soft warm light", "m")),

 # ── 3. 같은 말로 맞받아치지 마라 [7.66] — 주차장 고함 · 아비디우스 카시우스
 ("c3", "c", ["세 번째. 깔보는 말에, 같은 말로 맞받아치지 마십시오."]),
 (f"{M} standing beside his parked silver sedan in an apartment underground parking lot, his fists clenched and jaw tight, glaring angrily toward a car window off-frame, harsh fluorescent light softened, warm tones", "m", [
  "예를 들어 아파트 주차장에서, 젊은 운전자가 창문을 내리고 소리칩니다. 나이 드셨으면 운전을 그만하시든가요.",
  "순간 피가 거꾸로 솟습니다. 너는 부모도 없느냐, 하는 말이 목까지 차오릅니다.",
  "그런데 그 말을 내뱉는 순간, 주차장에는 소리 지르는 사람이 둘이 됩니다."],
  (2, "a dark car with its driver window rolled down in a quiet apartment underground parking lot, rows of parked cars and painted pillars, soft warm light" + NOP, "m")),
 (f"{EMP} sitting in a leather army tent reading a small unrolled letter by a {LAMP}, his face calm and steady with a faint, patient frown, soft warm evening light", "e", [
  "황제 자신도, 뒤에서 깔보는 말을 들었습니다.",
  "『히스토리아 아우구스타』에는, 동방의 군대를 맡은 장군 아비디우스 카시우스가 황제를 두고, 철학이나 하는 늙은 여자라고 비웃었다는 기록이 전합니다.",
  "공동 황제 루키우스 베루스가 그 말을 편지로 전하며 그를 경계하라고 하자, 마르쿠스는 아무도 고발하지 않은 사람을 짐작만으로 벌하지는 않겠다고 답했습니다.",
  "그리고 그는 스스로에게 이렇게 적어 두었습니다. 사람답지 못한 자들이 사람들에게 품는 마음을, 너는 그들에게 품지 않도록 조심하라. [7.66]",
  "깔보는 말을 깔보는 말로 갚으면, 이긴 것이 아니라 그 사람과 같은 자리로 내려간 것입니다."],
  (2, "a Roman general's leather army tent at dusk on a dry eastern plain, a bronze standard planted outside, warm last light" + NOP, "r")),
 (f"{M} in the parking lot standing with his hands relaxed at his sides, eyes closed for a moment, taking a slow breath with a cooling, composed face, warm soft light", "m", [
  "오늘 맞받아치고 싶은 말이 목까지 올라오면, 입을 다물고 속으로 셋을 세십시오.",
  "셋을 세고도 할 말이 남았다면, 높이지 말고 낮춰서 하십시오. 차는 바로 대겠습니다. 다만 말씀은 가려 주십시오."]),

 # ── 4. 깔보는 사람의 속을 들여다보라 [9.27][7.26] — 주민 회의
 ("c4", "c", ["네 번째. 깔보는 사람의, 속을 들여다보십시오."]),
 (f"{M} sitting in a row of folding chairs at an apartment residents' meeting in a community hall, lowering his raised hand with a humiliated face while a well-dressed man in his fifties smirks dismissively from the front, soft indoor light", "m", [
  "예를 들어 아파트 주민 회의에서 의견을 냈더니, 한 사람이 피식 웃으며 말합니다. 그런 건 아는 사람들이 알아서 할 테니, 가만 계세요.",
  "그날 밤 내내, 내가 배운 게 짧아서 저런 소리를 듣나, 하고 자꾸 나를 탓합니다.",
  "그런데 그 사람이 왜 그렇게 말했는지는, 한 번도 생각해 보지 않았습니다.",
  "알고 보니 그 사람은 회의 때마다 누군가를 눌러야, 제 말이 선다고 믿는 사람이었습니다."],
  (2, f"{M} lying awake in bed at night with his hands folded on his chest, staring at the ceiling with a troubled, self-blaming face, faint bluish light from the curtain", "m")),
 (f"{EMP} standing at the edge of a busy Roman forum, quietly observing a loud, boastful man in a rich toga gesturing at the crowd in the distance, the emperor's face thoughtful and gently pitying, bright afternoon light", "e", [
  "황제는 이렇게 적었습니다.",
  "누가 너를 탓하거나 미워하거나, 너에 대해 해로운 말을 하거든, 그들의 가엾은 영혼에게 다가가 속을 들여다보고, 그들이 어떤 사람인지 보라. 그러면 그들이 너를 어떻게 생각하든, 애태울 까닭이 없음을 알게 될 것이다. [9.27]",
  "그리고 또 적었습니다. 누가 너에게 잘못하거든, 곧바로 그가 무엇을 좋고 나쁘다고 여겨 그랬는지 생각하라. 그것이 보이면 너는 그를 가엾게 여길 것이고, 놀라지도 화내지도 않을 것이다. [7.26]",
  "남을 깔봐야 자기가 서는 사람은, 대개 자기 자리가 불안한 사람입니다. 그 불안이 보이면, 화보다 측은함이 먼저 듭니다."],
  (2, "a busy sunlit ancient Roman forum with temples, columns and crowds of citizens in tunics and togas in the distance, bright afternoon light", "r")),
 (f"{M} walking out of the community hall into the bright daylight with an easy, lighter expression and a small, knowing smile, warm sunlight", "m", [
  "오늘 깔보는 말을 들으면, 이렇게 물어보십시오. 저 사람은 무엇이 대단하다고 믿기에, 이런 말을 할까.",
  "답이 보이면, 그 말은 나에 대한 평가가 아니라, 그 사람에 대한 설명이 됩니다."]),

 # ── 5. 바르게 살다 받는 무시는 부끄럽지 않다 [7.36] — 은퇴 뒤 경비 일 · 페리클레스의 횃불
 ("c5", "c", ["다섯 번째. 바르게 살다 받는 무시는, 부끄러운 것이 아닙니다."]),
 (f"{M} wearing a grey apartment security guard uniform and cap, bowing politely in greeting at the entrance of an apartment building while a young resident in a padded coat walks past without looking at him, early morning light", "m", [
  "예를 들어 은퇴하고 아파트 경비 일을 시작한 분이 있습니다.",
  "어떤 입주민은 인사를 받아 주지 않고, 어떤 입주민은 반말로 심부름을 시킵니다.",
  "수십 년 회사에서 부장 소리를 듣던 사람이, 하루아침에 아저씨가 됩니다."],
  (1, f"{M} in a grey apartment security guard uniform sweeping fallen yellow ginkgo leaves alone in front of an apartment building at dawn, a quiet, patient face, soft early light", "m")),
 ("an ancient Athenian statesman about 55 with a short grey beard and a plain white himation, walking steadily and silently through a busy sunlit agora with a calm face, while a scruffy man follows close behind him shouting and jabbing a finger, bright afternoon light", "g", [
  "아테네의 지도자 페리클레스에게도, 그런 날이 있었습니다.",
  "플루타르코스의 『페리클레스 전』에 따르면, 어떤 사람이 광장에서 하루 종일 그를 따라다니며 욕을 퍼부었습니다. 페리클레스는 대꾸 없이, 하던 일을 끝까지 마쳤습니다.",
  "저녁에 집으로 돌아가는 길에도, 그 사람은 문 앞까지 따라오며 욕을 그치지 않았습니다.",
  "날이 이미 어두워지자, 페리클레스는 하인에게 횃불을 들려, 그 사람을 집까지 바래다주게 했습니다.",
  "하루 종일 욕을 먹은 사람이, 끝까지 욕으로 갚지 않았습니다. 대신 그 사람의 어두운 길을 밝혀 주었습니다."],
  (3, "an ancient Greek servant in a simple tunic holding up a burning wooden torch, leading the way down a dark stone-paved street of ancient Athens at night, warm torchlight on the walls", "g")),
 (f"{EMP} walking alone along a sunlit stone road outside Rome in a plain cloak, his head held level, a calm, unbowed, quietly proud face, bright golden daylight", "e", [
  "황제는 안티스테네스의 말을, 이렇게 옮겨 적었습니다.",
  "좋은 일을 하고 욕을 먹는 것은, 왕다운 일이다. [7.36]",
  "황제는 로마에서 가장 높은 자리에 있었지만, 그 자리에서도 욕을 먹는 일은 피할 수 없었습니다. 그래서 그는 욕을 피하는 법이 아니라, 욕 앞에서 제 일을 계속하는 법을 적어 두었습니다.",
  "정직하게 일하는 사람을 깔보는 것은, 깔보는 사람의 크기를 보여 줄 뿐입니다. 횃불을 들려 보낸 사람이 작아졌습니까, 욕을 퍼부은 사람이 작아졌습니까."],
  (2, "a long straight ancient Roman road paved with stones and lined with tall cypress trees in bright sunshine, stretching into the distance" + NOP, "n")),
 (f"{M} in his grey security guard uniform handing a parcel to a young woman resident with a polite, upright, dignified face, she bows back slightly, soft morning light", "m", [
  "오늘 누가 반말로 하대하거든, 반말로 받지 말고, 더 또박또박 존댓말로 답하십시오.",
  "높은 사람은 목소리를 높이는 사람이 아니라, 말을 높이는 사람입니다."]),

 # ── 6. 깔본 말을 오래 들고 다니지 마라 [6.20] — 십 년 전 손윗동서 · 목욕탕의 카토
 ("c6", "c", ["여섯 번째. 깔본 말을, 오래 들고 다니지 마십시오."]),
 (f"{W} standing alone in her kitchen holding a bundle of holiday groceries, staring into space with a bitter, wounded expression, as if replaying an old memory, warm afternoon light", "m", [
  "예를 들어 십 년 전 시댁 모임에서, 손윗동서가 지나가듯 던진 말이 있습니다. 자네는 할 줄 아는 게 그것뿐인가.",
  "그 동서는 기억도 못 할 그 말을, 명절이 다가올 때마다 혼자 다시 꺼내 듣습니다.",
  "그 말은 한 번 들었는데, 상처는 십 년 동안 백 번을 받았습니다."],
  (1, f"{W} kneeling at a low table preparing holiday food among several middle-aged Korean women relatives, her head lowered and her face tense and hurt, warm indoor light", "m")),
 ("a stern Roman senator about 45 with short dark hair, no beard, wrapped in a plain white linen towel, standing in the warm steamy hall of an ancient Roman public bath with marble basins, raising one calm open hand to stop a flustered, apologising man in front of him, his face composed and unbothered, soft warm light through the steam", "r", [
  "로마의 소 카토가 공중목욕탕에 있을 때, 그를 알아보지 못한 어떤 사람이 그를 때린 일이 있었습니다.",
  "나중에 그 사람이 누구를 때렸는지 알고 찾아와 사과하자, 카토는 이렇게 말했습니다. 나는 맞은 기억이 없소.",
  "세네카는 『화에 대하여』에 이 일을 적으며 덧붙였습니다. 그는 용서하는 것보다, 아예 모르는 척하는 편을 더 낫게 여겼다."],
  (2, "the warm steamy interior of an ancient Roman public bath with marble basins, bronze fittings and soft light falling through the steam from a high window" + NOP, "r")),
 (f"{EMP} stepping calmly aside on a sandy palaestra exercise ground as two young wrestlers grapple roughly nearby, his face serene and free of grudge, bright warm afternoon light", "e", [
  "황제는 운동장의 비유로 이렇게 적었습니다.",
  "씨름을 하다 누가 손톱으로 할퀴거나 머리로 들이받아 상처를 내도, 우리는 성을 내지도 않고, 그를 두고두고 의심하지도 않는다. 다만 조심하되 원수처럼 여기지 않고, 조용히 비켜설 뿐이다. 삶의 다른 일에서도, 그렇게 하라. [6.20]",
  "황제는 피하지 말라고 하지 않았습니다. 조심하라고 했습니다. 다만, 미워하지는 말라고 했습니다.",
  "비켜서는 것과 잊어 주는 것, 그것이 깔본 사람에게 내가 줄 수 있는, 가장 점잖은 대답입니다."]),
 (f"{W} sitting at a sunny window table writing a short line on a small notepad, then folding the paper with a released, peaceful face, a cup of tea beside her, bright soft light", "m", [
  "오늘 오래 들고 다닌 그 한마디를 종이에 적고, 그 밑에 한 줄을 더 적으십시오. 나는 이 말을, 더는 기억하지 않기로 한다.",
  "그 사람을 다시 만나면, 조심은 하되 원수처럼 굴지는 마십시오. 조용히 비켜서는 사람이, 따지는 사람보다 훨씬 당당합니다."],
  (1, "a small folded paper note resting on a sunny windowsill beside a potted green plant, soft bright morning light" + NOP, "m")),

 # ── 7. 누가 뭐라 해도 내 걸음으로 가라 [7.68][5.3] — 퇴직 뒤 결혼식장
 ("c7", "c", ["일곱 번째. 누가 뭐라 해도, 내 걸음으로 가십시오."]),
 (f"{M} in a dark suit standing in the busy lobby of a Korean wedding hall, his hand half raised for a greeting, as a younger man in his forties in a suit gives a brief careless nod and hurries past him, the older man's face quietly hurt, warm indoor light", "m", [
  "예를 들어 퇴직하고 처음 간 결혼식장에서, 예전 부하 직원이 건성으로 고개만 까딱하고 지나갑니다.",
  "명함이 있을 때는 먼저 달려와 인사하던 사람입니다. 직함이 사라지자, 대하는 태도도 같이 사라졌습니다.",
  "그날 알게 됩니다. 그 사람들이 받들던 것은 내가 아니라, 내 자리였다는 것을.",
  "서운한 마음에, 다음 모임부터는 아예 나가지 않기로 합니다."],
  (2, "a small stack of old business cards held with a rubber band lying in an open wooden desk drawer, soft afternoon light" + NOP, "m")),
 (f"{EMP} walking steadily up a gentle hillside path at sunrise in his red cloak, looking ahead with a calm, free, resolute face, golden morning light", "e", [
  "황제는 이렇게 적었습니다.",
  "온 세상이 너를 향해 마음껏 떠들어도, 너는 아무 억지에도 매이지 않고, 가장 고요한 마음으로 살 수 있다. [7.68]",
  "그리고 또 적었습니다. 본성에 맞는 말과 행동이라면, 너에게 걸맞다고 여겨라. 그 뒤에 따르는 사람들의 탓과 말에 끌려가지 말고, 곧장 너의 길을 가라. [5.3]",
  "자리는 사라져도, 나는 사라지지 않았습니다. 깔보는 눈길 하나가, 내가 살아온 수십 년을 지우지 못합니다."],
  (2, "a gentle hillside path winding up through green fields at sunrise, soft golden mist in the valley below" + NOP, "n")),
 (f"{M} walking briskly along a riverside path in the early morning in a light jacket, a calm, self-possessed smile on his face, bright soft sunlight", "m", [
  "깔보는 눈길이 싫어 집에만 있으면, 그 눈길이 내 하루까지 가져갑니다.",
  "오늘은 누가 알아주든 말든, 내 걸음으로 할 일 하나를 하십시오. 아침 산책이든, 오랜만의 안부 전화든.",
  "그리고 다음에 그 사람을 만나면, 내가 먼저 반갑게 인사하십시오. 자리가 없어도 품위는 남아 있다는 것을, 그 인사가 보여 줍니다."]),

 # ── 정리
 (f"{EMP} standing in a sunlit villa courtyard in late afternoon beside a marble column, looking toward the viewer with a composed, kindly, dignified face", "e", [
  "일곱 가지를 다시 짚어 보겠습니다.",
  "첫째, 깔보는 말은 그 사람의 생각일 뿐입니다. 둘째, 얼굴보다 마음을 먼저 가다듬으십시오.",
  "셋째, 같은 말로 맞받아치지 마십시오. 넷째, 깔보는 사람의 속을 들여다보십시오.",
  "다섯째, 바르게 살다 받는 무시는 부끄럽지 않습니다. 여섯째, 깔본 말을 오래 들고 다니지 마십시오.",
  "그리고 일곱째, 누가 뭐라 해도 내 걸음으로 가십시오."],
  (3, "a wide view of a peaceful Roman villa courtyard at golden hour with marble columns, gravel paths and potted laurel trees" + NOP, "r")),
 # ── 맺음
 (f"{EMP} standing on a stone terrace at sunset with his red cloak around his shoulders, looking out over a wide valley with a calm, warm, steady, dignified face, golden light", "e", [
  "나이가 들수록, 깔보는 말을 들을 일은 오히려 늘어납니다.",
  "철학이나 하는 늙은이라는 비웃음을 듣고도, 짐작만으로 사람을 벌하지 않고 제 일을 한 황제처럼, 품위는 남이 주는 것이 아니라 내가 지키는 것입니다.",
  "일곱 가지를 다 하지 않으셔도 됩니다. 오늘은 하나만 골라 해 보십시오.",
  "누가 나를 낮춰 불러도, 내가 나를 낮추지 않으면 됩니다."],
  (2, "a wide calm valley at sunset seen from a stone terrace, a winding river and soft golden haze" + NOP, "n")),
 (f"{M} and his wife about 62 walking arm in arm along a quiet tree-lined park path in the early morning, both standing tall and smiling softly, soft sunlight through the trees", "m", [
  "내일 누가 또 깔보는 말을 하거든, 허리를 펴고 숨을 한 번 쉬고, 속으로 말하십시오. 저건 저 사람의 생각이다."]),
]
ALT = {g: e[3] for g, e in enumerate(G, 1) if len(e) > 3}
G = [e[:3] for e in G]

# 썸네일 후보 10장 — 모두 황제(그 편 상황 속: 깔보임 앞의 품위). 머리말·꼬리말은 scripts/side/gen/EDL261213-thv.json 과 같고 가운데 상황 문장만 바꾼다.
# 12/21 교훈: thumbs 검사(지난 썸네일 45장)는 아주 밝고 새로운 색이어야 통과 → 흰 대리석·붉은 양귀비·해바라기·은빛 올리브·코발트 하늘·분홍 부겐빌레아·연두 들판·사암 협곡·진홍 단풍·은회색 호수.
THV_TAIL = (" Ancient Roman setting only: stone, wood, clay, bronze, wool. No modern objects, no modern furniture, no glass. Photorealistic cinematic film still, shallow depth of field. "
            "Composition for a horizontal 16:9 frame: the man is on the right side, his head and shoulders large, his face filling the right 40 percent of the frame with eyes in the upper third; "
            "the left 55 percent of the frame is a soft out-of-focus darker background with no objects and no people. Rich warm colours, crisp sharp detail on the skin and eyes, strong readable emotion on his face. No text, no letters, no logos.")
THV_TAIL_BRIGHT = THV_TAIL.replace("soft out-of-focus darker background", "soft out-of-focus bright sunlit background")
THUMBS = {
 f"{PFX}te_1": ("He stands upright in a vast bright white marble hall with sunlight streaming in, chin slightly raised, looking toward the camera with a calm, unbothered, dignified face and the faintest knowing smile, as if he has just been insulted and refuses to be lowered by it, "
                "brilliant white marble and pale gold light." + THV_TAIL_BRIGHT),
 f"{PFX}te_2": ("He stands in a field of vivid red poppies, jaw set and eyes steady, holding back anger with quiet dignity, looking toward the camera, "
                "vivid scarlet poppies, fresh green stems and bright clear daylight." + THV_TAIL_BRIGHT),
 f"{PFX}te_3": ("He stands among tall bright yellow sunflowers in summer, looking toward the camera with a composed, gently pitying face, as if he has just heard a mocking remark and feels sorry for the speaker, "
                "vivid sunflower yellow and clear blue sky." + THV_TAIL_BRIGHT),
 f"{PFX}te_4": ("He stands in a silver-green olive grove at bright midday, listening with a patient, calm, slightly raised chin and steady eyes, unmoved by a slight, "
                "silvery olive leaves and pale bright sunlight." + THV_TAIL_BRIGHT),
 f"{PFX}te_5": ("He stands before a bright limestone colonnade under a deep cobalt-blue sky, turning his head toward the camera with a serene, unbowed, self-possessed face, "
                "dazzling white stone and intense cobalt blue." + THV_TAIL_BRIGHT),
 f"{PFX}te_6": ("He stands beside a sunlit wall covered in bright magenta-pink bougainvillea flowers, chin up, looking toward the camera with a composed, quietly proud face, "
                "vivid magenta and white light." + THV_TAIL_BRIGHT),
 f"{PFX}te_7": ("He stands in a bright mint-green spring meadow dotted with small white flowers, looking toward the camera with a calm, steady, dignified half-smile, "
                "fresh mint green and soft white daylight, high-key." + THV_TAIL_BRIGHT),
 f"{PFX}te_8": ("He stands in a pale yellow sandstone canyon lit by bright reflected sunlight, looking toward the camera with a firm, unflinching, dignified gaze, "
                "warm pale sandstone yellow and soft cream light, no orange fire." + THV_TAIL_BRIGHT),
 f"{PFX}te_9": ("He stands under a canopy of crimson-red autumn leaves, looking toward the camera with a restrained, composed face, lips pressed together, refusing to answer an insult in kind, "
                "rich crimson red and gold leaves in bright daylight." + THV_TAIL_BRIGHT),
 f"{PFX}te_10": ("He stands by a still silver-grey lake on a bright misty morning, looking toward the camera with a calm, clear, quietly self-respecting face, "
                 "pale silver mist and soft pearl-white light, high-key." + THV_TAIL_BRIGHT),
}
REDO = {   # 12/23 격자: 명절 식탁 볼에 붉은 칠 · 포룸이 폐허(지금의 유적)로 나옴
 "lf19s_07": f"{W} sitting at a crowded Korean family holiday dinner table with many dishes, forcing a stiff, awkward smile with an embarrassed, hurt look in her eyes, gripping her chopsticks tightly, her son-in-law in his thirties laughing beside her, natural skin with no makeup marks, warm indoor light",
 "lf19s_16b": "a busy ancient Roman forum in its prime, newly built intact temples with complete roofs, painted columns and bright marble, crowds of citizens in tunics and togas, bright afternoon light, no ruins, no broken columns",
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
        json.dump({"requested": "2026-12-23T09:40", "note": "lf19 깔보는 사람 앞 품위 7가지 · 황제 명일 첫 8줄 0.95 뒤 0.86", "tag": TAG, "keep": True,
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
