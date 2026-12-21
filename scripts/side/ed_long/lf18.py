"""롱폼 B 목록 낭독 lf18 (12/21 17:30) 「몸이 예전 같지 않을 때 마음을 붙잡는 7가지 | 명상록」
계획 ed_longform_plan 12/21 행: 4권 · '나이 들어 몸이 약해질 때 붙잡을 7가지'(쇼츠 ep61 '몸이 약해질 때' 1,609회 근거).
계획 제목은 쇼츠 ep61「나이 들어 몸이 약해질 때 기억할 4가지」와 77% 비슷하고 '나이·몸' 60일 묶음에 걸림
→ '예전 같지 않은 몸 앞의 마음' 각도로 바꿈('나이 들어 몸이 약해질 때'는 설명란·태그·썸네일 t3 에).
인용 절은 전부 장부에서 안 쓴 절: 6.29 8.28 7.33 7.65 4.8 4.39 4.42 9.41 4.26 4.25. 주인공 권 4권(앞 편 lf17 은 11권).
황제(명일) 한 목소리. 첫 8줄 속도 0.95 + 쉼 0.6초, 그 뒤 0.86 + 1.3초. 명상록·황제 소개 없음.
항목마다 생활 장면 하나: 계단 앞에서 숨 고르기 · 새벽 네 시 허리 통증 · 밤에 증상 검색 · 끼지 않는 보청기 · 서른 무렵 산 정상 사진 · 병원 얘기뿐인 동창 모임 · 아파트 텃밭 한 평.
실제 사례 — 기록된 일화 3개(앞 편들에 안 쓴 것):
 마르쿠스의 약한 몸 — 추위를 못 견딤, 위와 가슴이 나빠 낮에는 거의 먹지 못함, '몸이 강하지 않았고 … 그래서 더욱 존경한다'(카시우스 디오 『로마사』 72(71).6, 72(71).36),
 크로톤의 밀론 — 늙어 경기장의 젊은 선수들을 보며 제 팔을 보고 울며 '이 팔은 이제 죽었구나'(키케로 『노년에 관하여』 27),
 에피쿠로스 — 죽는 날 이도메네우스에게 쓴 편지 '복된 날이자 마지막 날 … 우리가 나눈 이야기를 떠올리는 기쁨'(디오게네스 라에르티오스 『철학자 열전』 10.22).
황제(e)와 현대 장면(m)은 한 화면에 섞지 않는다.

저장소 루트에서:
  python3 scripts/side/ed_long/lf18.py gen    → scripts/side/gen/EDL261221-lf18{e,s}.json(그림·썸네일) + voices_req.json(tag lf18)
  python3 scripts/side/ed_long/lf18.py spec   → spec_lf18.json
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
TAG = "lf18"
PFX = "lf18"
DAY = "261221"
EMPV = "tc_62d66c2d1523be99355fda02"   # 명일(황제) — 한 목소리
TEMPO = 0.86
GAP = 1.3
OPEN_N, OPEN_TEMPO, OPEN_GAP = 8, 0.95, 0.6   # 12/13 점검: 첫 30초에 절반이 나감 → 첫 8줄은 빠르고 촘촘하게
RETAKE = {}
TITLE = "몸이 예전 같지 않을 때 마음을 붙잡는 7가지 | 명상록"
THESIS = "몸이 약해지는 것은 고를 수 없어도 마음이 먼저 주저앉을지는 내가 고르니, 아픔은 몸에 맡기고 상상·비교·병 이야기를 덜어 남은 몸으로 오늘 좋은 일 하나를 하라"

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

M = "a Korean man about 66 with short grey hair and a dark green zip-up fleece over a checked shirt"
W = "a Korean woman about 63 with short permed grey hair and a lavender knit cardigan"

CARDS = {1: ("몸보다 마음이 먼저 주저앉지 않게", "Shame for the soul to give way first"),
         2: ("아픔은 몸에게 맡기고 마음은 내주지 마라", "Let the body say what it thinks"),
         3: ("아픔에 상상을 보태지 마라", "Neither intolerable nor everlasting"),
         4: ("약해진 몸이 나를 못나게 하지 않는다", "Not in thy physical covering"),
         5: ("젊은 날의 몸과 비교하지 마라", "It is no evil to undergo change"),
         6: ("만나는 사람마다 아픈 얘기만 하지 마라", "Not about my bodily sufferings"),
         7: ("남은 몸으로 오늘 좋은 일 하나를", "Turn to profit the present")}

# (장면, 종류, [줄...], 선택: (나눌 줄 위치, 두 번째 장면, 종류)) 종류: e=황제(grok+ref, 로마) / r=로마 / g=그리스 / n=자연 / m=현대 / c=번호 카드
# 줄 끝 [권.절] = 화면 위 출처 표기. 한 줄 = 녹음 한 줄.
G = [
 # ── 0초: 생활 장면 한 컷 + 얻는 것 한 줄 (빠르게)
 (f"{M} stopped halfway up a concrete apartment stairwell, gripping the metal handrail with one hand and the other hand on his knee, catching his breath with a tired, surprised, deflated face, soft daylight from a stairwell window", "m", [
  "예순여섯, 엘리베이터가 멈춘 날, 계단 세 층 만에 난간을 붙잡고 한참 숨을 고르신 적이 있으실 겁니다.",
  "몸이 예전 같지 않을 때, 마음까지 따라 주저앉지 않게 붙잡을 일곱 가지를, 황제의 문장과 실제 있었던 일로 짚어 드리겠습니다."]),

 # ── 1. 몸보다 마음이 먼저 주저앉지 않게 [6.29] — 계단 · 마르쿠스의 약한 몸(디오)
 ("c1", "c", ["첫 번째. 몸보다 마음이, 먼저 주저앉지 않게 하십시오."]),
 (f"{M} sitting alone on a sofa in a quiet living room in the afternoon, a pair of hiking boots by the door behind him, looking at his phone with a resigned, withdrawn face, soft window light", "m", [
  "예를 들어 그날 이후로, 계단이 있는 길은 아예 피해 다닙니다.",
  "친구들 등산 모임에도, 이제 나는 됐다, 하고 빠집니다.",
  "숨이 찬 것은 무릎과 폐였는데, 정작 먼저 손을 든 것은 마음이었습니다.",
  "몸이 한 계단 물러서면, 마음은 열 계단을 물러섭니다.",
  "그런데 이런 일은, 세상을 다스린 사람에게도 있었습니다."],
  (3, "a pair of old hiking boots standing by an apartment front door with a folded walking pole leaning beside them, soft afternoon light" + NOP, "m")),
 (f"{EMP} in a winter army camp by a wide grey river, wrapped tightly in his red wool cloak against the cold, holding a small clay cup in both hands, a pale, frail but steady face, his breath visible, soft cold daylight", "e", [
  "아우렐리우스 황제도, 몸이 강한 사람이 아니었습니다.",
  "역사가 카시우스 디오는, 그가 몸이 약해 추위를 잘 견디지 못했고, 위와 가슴이 좋지 않아 낮에는 거의 아무것도 먹지 못했다고 적었습니다.",
  "그런 몸으로 그는 여러 해 겨울을, 얼어붙은 도나우 강가의 막사에서 전쟁을 치르며 보냈습니다.",
  "디오는 이렇게 덧붙였습니다. 그는 몸이 강하지 않았고, 재위 내내 수많은 어려움에 시달렸다. 그러나 나는 바로 그 때문에 그를 더욱 존경한다."],
  (2, "a Roman legion winter camp of leather tents on the bank of a wide frozen grey river, thin smoke rising, pale snowy light" + NOP, "r")),
 (f"{EMP} standing at the open flap of a leather army tent in the early morning, one hand on the wooden tent pole, looking out with a quiet, resolute face, pale gold winter sunrise", "e", [
  "그 황제가 스스로에게 적어 둔 문장이 있습니다.",
  "이 삶에서 몸이 아직 버티고 있는데, 영혼이 먼저 주저앉는 것은 부끄러운 일이다. [6.29]",
  "몸이 약해지는 것은 내가 고를 수 없습니다. 그러나 마음이 먼저 항복할지는, 내가 고릅니다."]),
 (f"{M} climbing an apartment stairwell slowly one step at a time with one hand on the handrail, pausing on a landing with a small proud smile, warm afternoon light", "m", [
  "오늘은 피하던 계단 앞에서, 딱 한 층만 천천히 올라가 보십시오. 숨이 차면 쉬었다 가도 됩니다.",
  "중요한 것은 몇 층을 올랐느냐가 아니라, 마음이 먼저 돌아서지 않았다는 것입니다."]),

 # ── 2. 아픔은 몸에게 맡기고 마음은 내주지 마라 [8.28][7.33] — 새벽 네 시 허리 통증
 ("c2", "c", ["두 번째. 아픔은 몸에게 맡기고, 마음까지 내주지 마십시오."]),
 (f"{W} lying awake in bed before dawn, one hand pressed to her lower back, staring at the ceiling with a pained, anxious face, faint bluish light from the curtain", "m", [
  "예를 들어 허리가 아파서, 새벽 네 시에 눈이 떠집니다. 돌아눕는 것조차 조심스럽습니다.",
  "그런데 그 시간에 정말 괴로운 것은 허리보다, 머릿속에서 들리는 말입니다.",
  "이러다 못 걷게 되면 어떡하나. 자식들한테 짐이 되면 어떡하나.",
  "허리는 한 군데가 아픈데, 마음은 앞날 전체가 아픕니다."]),
 (f"{EMP} sitting on the edge of a simple wooden camp bed in a tent, one hand resting on his side where it aches, his other hand open on his knee, a composed, patient face despite the pain, soft warm morning light", "e", [
  "황제는 아픔을 둘로 나누어 보라고 적었습니다.",
  "고통은 몸에 대한 악이거나, 그렇다면 몸이 스스로 그것을 말하게 하라, 아니면 영혼에 대한 악이다. 그러나 영혼은 자신의 평온을 지키고, 고통을 악이라 여기지 않을 힘이 있다. [8.28]",
  "그리고 또 이렇게 적었습니다. 견딜 수 없는 고통은 우리를 데려가고, 오래가는 고통은 견딜 만하다. 마음은 자기 안으로 물러나 평온을 지킨다. [7.33]",
  "허리가 아픈 것은 허리의 몫입니다. 그 아픔에 앞날까지 얹는 것은, 마음이 스스로 지는 짐입니다."],
  (2, "a quiet ancient Roman bedroom at sunrise with a plain wooden bed, a folded wool blanket and a clay water jug, warm light on the stone wall" + NOP, "r")),
 (f"{W} doing a gentle slow stretch on a mat by a bright living room window in the morning, eyes closed, breathing calmly with a relaxed face, warm sunlight", "m", [
  "오늘 아픈 곳이 생기면, 속으로 이렇게 말해 보십시오. 지금 아픈 건 허리다. 내 하루 전체가 아니다.",
  "아픔이 몸에 머물면 아픔은 하나지만, 마음까지 올라오면 아픔은 둘이 됩니다.",
  "아픈 곳은 병원에 보이고 치료를 받으십시오. 다만 마음까지, 같이 눕히지는 마십시오."]),

 # ── 3. 아픔에 상상을 보태지 마라 [7.65] — 밤의 증상 검색
 ("c3", "c", ["세 번째. 아픔에, 상상을 보태지 마십시오."]),
 (f"{M} sitting up in bed late at night with reading glasses on, staring at a phone screen that lights his frightened face, rubbing the fingertips of his other hand, a dark bedroom", "m", [
  "예를 들어 손끝이 며칠째 저립니다. 밤에 휴대폰으로 증상을 찾아보다가, 무서운 병 이름을 하나씩 읽어 내려갑니다.",
  "읽을수록 손은 더 저린 것 같고, 그날 밤 머릿속에서는 이미 큰 수술을 두 번이나 받습니다.",
  "며칠 뒤 병원에서는, 크게 염려할 일은 아니니 운동하며 지켜보자고 합니다.",
  "몸이 겪은 아픔은 며칠이었는데, 상상이 겪은 아픔은 그 몇 배였습니다."],
  (2, f"{M} sitting across a desk from a kind doctor in a bright clinic room, letting out a breath of relief, his shoulders relaxing, soft daylight", "m")),
 (f"{EMP} reading an unrolled scroll by a {LAMP} in a quiet stone room in the evening, looking up from it with a calm, clear, thoughtful face, soft warm light", "e", [
  "황제는 에피쿠로스의 말을 빌려, 이렇게 적었습니다.",
  "모든 고통 앞에서 이 생각을 곁에 두어라. 고통에는 아무 부끄러움도 없고, 그것이 다스리는 마음을 더 나쁘게 만들지도 않는다. [7.65]",
  "그리고 에피쿠로스의 이 말이 너를 도울 것이다. 고통은 견딜 수 없는 것도, 끝없는 것도 아니다. 그 한계를 기억하고, 상상으로 무엇을 보태지 않는다면.",
  "황제 자신도 위와 가슴의 통증을 달고 산 사람이었습니다. 그래서 이 말은 책상머리의 말이 아니라, 아픈 몸으로 쓴 말입니다.",
  "아픔에는 끝이 있습니다. 그 끝을 지우고 몇 배로 키우는 것은, 밤에 혼자 하는 상상입니다."],
  (2, f"a {LAMP}, glowing on a stone table beside a rolled scroll in a quiet Roman room at evening" + NOP, "r")),
 (f"{M} sitting at a kitchen table in the morning writing three short lines on a small notepad with a pen, a calm, organised face, a cup of tea beside him, bright soft light", "m", [
  "오늘 밤 증상 검색 창을 열고 싶어지면, 대신 종이에 세 가지만 적으십시오. 언제부터, 어디가, 어떻게.",
  "검색창에 뜨는 최악의 경우는, 내 몸의 사정이 아닙니다. 수많은 사람의 가장 나쁜 경우를 모아 놓은 것일 뿐입니다.",
  "그 종이를 들고 병원에 가십시오. 상상은 밤을 길게 만들고, 기록은 진료를 짧게 만듭니다."]),

 # ── 4. 약해진 몸이 나를 못나게 하지 않는다 [4.8][4.39] — 끼지 않는 보청기
 ("c4", "c", ["네 번째. 약해진 몸이, 나를 못난 사람으로 만들지 않습니다."]),
 (f"{W} sitting at the edge of a lively restaurant table with friends her age, leaning in and straining to hear with a hand cupped near her ear, an embarrassed, left-out smile, warm indoor light", "m", [
  "예를 들어 보청기를 맞춰 놓고도, 남들 앞에서는 끼지 않습니다. 늙어 보일까 봐서입니다.",
  "그러다 모임에서 말을 잘못 알아듣고 엉뚱한 대답을 한 뒤로는, 아예 모임에 나가지 않습니다.",
  "안경은 아무렇지 않게 쓰면서, 보청기는 왜 이렇게 숨기고 싶을까요.",
  "귀가 조금 약해졌을 뿐인데, 사람 자체가 작아진 것처럼 느껴집니다."],
  (2, "a small hearing aid case lying closed in an open wooden drawer beside a pair of reading glasses, soft afternoon light" + NOP, "m")),
 (f"{EMP} standing in a sunlit marble hall looking at his own reflection in a polished round bronze hand mirror, a calm, accepting, dignified face, soft gold light", "e", [
  "황제는 이렇게 적었습니다.",
  "사람을 전보다 나쁘게 만들지 않는 것은, 그의 삶도 나쁘게 만들지 않는다. [4.8]",
  "그리고 또 적었습니다. 너에게 나쁜 것은 몸이라는 껍질이 바뀌고 변하는 데 있지 않다. 그러면 어디에 있는가. 그것을 나쁘다고 판단하는 네 안의 그 부분에 있다. 그 부분이 그렇게 판단하지 않게 하라. 그러면 모든 것이 괜찮다. [4.39]",
  "귀가 어두워졌다고, 내가 덜 정직해지거나 덜 다정해진 것은 아닙니다.",
  "사람을 못나게 만드는 것은 보청기가 아니라, 그것을 부끄럽다고 판단하는 마음입니다."],
  (3, "a polished round ancient bronze hand mirror lying on a marble table in a sunlit Roman hall" + NOP, "r")),
 (f"{W} laughing warmly with two friends at a bright cafe table, a small hearing aid visible at her ear, fully engaged and happy, warm daylight", "m", [
  "오늘은 서랍 속 보청기든, 돋보기든, 지팡이든, 하나를 꺼내 당당하게 쓰고 나가십시오.",
  "도구는 약해진 몸을 돕는 손일 뿐입니다. 그 손을 잡는 것은 부끄러운 일이 아니라, 지혜로운 일입니다."]),

 # ── 5. 젊은 날의 몸과 비교하지 마라 [4.42] — 서른 무렵 산 정상 사진 · 크로톤의 밀론
 ("c5", "c", ["다섯 번째. 젊은 날의 몸과, 비교하지 마십시오."]),
 (f"{M} sitting at a table holding an old faded photograph, looking down at it with a wistful, aching half-smile, warm afternoon light", "m", [
  "예를 들어 서랍에서, 서른 무렵 산꼭대기에서 찍은 사진이 나옵니다. 그때는 하루에 봉우리 세 개도 넘었습니다.",
  "사진을 보다가 지금의 무릎을 내려다보면, 한숨이 절로 나옵니다. 나도 한때는 저랬는데."],
  (1, "an old faded colour photograph of a young Korean hiker in the 1990s smiling on a rocky mountain summit, lying on a wooden table" + NOP, "m")),
 ("an old broad-shouldered ancient Greek former wrestler about 70 with a white beard and a plain wool cloak, standing at the edge of a sunny ancient stadium track, looking down at his own thin aged forearms with tears in his eyes, young runners in short tunics blurred behind him", "g", [
  "키케로가 쓴 『노년에 관하여』에, 이런 이야기가 나옵니다.",
  "올림피아에서 여러 번 우승한 장사, 크로톤의 밀론이 늙은 뒤, 경기장에서 젊은 선수들이 훈련하는 모습을 보았습니다.",
  "그는 자기 팔을 내려다보며 울었다고 합니다. 이 팔은, 이제 죽었구나.",
  "그 책에서 노인 카토는 말합니다. 죽은 것은 팔이 아니라 바로 너다. 너의 이름은 너 자신이 아니라, 너의 폐와 팔에서 나왔으니까.",
  "카토는 같은 책에서, 큰일은 힘이나 빠르기나 몸으로 하는 것이 아니라, 생각과 성품과 판단으로 하는 것이라고 말합니다."],
  (1, "a wide sunny ancient Greek stadium with a long dirt running track and stone seats on the hillside, young runners in short tunics in the distance", "g")),
 (f"{EMP} standing beside a wide slow river in soft afternoon light, watching the water flow past, a calm, reflective, accepting face", "e", [
  "황제는 변하는 것에 대해, 이렇게 짧게 적었습니다.",
  "변화를 겪는 것은 나쁜 일이 아니다. 변하지 않고 그대로 머무는 것이 좋은 일도 아니다. [4.42]",
  "서른의 몸과 예순의 몸은, 같은 강을 흐르는 다른 물입니다.",
  "사진 속 젊은 날을 기준으로 삼으면, 오늘은 날마다 진 날이 됩니다."],
  (2, "a wide calm river flowing through green hills in soft afternoon light, gentle ripples catching the sun" + NOP, "n")),
 (f"{M} walking briskly along a riverside walking path in the morning with a light step and a satisfied smile, a small step-counter watch on his wrist, bright soft sunlight", "m", [
  "오늘은 비교의 기준을 바꾸십시오. 서른의 나 말고, 어제의 나와만 견주십시오.",
  "어제보다 오 분 더 걸었다면, 그것이 오늘 오른 산꼭대기입니다.",
  "몸은 줄어도, 하루를 쓰는 솜씨는 나이와 함께 늘어납니다."]),

 # ── 6. 만나는 사람마다 아픈 얘기만 하지 마라 [9.41] — 병원 얘기뿐인 동창 모임 · 에피쿠로스의 마지막 편지
 ("c6", "c", ["여섯 번째. 만나는 사람마다, 아픈 이야기만 하지 마십시오."]),
 (f"four Korean friends in their sixties around a cafe table covered with small pill organisers and pill packets, comparing medicines with tired, gloomy faces, warm indoor light", "m", [
  "예를 들어 동창 모임에 나가면, 인사 다음은 늘 병원 이야기입니다. 무슨 약을 먹는지, 어느 병원이 잘 보는지.",
  "누가 더 아픈지 겨루는 것 같은 날도 있습니다. 나는 혈압약에 당뇨약까지 먹는다는 말이, 자랑처럼 오갑니다.",
  "두 시간 내내 아픈 이야기만 하고 돌아오는 길에, 이상하게 몸이 더 무겁습니다."]),
 ("an old ancient Greek philosopher about 70 with a long white beard, lying propped up on cushions on a simple bed in a sunlit garden house, smiling faintly as he dictates a letter to a young scribe holding a wax tablet, soft golden light", "g", [
  "에피쿠로스의 마지막 날이 실제로 그랬습니다. 디오게네스 라에르티오스의 『철학자 열전』에, 그가 세상을 떠나던 날 친구 이도메네우스에게 쓴 편지가 남아 있습니다.",
  "오늘은 복된 날이자, 내 삶의 마지막 날이다. 몸의 통증은 더할 수 없을 만큼 심하다.",
  "그러나 그 모든 것에 맞서, 우리가 함께 나눈 이야기들을 떠올리는 마음의 기쁨이 있다.",
  "몸이 가장 아픈 날에도, 그는 아픔보다 기쁨을 먼저 붙잡았습니다."],
  (2, "a quiet ancient Greek garden at golden hour with olive trees, a stone bench and a small vegetable plot behind a low wall" + NOP, "g")),
 (f"{EMP} sitting in a sunny garden colonnade, talking warmly with two old friends in togas on a stone bench, gesturing with an open hand, a lively, cheerful face, bright afternoon light", "e", [
  "황제는 에피쿠로스의 이 말을, 그대로 옮겨 적었습니다.",
  "나는 병들었을 때 몸의 고통에 대해 이야기하지 않았고, 찾아온 사람들과도 그런 이야기를 하지 않았다. 전처럼 세상의 이치를 이야기했다. [9.41]",
  "의사들에게 대단한 일을 하는 듯 근엄한 얼굴을 할 틈도 주지 않았고, 내 삶은 잘, 즐겁게 흘러갔다.",
  "그리고 황제는 덧붙였습니다. 네가 아플 때에도, 그가 한 대로 하라."]),
 (f"four Korean friends in their sixties laughing together on a park bench in autumn sunshine, one of them showing a funny drawing by a grandchild, bright warm light", "m", [
  "다음 모임에서는 아픈 이야기는 딱 한 번만 하고, 다른 이야기를 하나 꺼내 보십시오. 요즘 읽은 책, 손주가 한 엉뚱한 말, 새로 배운 것.",
  "아픈 이야기는 몸을 무겁게 하고, 사는 이야기는 몸을 가볍게 합니다."]),

 # ── 7. 남은 몸으로 오늘 좋은 일 하나를 [4.26][4.25] — 아파트 텃밭 한 평
 ("c7", "c", ["일곱 번째. 남은 몸으로, 오늘 좋은 일 하나를 하십시오."]),
 (f"{M} crouching carefully in a small apartment community vegetable garden in the morning, watering young lettuce with a small watering can, a gentle, content face, fresh bright sunlight", "m", [
  "예를 들어 무릎 때문에 산에는 못 가도, 아파트 텃밭 한 평에 상추를 심는 분이 있습니다.",
  "물 주고 잎 따는 데는 아침 삼십 분이면 충분합니다. 그 상추를 옆집에 나눠 주는 날은, 하루 종일 기분이 좋습니다.",
  "할 수 없게 된 일을 세면 끝이 없지만, 아직 할 수 있는 일을 세면, 오늘 할 일이 생깁니다."],
  (2, f"{M} handing a small bag of fresh lettuce to a smiling elderly neighbour woman at an apartment doorway, both smiling warmly, soft daylight", "m")),
 (f"{EMP} crouching in a Roman kitchen garden in the morning, gently touching young green herb shoots with his fingers, a soft, content, grateful smile, fresh golden light", "e", [
  "황제는 이렇게 적었습니다.",
  "요컨대 너의 삶은 짧다. 이성과 정의의 도움으로, 지금 이 시간을 이롭게 써야 한다. [4.26]",
  "그리고 스스로를 시험해 보라고 했습니다. 자기 몫에 만족하고, 자기의 바른 행동과 너그러운 마음에 만족하는 선한 사람의 삶이, 너에게 맞는지 살아 보라. [4.25]",
  "남은 몸이 내 몫입니다. 그 몫에 만족하고, 그 몫으로 좋은 일 하나를 하면, 그것으로 충분한 하루입니다."],
  (2, "a small Roman kitchen garden in morning light with rows of young herbs, a clay water jar and a low stone wall" + NOP, "r")),
 (f"{W} on the phone by a sunny window with a watering can in her other hand beside potted plants, smiling brightly as she talks, warm morning light", "m", [
  "오늘 이 몸으로 할 수 있는 좋은 일을, 딱 하나만 정하십시오. 안부 전화 한 통이어도, 화분에 물 주기여도 좋습니다.",
  "상추 한 줌, 전화 한 통이 작아 보여도, 그 하루를 쓴 사람은 남은 몸을 버려두지 않은 사람입니다.",
  "몸은 예전 같지 않아도, 그 하루는 예전 못지않게 좋은 하루가 됩니다."]),

 # ── 정리
 (f"{EMP} standing in a sunlit villa courtyard in late afternoon beside a stone column, looking toward the viewer with a composed, kindly face", "e", [
  "일곱 가지를 다시 짚어 보겠습니다.",
  "첫째, 몸보다 마음이 먼저 주저앉지 않게 하십시오. 둘째, 아픔은 몸에게 맡기고, 마음까지 내주지 마십시오.",
  "셋째, 아픔에 상상을 보태지 마십시오. 넷째, 약해진 몸이 나를 못난 사람으로 만들지 않습니다.",
  "다섯째, 젊은 날의 몸과 비교하지 마십시오. 여섯째, 만나는 사람마다 아픈 이야기만 하지 마십시오.",
  "그리고 일곱째, 남은 몸으로 오늘 좋은 일 하나를 하십시오."],
  (3, "a wide view of a peaceful Roman villa courtyard at golden hour with columns, gravel paths and potted laurel trees" + NOP, "r")),
 # ── 맺음
 (f"{EMP} standing on a hillside at sunset with his red cloak around his shoulders, leaning lightly on a plain wooden staff, looking out over a wide valley with a calm, warm, steady face, golden light", "e", [
  "몸이 약해지는 것은, 오래 살아온 사람만 받는 몫입니다.",
  "추위도 잘 견디지 못하던 몸으로 제국을 지킨 황제처럼, 약해진 몸으로도 지킬 것은 아직 많습니다.",
  "일곱 가지를 다 하지 않으셔도 됩니다. 오늘은 하나만 골라 해 보십시오.",
  "몸은 한 계단씩 물러서도, 마음은 한 걸음도 물러서지 않게 하십시오."],
  (2, "a wide calm valley at sunset with a winding path up a gentle hill and soft golden haze" + NOP, "n")),
 (f"{M} and his wife about 63 walking slowly arm in arm up a gentle park path in the early morning, both smiling, soft sunlight through the trees", "m", [
  "내일 아침 눈을 뜨면, 먼저 이렇게 말해 보십시오. 오늘도 이 몸으로, 할 수 있는 만큼 살아 보자."]),
]
ALT = {g: e[3] for g, e in enumerate(G, 1) if len(e) > 3}
G = [e[:3] for e in G]

# 썸네일 3장 — 모두 황제(그 편 상황 속). 머리말·꼬리말은 scripts/side/gen/EDL261213-thv.json 과 같고 가운데 상황 문장만 바꾼다.
# 12/18·12/20 교훈: 어두운 주황(불·등잔)·푸른·은청 밤은 지난 썸네일과 걸림 → 처음부터 초록·장밋빛·크림 흰빛·청록 바다·밀밭 금빛·라벤더로 주문.
THV_TAIL = (" Ancient Roman setting only: stone, wood, clay, bronze, wool. No modern objects, no modern furniture, no glass. Photorealistic cinematic film still, shallow depth of field. "
            "Composition for a horizontal 16:9 frame: the man is on the right side, his head and shoulders large, his face filling the right 40 percent of the frame with eyes in the upper third; "
            "the left 55 percent of the frame is a soft out-of-focus darker background with no objects and no people. Rich warm colours, crisp sharp detail on the skin and eyes, strong readable emotion on his face. No text, no letters, no logos.")
THV_TAIL_BRIGHT = THV_TAIL.replace("soft out-of-focus darker background", "soft out-of-focus bright sunlit background")
THUMBS = {
 f"{PFX}te_1": ("He stands at the foot of steep stone steps in a lush green garden, leaning on a plain wooden walking staff, looking up the steps and then toward the camera with a weary but determined, unbowed face, "
                "vivid fresh green leaves and dappled golden sunlight, emerald and gold colours." + THV_TAIL_BRIGHT),
 f"{PFX}te_2": ("He sits by an open stone window at rose-pink dawn holding a small clay bowl of herbal medicine in both hands, looking toward the camera with a tired, aching, contemplative face, "
                "soft rose-pink and peach light on his face." + THV_TAIL_BRIGHT),
 f"{PFX}te_3": ("He holds up his own wrinkled, veined old hands in front of him and looks at them with a moved, wistful, accepting face, "
                "high-key creamy white and soft gold daylight, almost no shadows." + THV_TAIL_BRIGHT),
 f"{PFX}te_4": ("He stands on a windy seaside cliff wrapped in his red cloak, one hand pressed to his chest, catching his breath with a strained but resolute face, "
                "bright teal sea and pale turquoise sky behind him, crisp clear daylight." + THV_TAIL_BRIGHT),
 f"{PFX}te_5": ("He stands in a golden wheat field in late afternoon leaning on a plain wooden staff, looking toward the camera with a gentle, strong, reassuring half-smile, "
                "warm yellow wheat and clear sky, bright golden-yellow sunlight, no orange fire." + THV_TAIL_BRIGHT),
 f"{PFX}te_6": ("He sits on a stone bench in a lavender-filled courtyard, rubbing one aching knee with his hand, looking toward the camera with a pained yet calm, dignified face, "
                "soft lavender and lilac light, bright and airy." + THV_TAIL_BRIGHT),
 # 12/21 thumbs 검사: 템플릿 구도가 같아 6장 대부분이 지난 썸네일(lf04·lf15·lf16)과 차 22 미만 → 흰 눈·하늘색·흰 모래처럼 아주 밝고 다른 색으로 4장 더
 f"{PFX}te_7": ("He stands in a snowy winter army camp wrapped tightly in his red cloak, snow falling, his breath visible, looking toward the camera with a tired, cold, aching but unbroken face, "
                "brilliant white snow and pale icy-white daylight everywhere, high-key, very bright." + THV_TAIL_BRIGHT),
 f"{PFX}te_8": ("He stands on a hilltop under a vast clear sky-blue sky, leaning on a plain wooden staff after a climb, catching his breath with a strained but quietly proud face, "
                "bright cool sky-blue and white clouds, crisp midday light." + THV_TAIL_BRIGHT),
 f"{PFX}te_9": ("He sits on white sand by a pale shallow sea, his hand resting on his aching knee, looking toward the camera with a calm, accepting, gentle face, "
                "bleached white sand and pale aqua water, extremely bright, high-key, almost white." + THV_TAIL_BRIGHT),
 f"{PFX}te_10": ("He sits under a blossoming almond tree in spring, holding a plain wooden staff across his knees, looking toward the camera with a softly wistful, warm face, "
                 "pale pink and white blossoms all around, very bright soft daylight." + THV_TAIL_BRIGHT),
}
REDO = {   # 12/21 격자: 등잔에 유리 갓·랜턴 · 현대식 손거울 · 사진 대신 사람이 누운 장면 · 현대식 붉은 트랙 · 모임 나이대(젊은 사람·아이 섞임)
 "lf18s_13b": f"a {LAMP}, alone on a rough stone table beside a rolled papyrus scroll in a quiet Roman room at evening, the open terracotta saucer clearly visible" + NOP,
 "lf18s_17b": "a round polished ancient bronze hand mirror with a short bronze handle, dull golden metal surface with no glass, lying on a marble table in a sunlit Roman hall" + NOP,
 "lf18s_20b": "close-up of a single small faded square colour photograph lying on a wooden table, the photo shows a young Korean hiker smiling on a rocky mountain summit, warm afternoon light" + NOP,
 "lf18s_21": "an old ancient Greek former wrestler about 70 with a white beard and a plain wool cloak, standing at the edge of a sandy dirt stadium track with grassy earth banks, looking down at his thin aged forearms with tears in his eyes, young runners in short tunics blurred far behind him, no painted lanes",
 "lf18s_21b": "a wide sunny ancient Greek stadium: a long plain sandy dirt running track between grassy earth embankments with a few stone seats, young runners in short tunics in the distance, no painted lanes, no modern track",
 "lf18s_25": "four grey-haired Korean friends all about 65 years old, two men and two women, around a cafe table covered with small pill organisers and pill packets, comparing medicines with tired, gloomy faces, warm indoor light, exactly four people, no young people",
 "lf18s_28": "four grey-haired Korean friends all about 65 years old, two men and two women, laughing together on a park bench in autumn sunshine, one of them showing a funny crayon drawing on paper, bright warm light, exactly four people, no children, no young people",
}
CROP = {"lf18r_13b": "lf18c_13b"}   # 12/21: 다시 만든 등잔 장면에도 왼쪽 위 랜턴 → 잘라 낸 사본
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
        json.dump({"requested": "2026-12-21T09:30", "note": "lf18 몸이 예전 같지 않을 때 7가지 · 황제 명일 첫 8줄 0.95 뒤 0.86", "tag": TAG, "keep": True,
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
