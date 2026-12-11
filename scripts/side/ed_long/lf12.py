"""롱폼 B 목록 낭독 lf12 (12/12 17:30) 「왜 하필 나에게, 운명이 원망스러울 때 7가지 | 명상록」
계획 ed_longform_plan 12/12 행: 10권 · 출발점 10.5 10.6 5.8 (모두 안 쓴 절이라 그대로 쓴다).
인용 절은 전부 ed_verse_use 장부에서 안 쓴 절(verse_pool.py pool). 12/13 계획 행의 출발 절(3권)은 피한다.
황제(명일) 한 목소리, 속도 0.86 + 줄 사이 쉼 1.3초. 대표 12/6: 소개 없이 0초부터 본론, 항목마다 실제 사례 + 새 구절 + 오늘 할 일 한 줄.
실제 사례 출처:
 열일곱 살 마르쿠스가 안토니누스의 양자가 된다는 소식에 기뻐하기보다 두려워하고, 어머니 집을 떠나 궁으로 마지못해 옮김(『황제 열전』 마르쿠스 5),
 키프로스 상인 제논이 자줏빛 염료를 싣고 가다 피레우스 앞바다에서 난파 → 아테네 책방에서 크세노폰을 읽다 크라테스를 따라감, '난파했을 때 가장 좋은 항해를 했다'(디오게네스 라에르티오스 『철학자 열전』 7권 2~5),
 코르시카로 쫓겨난 세네카가 어머니에게 쓴 위로 편지 — 고향을 떠나 사는 사람·옮겨 다닌 민족이 셀 수 없다(세네카 『헬비아에게 보내는 위로』 6~7),
 시노페에서 추방 선고를 받은 디오게네스 '그러면 나는 그들에게 고향에 머물라는 벌을 내리겠다'(디오게네스 라에르티오스 『철학자 열전』 6권 49),
 파코니우스 아그리피누스 — 재판 중에 운동·찬물 목욕을 하러 감, 추방 판결에 '그럼 아리키아로 가서 점심을 먹자'(에픽테토스 『강의』 1권 1장 28~30),
 메가라의 스틸폰 — 도시가 함락되어 가족·재산을 잃고 데메트리오스에게 '내 것은 모두 나와 함께 있다'(세네카 『도덕 서한』 9.18~19) + 에픽테토스 『엥케이리디온』 8,
 일곱 살 아들 안니우스 베루스가 귀 밑 종기 수술 뒤 세상을 떠났을 때 닷새만 슬퍼하고 의사들을 위로한 뒤 나랏일로 돌아감(『황제 열전』 마르쿠스 21).
황제(e)와 현대 장면(m)은 한 화면에 섞지 않는다.

저장소 루트에서:
  python3 scripts/side/ed_long/lf12.py gen    → scripts/side/gen/EDL261212-lf12{e,s}.json(그림·썸네일) + voices_req.json(tag lf12)
  python3 scripts/side/ed_long/lf12.py spec   → spec_lf12.json
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
TAG = "lf12"
PFX = "lf12"
DAY = "261212"
EMPV = "tc_62d66c2d1523be99355fda02"   # 명일(황제) — 한 목소리
TEMPO = 0.86
GAP = 1.3
RETAKE = {}
TITLE = "왜 하필 나에게, 운명이 원망스러울 때 7가지 | 명상록"
THESIS = "일어난 일은 나에게 내려진 처방이니, 왜 나냐고 묻는 대신 내 몫으로 받아 그 안에서 할 일을 하라"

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
M = "a Korean man about 59 with short grey hair and a navy quilted jacket"
W = "a Korean woman about 55 with short bobbed dark hair and a camel wool coat"

CARDS = {1: ("일어난 일은 오래전부터 내 몫이었다", "Prepared for you from all eternity"),
         2: ("쓴 일도 나에게 내려진 처방이다", "As Aesculapius prescribes"),
         3: ("나에게만 오는 일은 없다", "Nothing you cannot bear"),
         4: ("불행이 아니라 그래도 다행이라 말하라", "To bear it nobly is good fortune"),
         5: ("끌려가지 말고 내 발로 걸어가라", "Follow willingly"),
         6: ("일어난 일을 사랑하는 쪽을 골라라", "Love what is spun for you"),
         7: ("주는 것도 거두는 것도 받아들여라", "Give what you will, take back what you will")}

# (장면, 종류, [줄...]) 종류: e=황제(grok+ref, 로마) / r=로마 배경·로마인(z-image, 황제 없음) / g=그리스 / m=현대(z-image) / n=자연 / c=번호 카드
# 줄 끝 [권.절] = 화면 위 출처 표기. 한 줄 = 녹음 한 줄.
G = [
 # ── 0초: 핵심 한 줄
 (f"{W} standing alone under a small bus shelter in heavy rain in the late afternoon, holding a folded umbrella, looking up at the grey sky with a tired, hurt face, wet street lights glowing", "m", [
  "왜 하필 나에게 이런 일이 생기느냐고 묻는 순간, 그 일은 나를 한 번 더 아프게 합니다.",
  "성실하게 살았는데 몸이 아프고, 믿었던 일이 무너지고, 남들은 다 괜찮은데 나만 비를 맞고 서 있는 것 같은 날이 있습니다.",
  "그런 날에는 하늘이 나만 골라서 벌을 주는 것 같습니다."]),
 (f"{EMP} standing at the edge of a Roman army camp in light rain at dusk, his red cloak dark with rain, looking up at the heavy clouds with a weary but steady face", "e", [
  "전염병과 전쟁과 배신을 한꺼번에 겪은 한 황제도, 이 물음을 피하지 못했습니다.",
  "그래서 그는 자기 자신에게 쓴 글에, 운명이 원망스러울 때 붙잡을 생각들을 여러 번 적어 두었습니다.",
  "왜 하필 나냐는 물음 앞에서 기억할 일곱 가지를, 그가 남긴 문장과 실제로 있었던 일로 하나씩 살펴보겠습니다."]),

 # ── 1. 일어난 일은 오래전부터 내 몫이었다 [10.5][4.34]
 ("c1", "c", ["첫 번째. 일어난 일은, 오래전부터 내 몫이었습니다."]),
 (f"{M} sitting stunned at his office desk reading a notice on paper about restructuring, colleagues whispering in the blurred background, a bright office", "m", [
  "예를 들어 정년을 몇 해 앞두고, 회사가 갑자기 부서를 정리한다는 소식을 듣는 날.",
  "왜 하필 지금, 왜 하필 우리 부서냐는 말이 저절로 나옵니다.",
  "그날 밤에는 지나온 이십 년이 전부 헛것처럼 느껴집니다."]),
 ("a serious young Roman man of seventeen in a plain white tunic, slowly packing scrolls into a wooden chest in a sunny villa garden, his mother in a stola watching him sadly from a doorway, warm morning light", "r", [
  "열일곱 살 무렵의 마르쿠스는, 하드리아누스 황제의 뜻에 따라 다음 황제가 될 안토니누스의 양자가 된다는 소식을 들었습니다.",
  "『황제 열전』에 따르면 그는 기뻐하기보다 오히려 두려워했고, 어머니의 집을 떠나 궁으로 옮겨 가라는 말에 마지못해 짐을 쌌습니다.",
  "집안 사람들이 왜 슬퍼하느냐고 묻자, 그는 권력이 얼마나 많은 괴로움을 품고 있는지를 이야기했다고 합니다."]),
 (f"{EMP} reading a scroll by a {LAMP} on a wooden table in a plain stone room at night, a calm, accepting face", "e", [
  "그 뒤로 사십 년 넘게, 그는 원하지 않았던 그 자리를 지켰습니다. 그리고 이렇게 적었습니다.",
  "무슨 일이 닥치든, 그것은 영원 전부터 너를 위해 준비된 것이다. 원인들이 얽히고 얽혀, 처음부터 네 존재의 실과 함께 그 일을 자아 왔다. [10.5]",
  "또 이렇게도 적었습니다. 운명의 여신 클로토에게 기꺼이 너를 맡겨라. 그녀가 원하는 대로 네 실을 잣게 하라. [4.34]"]),
 (f"{M} standing by his apartment window in the early morning with a cup of coffee, eyes closed, taking a slow deep breath, a calm resolved face, bright soft light", "m", [
  "오늘 할 일은 하나입니다. 억울한 일 앞에서 왜 나냐고 묻는 대신, 이것이 지금 내 몫이구나, 하고 한 번 소리 내어 말해 보십시오.",
  "몫으로 받아들이는 순간, 싸울 상대가 하늘에서 눈앞의 일로 바뀝니다."]),

 # ── 2. 쓴 일도 나에게 내려진 처방이다 [5.8][10.20]
 ("c2", "c", ["두 번째. 쓴 일도, 나에게 내려진 처방입니다."]),
 (f"{M} sitting across a desk from a kind middle-aged Korean doctor in a white coat in a bright clinic room, listening seriously and nodding", "m", [
  "예를 들어 몸이 좋지 않아 병원에 갔더니, 의사가 술을 끊고 매일 한 시간씩 걸으라고 합니다.",
  "듣기 싫은 말이지만, 우리는 그 처방을 원망하지 않습니다. 나를 낫게 하려는 말이라는 걸 알기 때문입니다."]),
 (f"{EMP} sitting in a sunlit stone colonnade with an old Greek physician in a plain cloak who is mixing herbs in a small clay bowl, the emperor listening thoughtfully", "e", [
  "황제는 이 이치를 운명에 그대로 옮겼습니다.",
  "의술의 신 아스클레피오스가 누구에게는 말 타기를, 누구에게는 찬물 목욕을, 누구에게는 맨발로 걷기를 처방하듯, 우주의 본성도 누구에게는 병을, 누구에게는 잃음을 처방한다. [5.8]",
  "처방 가운데 쓴 것이 많아도 우리가 건강을 바라며 받아들이듯, 일어나는 일도 그렇게 받아들여라.",
  "그리고 짧게 덧붙였습니다. 우주의 본성이 각자에게 가져다주는 것은 그에게 좋은 것이고, 가져다주는 바로 그때 좋은 것이다. [10.20]"]),
 ("a broken ancient merchant ship lying on its side on rocks near a rocky Greek shore after a storm, torn sails, clay jars and bundles of purple cloth washed up on the sand, morning light breaking through clouds" + NOP, "g", [
  "이천삼백 년 전, 키프로스에서 온 상인 제논은 값비싼 자줏빛 염료를 싣고 가다, 아테네 가까운 바다에서 배가 부서졌습니다.",
  "빈손으로 아테네에 올라온 그는 한 책방에 앉아 소크라테스에 관한 책을 읽다가, 이런 사람은 어디 가면 만날 수 있느냐고 물었습니다.",
  "마침 지나가던 철학자 크라테스를 책방 주인이 가리켰고, 그는 그날부터 철학을 배웠습니다. 훗날 그가 연 학파가, 바로 이 황제가 따른 스토아 학파입니다.",
  "디오게네스 라에르티오스에 따르면, 제논은 훗날 이렇게 말했습니다. 배가 부서졌을 때, 나는 가장 좋은 항해를 한 셈이다."]),
 (f"{W} walking briskly along a riverside path in the early morning in sneakers and a light jacket, breathing in the fresh air, a determined small smile, soft golden sunrise", "m", [
  "오늘은 지금 겪는 쓴 일에 이런 질문을 하나 붙여 보십시오. 이 처방은 나에게서 무엇을 고치려는 걸까.",
  "답이 바로 나오지 않아도 괜찮습니다. 묻는 것만으로, 원망은 질문으로 바뀝니다."]),

 # ── 3. 나에게만 오는 일은 없다 [5.18][4.44]
 ("c3", "c", ["세 번째. 이런 일은, 나에게만 오는 일이 아닙니다."]),
 (f"{W} sitting in a quiet hospital waiting room holding a numbered ticket, other patients of different ages sitting nearby with the same anxious faces, soft daylight", "m", [
  "예를 들어 병원 대기실에서 내 이름이 불리기를 기다리는 시간.",
  "세상에 나만 이런 일을 겪는 것 같지만, 고개를 들면 그 방에 앉은 사람 모두가 같은 얼굴을 하고 있습니다."]),
 ("a lonely Roman man in his forties in a plain wool cloak sitting on rocks above a wild rocky island coast, writing on a wax tablet with a stylus, the blue sea and wind around him, bright afternoon light", "r", [
  "세네카는 마흔이 넘은 나이에, 클라우디우스 황제의 명으로 코르시카 섬에 쫓겨나 여덟 해 가까이 살았습니다.",
  "그 섬에서 그는, 자기 때문에 슬퍼하는 어머니 헬비아에게 위로의 편지를 썼습니다.",
  "편지에서 그는 말합니다. 고향을 떠나 사는 것은 나만의 일이 아니라고. 어느 도시에나 제 땅을 떠나 온 사람들이 가득하고, 살던 땅을 통째로 떠난 민족도 셀 수 없다고."]),
 (f"{EMP} walking slowly through a crowded Roman street market at morning among ordinary people of every age, watching them with a kind, understanding face", "e", [
  "황제도 같은 생각을 적었습니다.",
  "누구에게도, 그가 견디도록 만들어지지 않은 일은 일어나지 않는다. 같은 일이 다른 사람에게도 일어나는데, 그는 꿋꿋이 버티며 다치지 않는다. [5.18]",
  "일어나는 모든 일은 봄의 장미, 여름의 열매처럼 흔하고 익숙한 일이다. 병도, 죽음도, 모함도, 배신도 그렇다. [4.44]"]),
 (f"{M} sitting at a small cafe table with an older Korean friend about 66 with white hair who is talking warmly and gesturing, the younger man listening closely, warm afternoon light", "m", [
  "오늘은 같은 일을 먼저 겪고 지나간 사람을 한 명 떠올려 보십시오. 그 사람이 지금 어떻게 살고 있는지.",
  "같은 비를 맞고도 다시 걸어간 사람이 있다는 것, 그것만으로도 오늘을 버틸 힘이 됩니다.",
  "그 사람이 건넌 강이라면, 나도 건널 수 있습니다."]),

 # ── 4. 불행이 아니라 그래도 다행이라 말하라 [4.50]
 ("c4", "c", ["네 번째. 불행하다가 아니라, 그래도 다행이라고 말하십시오."]),
 (f"{M} standing on a road shoulder beside his badly dented silver car after a minor accident, unhurt, phone in hand, letting out a long breath of relief, bright daylight", "m", [
  "예를 들어 접촉 사고로 차는 크게 망가졌는데, 다친 사람은 없습니다.",
  "어떤 사람은 수리비를 세며 하루 종일 억울해하고, 어떤 사람은 아무도 다치지 않았다는 데 먼저 고마워합니다."]),
 ("a ragged old Greek philosopher with a wild grey beard and a staff sitting beside a large clay storage jar in a sunny Athenian market square, laughing at a well-dressed messenger who stands before him, bright daylight", "g", [
  "고향 시노페에서 쫓겨나 떠돌던 디오게네스에게, 누군가 말했습니다. 시노페 사람들이 당신에게 추방을 선고했다고.",
  "디오게네스는 이렇게 대답했습니다. 그러면 나는 그들에게, 고향에 그대로 머물라는 벌을 내리겠소.",
  "세상이 내린 벌을, 그는 한마디 말로 자기 쪽에서 다시 내린 것입니다.",
  "디오게네스 라에르티오스의 『철학자 열전』 6권에 남은 이야기입니다."]),
 (f"{EMP} sitting at a wooden table in a Roman army tent at morning, a stack of wax tablets with bad news beside him, looking up with a calm, steady expression", "e", [
  "황제는 같은 일을 두고, 말을 바꾸는 법을 적었습니다.",
  "이런 일이 생기다니 나는 불행하다, 가 아니다. 이런 일이 생겼는데도 무너지지 않고, 지금에 짓눌리지도 앞날을 두려워하지도 않으니 나는 다행이다, 라고 말하라. [4.50]",
  "이 일이 불운인 것이 아니라, 이 일을 의연하게 견디는 것이 행운이다."]),
 (f"{W} writing a short line in a small notebook at her kitchen table in the morning, a cup of tea beside her, a gentle determined face, bright window light", "m", [
  "오늘은 억울한 일을 말할 때, 문장 끝을 바꿔 보십시오. 이런 일이 생겼는데도, 나는 아직 무엇무엇 하다.",
  "그 빈칸에 들어갈 말이, 나를 다시 일으켜 세웁니다."]),

 # ── 5. 끌려가지 말고 내 발로 걸어가라 [10.28]
 ("c5", "c", ["다섯 번째. 끌려가지 말고, 내 발로 걸어가십시오."]),
 (f"{M} sitting in his car in an empty parking lot at night, staring at a transfer order letter on the steering wheel, frustrated and tired, dim warm light", "m", [
  "예를 들어 원하지 않던 먼 지방으로 발령이 났습니다.",
  "가족과 떨어져 지낼 생각을 하면, 밤에 잠도 쉽게 오지 않습니다.",
  "그런데 몇 달을 화내고 원망해도 결국 가야 하는 길이라면, 화를 낸 몇 달만 고스란히 잃게 됩니다."]),
 ("an older Roman senator in a toga calmly walking out of a bright Roman bathhouse with damp hair and a towel over his shoulder, a nervous young messenger hurrying toward him, sunny late morning", "r", [
  "네로 황제 때, 파코니우스 아그리피누스라는 원로원 의원이 있었습니다.",
  "에픽테토스의 『강의』에 따르면, 원로원에서 그의 재판이 열리고 있다는 소식이 오자 그는 말했습니다. 잘되기를 바라네. 그런데 운동할 시간이 되었군. 운동하고 찬물로 씻으러 가세.",
  "씻고 돌아오자 유죄가 났다는 말이 전해졌습니다. 그는 물었습니다. 추방인가, 죽음인가. 추방이라 하자, 다시 물었습니다. 재산은 어떻게 되는가.",
  "빼앗지 않는다고 하자, 그는 말했습니다. 그렇다면 아리키아로 가서 점심을 먹세."]),
 (f"{EMP} watching from a distance a Roman temple courtyard at morning where priests lead a garlanded animal, his face thoughtful and grave", "e", [
  "황제는 같은 것을 더 거칠게 적었습니다.",
  "무슨 일에든 슬퍼하고 불만스러워하는 사람은, 제물로 끌려가며 발버둥 치고 비명 지르는 돼지와 같다고 생각하라.",
  "일어나는 일을 기꺼이 따르는 것은 이성을 가진 존재에게만 주어졌다. 그저 따르는 것은 모두에게 지워진 필연이다. [10.28]"]),
 (f"{M} walking out of his apartment building in the early morning with a small suitcase, pausing to look at the sunrise with a calm, resolved face", "m", [
  "오늘은 피할 수 없는 일 하나를 골라, 그 일의 첫걸음을 내가 먼저 떼어 보십시오. 서류 한 장, 전화 한 통이면 됩니다.",
  "첫걸음을 내가 떼고 나면, 그 길은 남이 정한 길이 아니라 내가 걸어가는 길이 됩니다.",
  "같은 길이라도 끌려가면 형벌이고, 걸어가면 여행입니다."]),

 # ── 6. 일어난 일을 사랑하는 쪽을 골라라 [7.58][10.21][10.6]
 ("c6", "c", ["여섯 번째. 일어난 일을, 사랑하는 쪽을 고르십시오."]),
 (f"{W} sitting on a sofa beside her grown son about 25 who looks down sadly at an exam result letter, she puts her hand on his shoulder, warm evening lamp light", "m", [
  "예를 들어 자식이 바라던 시험에 떨어지고, 생각지도 못한 길로 가게 되었습니다.",
  "그런데 몇 해 뒤 바로 그 길에서 평생 할 일을 찾는 사람도, 우리는 주변에서 드물지 않게 봅니다."]),
 ("an ancient Greek city with stone walls and smoke rising after a siege, a calm thin old philosopher in a plain cloak standing empty-handed before a young armoured Macedonian king on horseback, soldiers around them, late afternoon light", "g", [
  "메가라의 철학자 스틸폰은, 마케도니아의 데메트리오스가 그의 도시를 함락했을 때 집과 재산을 잃고, 가족까지 잃었습니다.",
  "데메트리오스가 무엇을 잃었느냐고 묻자, 그는 대답했습니다. 내 것은 모두 나와 함께 있소.",
  "세네카는 편지에서 이 이야기를 전하며, 그가 말한 내 것이란 누구도 빼앗을 수 없는 마음의 바름과 지혜였다고 덧붙였습니다.",
  "에픽테토스도 같은 말을 남겼습니다. 일이 내가 바라는 대로 일어나기를 바라지 말고, 일어나는 대로 일어나기를 바라라. 그러면 평안할 것이다. 『엥케이리디온』 8장의 말입니다."]),
 (f"{EMP} standing in a green Roman field after a summer rain shower, the sky clearing with soft golden light, rain drops on the grass, looking at the wet earth with a quiet smile", "e", [
  "황제는 이 마음을 이렇게 적었습니다.",
  "너에게 일어나고, 네 운명의 실로 자아진 것만을 사랑하라. 그보다 너에게 더 맞는 것이 무엇이겠는가. [7.58]",
  "땅은 소나기를 사랑하고, 우주는 앞으로 일어날 일을 만들기를 사랑한다. 그러니 나도 우주에게 말한다. 네가 사랑하는 것을 나도 사랑한다고. [10.21]",
  "나는 전체의 한 부분이니, 전체에서 나에게 맡겨진 어떤 것에도 불만을 품지 않겠다. [10.6]"]),
 (f"{W} sitting at a desk at night writing one line in a small notebook under a warm lamp, a soft relieved smile", "m", [
  "오늘 밤에는, 원망했던 일 덕분에 생긴 좋은 것을 하나만 찾아 적어 보십시오.",
  "작아도 괜찮습니다. 그 한 줄이, 운명과 화해하는 첫 문장입니다."]),

 # ── 7. 주는 것도 거두는 것도 받아들여라 [10.14][6.44]
 ("c7", "c", ["일곱 번째. 주는 것도, 거두는 것도, 받아들이십시오."]),
 (f"{M} and {W}, a couple in their late fifties, standing in the middle of an empty apartment living room on moving day, a few cardboard boxes at their feet, looking around at the bare walls with wistful faces, soft afternoon light", "m", [
  "예를 들어 평생 살던 집을 정리하고, 작은 집으로 옮기던 날.",
  "텅 빈 거실에 서서 한참을 둘러보면, 그 집이 내게 준 세월이 고맙기도 하고, 이제 내 것이 아니라는 사실이 서럽기도 합니다."]),
 (f"{EMP} standing alone in a quiet Roman palace courtyard at dawn, wearing a dark mourning cloak, head slightly bowed, his face grieving but composed", "e", [
  "황제에게는 일곱 살 된 아들 안니우스 베루스가 있었습니다. 귀 밑에 생긴 종기를 수술받은 뒤, 그 아이는 세상을 떠났습니다.",
  "『황제 열전』에 따르면, 그는 닷새 동안만 슬퍼했고, 아이를 살리지 못한 의사들까지 위로한 뒤, 다시 나랏일로 돌아왔습니다.",
  "그리고 이렇게 적었습니다. 모든 것을 주고 다시 거두어 가는 자연에게, 배운 사람은 겸손하게 말한다. 원하는 것을 주시고, 원하는 것을 거두어 가십시오.",
  "그는 이 말을 오만하게 하지 않고, 순순히, 기꺼운 마음으로 한다. [10.14]",
  "신들이 나와, 나에게 일어날 일을 정했다면, 그들은 잘 정했을 것이다. [6.44]"]),
 (f"close-up of {W}'s hands gently holding an old framed family photo and a set of house keys on a wooden table in warm window light" + HANDS, "m", [
  "오늘은 지금 내 손에 있는 것들을 하나씩 떠올리며, 잠시 맡겨진 것이라고 불러 보십시오.",
  "집도, 일도, 사람도, 처음부터 영원히 내 것이었던 적은 없습니다.",
  "맡겨진 것이라 여기면, 있는 동안은 더 아끼고, 떠날 때는 덜 원망하게 됩니다."]),

 # ── 정리
 ("a wide green Roman countryside after a storm at golden evening, a rainbow over wet fields, a small stone farmhouse and a winding dirt road, puddles reflecting the bright sky" + NOP, "r", [
  "다시 짚어 보겠습니다.",
  "첫째, 일어난 일은 오래전부터 내 몫이었습니다.",
  "둘째, 쓴 일도 나에게 내려진 처방입니다.",
  "셋째, 이런 일은 나에게만 오는 일이 아닙니다.",
  "넷째, 불행하다가 아니라, 그래도 다행이라고 말하십시오.",
  "다섯째, 끌려가지 말고 내 발로 걸어가십시오.",
  "여섯째, 일어난 일을 사랑하는 쪽을 고르십시오.",
  "일곱째, 주는 것도 거두는 것도 받아들이십시오."]),
 # ── 맺음
 (f"{EMP} sitting on a low stone wall at the edge of a Roman camp at dusk after rain, the clouds breaking and the first stars appearing, a {LAMP} beside him, looking up with a peaceful face", "e", [
  "왜 하필 나에게, 라는 물음에 하늘은 대답하지 않습니다.",
  "대신 우리가 대답할 수 있는 물음이 남아 있습니다. 이 일이 나에게 왔으니, 나는 이제 무엇을 할 것인가.",
  "비는 그칠 때까지 내리고, 그 사이 우리가 할 일은 우산을 펴고 한 걸음을 내딛는 것입니다.",
  "오늘 밤에는 원망 대신, 그 한 걸음을 생각하며 편히 쉬시기 바랍니다."]),
]

# 썸네일 전용 새 장면 — 감정이 강한 얼굴 클로즈업, 얼굴이 화면 오른쪽 40%를 채우게, 밝고 채도 높게.
# t1 현대 50대 여자, 빗속에서 우는 억울한 얼굴 / t2 황제, 정면을 쏘아보는 경고의 얼굴 / t3 현대 60대 남자, 하늘을 원망하듯 치켜든 분노·쓴웃음
FACE = ("Extreme close-up portrait: the face fills the right 40 percent of a horizontal 16:9 frame, eyes level with the upper third, "
        "the left 60 percent of the frame a soft out-of-focus plain background with no objects. Bright vivid saturated colours, "
        "crisp sharp detail on the skin and eyes, strong emotional expression. No text, no letters, no logos.")
THUMBS = {
 f"{PFX}t_1": f"{W}, close-up of her face in the rain, rain drops on her cheeks mixed with tears, eyes wide and wet, brows pulled up in hurt and disbelief, mouth slightly open as if asking why, "
              "bright cool blue-teal rainy light with warm orange bokeh behind, background a blurred rainy city street. Present-day Korea, photorealistic. " + FACE,
 f"{PFX}te_2": "Close-up of his face looking straight into the camera with a fierce, piercing warning stare, brows drawn together, one hand raised near his face with the index finger up in warning, "
               "dramatic warm golden torchlight from the left, background a blurred deep crimson Roman wall. Ancient Roman setting only, photorealistic cinematic. " + FACE,
 f"{PFX}t_3": "a Korean man about 62 with grey hair and deep wrinkles, close-up of his face tilted up toward the sky with a bitter, angry half-laugh, jaw clenched, eyes glistening, "
              "bright dramatic sunset light, background a blurred vivid orange and purple stormy sky. Present-day Korea, photorealistic. " + FACE,
}

# 줄이 많은 장면은 뒤쪽 줄에 두 번째 그림을 붙인다(목록형 45~60장). {G 번호(1부터): (나눌 줄 위치, 장면, 종류)}
ALT = {
 1: (2, f"close-up of {W}'s hand holding a phone with a blurred message in the rain at a bus stop, rain drops on the screen" + HANDS, "m"),
 2: (2, "a Roman army camp on a river plain in rain at dusk seen from a hill, rows of wet leather tents and small cooking fires" + NOP, "r"),
 5: (1, "a young Roman man in a white tunic walking reluctantly along a cypress-lined road toward a large palace on a hill, looking back over his shoulder, morning light", "r"),
 6: (1, "an old wooden spinning wheel and a spindle with fine wool thread beside a sunny stone window in an ancient Roman house, dust floating in the light" + NOP, "r"),
 10: (1, "an ancient Greek temple of healing with a marble statue of a bearded god holding a staff with a serpent, sick people resting under a colonnade, bright morning" , "g"),
 11: (1, "an ancient Athenian bookseller's stall under a stone colonnade with papyrus scrolls on wooden shelves, a young bearded man in a plain cloak reading intently, bright daylight", "g"),
 15: (2, "a wild rocky Mediterranean island coast with steep cliffs and deep blue sea under a bright sky, a small stone hut on the hillside" + NOP, "r"),
 16: (1, "a Roman stone bench under an olive tree in a sunny market square, ordinary people of every age passing by, seen from a distance", "r"),
 20: (1, "a busy ancient Greek market square at noon with stalls, clay jars and a few dogs, sunlight and long shadows, seen from a distance", "g"),
 21: (1, "close-up of a hand placing a wax tablet face down on a wooden table beside a small clay cup in a Roman tent, morning light." + HANDS, "r"),
 25: (3, "a sunny Roman road leading out of the city toward the green Alban hills and a small town on a lake, a light horse-drawn wagon on the road" + NOP, "r"),
 26: (1, "a garlanded pig pulling back stubbornly on a rope held by a Roman temple servant in a plain tunic in a sunny temple courtyard, smoke from a stone altar in the distance", "r"),
 30: (2, "the ruins of a city wall with smoke drifting at dusk, an old philosopher's walking stick lying on the stones" + NOP, "g"),
 31: (2, "a green field after summer rain, the sky clearing with a bright sunbeam, drops of water shining on grass and wildflowers" + NOP, "n"),
 35: (2, "a small Roman child's wooden toy horse and a folded tiny tunic on a stone bench in a quiet courtyard at dawn" + NOP, "r"),
 36: (1, f"{M} and {W} sitting on the floor of a small new apartment among unpacked boxes, sharing a simple meal and smiling, warm evening light", "m"),
 37: (4, "a narrow country road after a storm at sunset, puddles reflecting golden light, the clouds parting" + NOP, "n"),
 38: (2, "a vast evening sky after rain over a quiet valley, the last clouds glowing pink and the first stars appearing" + NOP, "n"),
}
REDO = {}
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
        json.dump(J, open(os.path.join(gd, f"EDL{DAY}-lf12{sys.argv[3] if len(sys.argv) > 3 else 'r'}.json"), "w"), ensure_ascii=False, indent=1)
        print(f"다시 만들 그림 {len(J)}장"); return
    if len(sys.argv) <= 2 or sys.argv[2] == "img":
        json.dump(E_, open(os.path.join(gd, f"EDL{DAY}-lf12e.json"), "w"), ensure_ascii=False, indent=1)
        json.dump(S_ + T_, open(os.path.join(gd, f"EDL{DAY}-lf12s.json"), "w"), ensure_ascii=False, indent=1)
    if len(sys.argv) <= 2 or sys.argv[2] == "voice":
        V = []
        for r in R_:
            rt = r["k"] in RETAKE
            V.append({"name": r["k"], "id": EMPV, "line": r["text"], "emotion": "tonedown",
                      "tempo": 0.9 if rt else TEMPO, **({"take": RETAKE[r["k"]]} if rt else {})})
        json.dump({"requested": "2026-12-12T09:30", "note": "lf12 운명이 원망스러울 때 7가지 · 황제 명일 0.86", "tag": TAG, "keep": True,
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
         "id": "edl_lf12", "voice_dir": f"social/side/voice_samples/{TAG}", "voice_files": vf, "subs": subs,
         "monologue_voices": [r["k"] for r in R_], "music": mus, "shots": shots, "cast_voices": []}
    json.dump(S, open(os.path.join(HERE, "spec_lf12.json"), "w"), ensure_ascii=False, indent=1)
    print(f"장면 {n}개")


if __name__ == "__main__":
    {"gen": gen, "spec": spec}[sys.argv[1]]()
