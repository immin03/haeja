"""롱폼 B 목록 낭독 lf14 (12/14 17:30) 「노후가 막막할 때 버티는 7가지 | 명상록」
계획 ed_longform_plan 12/14 행: 5권 · '돈 걱정이 머리에서 떠나지 않을 때 7가지'(쇼츠 '돈 걱정' 1,517회 근거).
제목은 쇼츠 ep64「돈 걱정이 머리에서 떠나지 않는 진짜 이유」와 59% 비슷해 verse_pool title 에서 막힘 → 각도를 '노후'(50~60대의 돈 걱정)로 바꿔 통과.
인용 절은 전부 ed_verse_use 장부에서 안 쓴 절(verse_pool.py pool): 5.19 5.2 5.36 6.41 5.33 5.12 5.15 4.31 5.27. 주인공 권 5권(앞 편 lf13 는 3권).
황제(명일) 한 목소리. 12/13 점검: 첫 8줄은 속도 0.95 + 줄 사이 쉼 0.6초(줄별 tempo 는 voices_req, 쉼은 장면별 gap), 그 뒤 0.86 + 1.3초.
0초 생활 장면 한 줄 → 10초 안에 얻는 것 한 줄 → 25초 안에 1번 카드. 명상록·황제 소개 없음.
실제 사례 — 앞쪽 생활 장면('예를 들어', 이름 없는 보편 장면) 5개 + 기록된 일화 3개:
 에픽테토스의 쇠 등잔 — 도둑맞자 '내일은 흙 등잔을 구하면 된다, 사람은 가진 것만 잃는다'(아리아노스 『에픽테토스 담화록』 1.18.15),
 마르쿠스의 황실 살림 경매 — 북방 전쟁으로 국고가 비자 세금을 더 걷지 않고 트라야누스 광장에서 금잔·황후의 비단옷·보석을 두 달간 경매,
   뒤에 돌려주면 값을 되돌려 주되 강요하지 않음(『로마 황제 열전』 마르쿠스 17.4~5, 에우트로피우스 『로마사 개요』 8.13),
 세네카의 가난 연습 — 며칠을 정해 가장 거칠고 값싼 음식과 투박한 옷으로 지내며 '내가 두려워하던 것이 이것인가' 묻기(세네카 『루킬리우스에게 보낸 편지』 18.5~7).
황제(e)와 현대 장면(m)은 한 화면에 섞지 않는다.

저장소 루트에서:
  python3 scripts/side/ed_long/lf14.py gen    → scripts/side/gen/EDL261214-lf14{e,s}.json(그림·썸네일) + voices_req.json(tag lf14)
  python3 scripts/side/ed_long/lf14.py spec   → spec_lf14.json
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
TAG = "lf14"
PFX = "lf14"
DAY = "261214"
EMPV = "tc_62d66c2d1523be99355fda02"   # 명일(황제) — 한 목소리
TEMPO = 0.86
GAP = 1.3
OPEN_N, OPEN_TEMPO, OPEN_GAP = 8, 0.95, 0.6   # 12/13 점검: 첫 30초에 절반이 나감 → 첫 8줄은 빠르고 촘촘하게
RETAKE = {"d049": 2}   # 12/14 조각 검사: d049 끝소리 끌기 1.33초 → take 2 · 0.9
TITLE = "노후가 막막할 때 버티는 7가지 | 명상록"
THESIS = "통장의 숫자가 사람의 크기를 정하지 못하니, 밤의 계산을 멈추고 얼마면 충분한지 정한 뒤 할 줄 아는 일과 가진 몫으로 오늘을 살아라"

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
M = "a Korean man about 62 with short grey hair and a navy cardigan"
W = "a Korean woman about 60 with short permed dark hair and a beige knit top"

CARDS = {1: ("숫자보다 무서운 건 머릿속 계산이다", "The soul moves itself alone"),
         2: ("잃은 돈을 실제보다 키우지 마라", "Do not imagine this to be a damage"),
         3: ("얼마면 충분한지 정해 두라", "What then is sufficient?"),
         4: ("많이 가진다고 편해지지 않는다", "Through pure abundance"),
         5: ("살림이 줄어도 사람은 줄지 않는다", "The more patiently he endures the loss"),
         6: ("할 줄 아는 일에 기대라", "Love the art which thou hast learned"),
         7: ("가진 몫으로 사는 연습을 미리 하라", "Satisfied with that which is assigned")}

# (장면, 종류, [줄...], 선택: (나눌 줄 위치, 두 번째 장면, 종류)) 종류: e=황제(grok+ref, 로마) / r=로마 / g=그리스 / m=현대 / n=자연 / c=번호 카드
# 줄 끝 [권.절] = 화면 위 출처 표기. 한 줄 = 녹음 한 줄.
G = [
 # ── 0초: 생활 장면 한 컷 + 얻는 것 한 줄 (빠르게)
 (f"{M} sitting alone on a sofa in a quiet living room at night, an open bankbook resting on his knees, staring at it without moving, only a small warm table lamp on, a still, heavy face", "m", [
  "예순둘, 통장 잔고를 확인하고 불도 켜지 않은 채 한참을 앉아 있던 밤이 있으셨을 겁니다.",
  "그런 밤에 마음을 붙들어 줄 일곱 가지를, 황제가 직접 적은 문장과 실제 있었던 이야기로 짚어 드리겠습니다."]),

 # ── 1. 숫자보다 무서운 건 머릿속 계산이다 [5.19][5.2]
 ("c1", "c", ["첫 번째. 숫자보다 무서운 것은, 머릿속에서 불어나는 계산입니다."]),
 (f"{M} sitting up in bed in the dark early morning, a small notepad covered with handwritten numbers and a pen on the blanket, rubbing his forehead with one hand, soft dim warm bedside lamp light", "m", [
  "예를 들어 새벽 세 시에 눈이 떠져, 남은 돈을 남은 햇수로 나누는 계산을 몇 번이고 다시 해 봅니다.",
  "숫자는 어제와 똑같은데, 할 때마다 더 작아 보이고 가슴은 더 답답해집니다.",
  "머릿속 계산은 언제나 가장 나쁜 경우만 골라서 더합니다. 병이 나면, 집값이 떨어지면, 자식이 어려워지면.",
  "그런데 그 밤사이 통장에서 줄어든 돈은 한 푼도 없습니다. 줄어든 것은 마음의 여유뿐입니다."],
  (2, f"close-up of {M}'s hands holding a pen over a notepad full of crossed-out handwritten sums on a bed blanket at night, a bedside lamp glowing" + HANDS, "m")),
 (f"{EMP} reading a scroll by a {LAMP} on a wooden table inside a plain Roman army tent at night, a calm, steady, thoughtful face", "e", [
  "황제는 바로 이런 순간을 위해, 자기 자신에게 이렇게 적어 두었습니다.",
  "바깥의 일은 영혼에 조금도 닿지 못한다. 영혼을 돌리고 움직이는 것은 오직 영혼 자신이며, 스스로 내린 판단대로 눈앞의 일을 만들어 낸다. [5.19]"]),
 (f"{EMP} standing at the open flap of his army tent at dawn, looking out at a pale golden sky over a misty river valley, breathing out slowly with a relieved, clear face", "e", [
  "같은 숫자도 어떤 판단을 붙이느냐에 따라, 견딜 만한 형편이 되기도 하고 끝장난 인생처럼 보이기도 한다는 말입니다.",
  "그는 이렇게도 적었습니다. 괴롭고 어울리지 않는 생각을 밀어내고 지워 버린 뒤, 곧바로 온전한 평온 속에 머무는 것은 얼마나 쉬운가. [5.2]",
  "괴로운 생각이 떠오르는 것은 막을 수 없어도, 그 생각을 붙잡고 밤새 키울지는 내가 고를 수 있다는 말입니다."],
  (1, "a calm wide river valley at dawn with soft mist over the water and the first golden light on distant hills" + NOP, "n")),
 (f"{M} sitting at his kitchen table in the bright morning, writing a few numbers on one sheet of paper with a pen, a cup of tea beside him, a calm, businesslike face, sunlight from the window", "m", [
  "오늘 할 일은 하나입니다. 돈 계산은 낮에, 한 번만, 종이에 적어서 하십시오.",
  "밤에 같은 계산이 다시 떠오르면, 이건 이미 낮에 끝낸 계산이라고 소리 내어 말하고 눈을 감으십시오.",
  "낮에 종이에 적은 숫자는 생각보다 정직하고, 밤에 머릿속에서 굴린 숫자는 생각보다 부풀어 있습니다."]),

 # ── 2. 잃은 돈을 실제보다 키우지 마라 [5.36][6.41]
 ("c2", "c", ["두 번째. 잃은 돈을, 실제보다 크게 키우지 마십시오."]),
 (f"{W} sitting at a dining table holding a printed statement with one hand over her mouth, her husband about 63 beside her looking away out of the window with a tired face, soft afternoon light", "m", [
  "예를 들어 노후 자금이라 믿고 넣어 둔 돈이 반 토막이 났거나, 자식 사업에 보태 준 돈을 영영 돌려받지 못하게 되었습니다.",
  "그 일을 떠올릴 때마다 그 돈만 있었으면 하는 생각이 끝없이 이어지고, 권한 사람도 받아 간 자식도 원망스러워집니다.",
  "잃은 것은 돈인데, 어느새 잠과 입맛과 가족 사이의 웃음까지 함께 잃고 있습니다."],
  (1, f"{W} standing alone by a window in the late afternoon with her arms folded, looking out with a bitter, resentful face, warm light", "m")),
 ("an old Greek philosopher with a grey beard and a slight limp, in a plain undyed wool cloak, standing in the doorway of a small bare stone house at dawn, looking at an empty wall niche beside a small household shrine, a calm, almost amused face", "g", [
  "노예 출신의 철학자 에픽테토스는, 집 안 신단 곁에 두었던 쇠 등잔을 도둑맞은 적이 있습니다.",
  "문간에서 소리를 듣고 달려가 보니, 등잔은 이미 사라진 뒤였습니다.",
  "그때 그는 이렇게 생각했다고 직접 말합니다. 내일은 흙으로 빚은 등잔을 하나 구하면 된다. 사람은 자기가 가진 것만 잃을 뿐이다.",
  "제자 아리아노스가 스승의 말을 받아 적은 『담화록』에 남은 이야기입니다."],
  (2, "a simple clay oil lamp with a tiny flame placed in a small stone wall niche beside a household shrine in a bare ancient Greek room at dawn" + NOP, "g")),
 (f"{EMP} sitting on a stone bench in a sunlit Roman courtyard, watching a small boy in a wool tunic spin a wooden top on the stone floor, a gentle, wise smile", "e", [
  "황제는 손해를 대하는 마음을 이렇게 적었습니다.",
  "남이 대수롭지 않은 것을 잃었다고 해서, 그것을 큰 해라고 여기지 마라. 그것은 나쁜 버릇이다. [5.36]",
  "길러 준 아이의 팽이를 떠나면서 돌려 달라 하던 노인처럼, 그것이 팽이일 뿐임을 기억하라.",
  "남의 손해를 두고도 그렇게 말했으니, 내 손해 앞에서는 더더욱 팽이를 팽이로 보라는 뜻입니다."],
  (1, "a small wooden spinning top resting on a worn stone floor of a sunlit Roman courtyard, long soft shadows" + NOP, "r")),
 (f"{EMP} standing alone in a stone colonnade at dusk, one hand resting on a column, looking down with a sober, reflective face", "e", [
  "그리고 경고했습니다. 내 힘 밖의 것을 좋다 나쁘다 정해 두면, 그것을 잃었을 때 반드시 하늘을 탓하고 사람을 미워하게 된다. [6.41]",
  "돈을 잃은 아픔에 원망까지 얹으면, 손해는 두 배가 된다는 말입니다.",
  "에픽테토스가 등잔 하나를 잃고 정말로 등잔 하나만 잃은 것도, 바로 이 이치를 알았기 때문입니다."]),
 (f"{W} sitting on a park bench in the morning among autumn trees, closing a small notebook on her lap and looking up with a calm, settled face, bright soft light", "m", [
  "오늘은 잃은 돈에 붙여 둔 이름을 바꿔 보십시오. 내 인생을 망친 돈이 아니라, 이미 치르고 지나간 값이라고.",
  "원망을 내려놓는 순간, 남은 돈과 곁에 남은 사람이 비로소 눈에 들어옵니다."]),

 # ── 3. 얼마면 충분한지 정해 두라 [5.33]
 ("c3", "c", ["세 번째. 얼마면 충분한지, 숫자로 정해 두십시오."]),
 (f"{M} at a restaurant table with old friends of the same age in the evening, the others laughing and showing each other travel photos on their phones, he smiles politely but glances down at his plate, warm restaurant light", "m", [
  "예를 들어 동창 모임에 나가면, 누구는 해외여행을 다녀왔고 누구는 넓은 집으로 옮겼다는 이야기가 오갑니다.",
  "돌아오는 길에는 내 형편이 갑자기 초라해 보이고, 얼마가 있어야 마음이 놓일지 끝이 보이지 않습니다.",
  "기준이 없으면, 아무리 모아도 남의 숫자가 늘 내 숫자보다 커 보입니다.",
  "그리고 그 초라함은 집에 돌아와서도, 괜히 가족에게 날 선 말로 새어 나옵니다."],
  (1, f"{M} walking home alone on a quiet street at night after dinner, hands in his coat pockets, a thoughtful, slightly deflated face, warm street lights", "m")),
 (f"{EMP} sitting on a low stone wall on a hill above Rome at sunset, the city glowing gold below, his hands resting on his knees, a quiet, searching face", "e", [
  "황제는 스스로에게 이렇게 물었습니다.",
  "그때가 올 때까지 무엇이면 충분한가. 신들을 공경하고, 사람들에게 좋은 일을 하고, 참고 절제하는 것 말고 무엇이 더 있겠는가. [5.33]",
  "그리고 이 가엾은 살과 숨 너머의 모든 것은, 내 것도 아니고 내 힘 안에 있지도 않다는 것을 기억하라.",
  "충분함은 통장의 끝자리가 아니라, 내가 정한 기준에서 시작된다는 말입니다.",
  "황제가 꼽은 충분함의 목록에는, 돈이 단 한 글자도 들어 있지 않습니다."],
  (2, "the city of ancient Rome at sunset seen from a hill, temples and red-tiled roofs glowing gold, soft haze" + NOP, "r")),
 (f"an older Korean couple about 62 sitting together at their kitchen table in the morning, writing a short list on one sheet of paper, the wife pointing at a line with a small smile, bright window light", "m", [
  "오늘은 한 달을 사는 데 꼭 필요한 돈을, 먹고 자고 약 사는 데 드는 것만 따로 적어 보십시오.",
  "그 숫자 하나가, 막연하던 두려움에 처음으로 테두리를 그어 줍니다.",
  "그리고 그 숫자를 넘는 돈은, 불안해할 돈이 아니라 고마운 여유라고 불러 주십시오."]),

 # ── 4. 많이 가진다고 편해지지 않는다 [5.12]
 ("c4", "c", ["네 번째. 많이 가진다고, 마음이 편해지지는 않습니다."]),
 (f"an older Korean couple about 65 standing in a large half-empty apartment living room among stacked moving boxes, looking around with a mix of relief and nostalgia, bright daylight", "m", [
  "예를 들어 자식들 다 키우고 둘만 남았는데, 넓은 집의 관리비와 세금은 해마다 무거워집니다.",
  "팔면 형편이 어려워졌다고 볼까 봐 몇 해를 버티다가, 결국 작은 집으로 옮기는 부부가 있습니다.",
  "막상 옮기고 나면, 청소는 금방 끝나고 남은 돈으로 숨이 트였다는 말을 많이 합니다.",
  "넓은 집이 주던 것은 편안함이 아니라, 남들 보기에 괜찮다는 체면이었다는 것을 그제야 알게 됩니다."],
  (2, "an older Korean couple about 65 drinking tea on the small balcony of a cosy little apartment in the morning sun, laughing together, plants around them", "m")),
 (f"{EMP} walking slowly through a crowded palace storeroom packed with gilded couches, stacked bronze vessels and chests of silk, looking around with a wry, slightly amused face, light from a high window", "e", [
  "황제는 사람들이 좋다고 여기는 재물과 사치를 두고, 한 희극 작가의 농담을 옮겨 적었습니다.",
  "가진 것이 너무 많아서, 정작 제 몸 하나 편히 둘 곳이 없다. [5.12]",
  "그리고 물었습니다. 이런 농담이 꼭 들어맞는 것들을, 과연 좋은 것이라 부를 수 있겠느냐고.",
  "참으로 좋은 것은 지혜와 절제와 정의와 용기라고, 그는 같은 글에서 분명히 적었습니다."],
  (2, "a cluttered ancient Roman storeroom crammed with gilded couches, bronze vessels, rolled carpets and wooden chests, dust in a shaft of light" + NOP, "r")),
 (f"{W} in a bright tidy living room in the morning, folding an old winter coat into a cardboard box to give away, a light, refreshed smile", "m", [
  "오늘은 집 안에서 일 년 넘게 손대지 않은 물건 하나를 골라, 필요한 사람에게 주거나 정리해 보십시오.",
  "덜어 낸 자리만큼, 지키고 신경 써야 할 것도 함께 줄어듭니다.",
  "그리고 그 빈자리를 보며, 이것 없이도 나는 잘 지낸다고 한 번 소리 내어 말해 보십시오."]),

 # ── 5. 살림이 줄어도 사람은 줄지 않는다 [5.15] — 황실 살림 경매
 ("c5", "c", ["다섯 번째. 살림이 줄어도, 사람이 줄지는 않습니다."]),
 ("a busy public auction in a sunlit Roman forum with tall marble columns, an auctioneer on a wooden platform holding up a golden cup, tables of silk robes embroidered with gold thread, jewelled bronze boxes and gilded furniture, a crowd of citizens in togas bidding with raised hands", "r", [
  "북방의 긴 전쟁으로 로마의 국고가 바닥났을 때였습니다.",
  "황제는 속주 백성들에게 세금을 더 물리는 대신, 트라야누스 광장에서 황실의 살림을 경매에 내놓았습니다.",
  "금잔과 귀한 그릇들, 황후의 비단옷과 금실로 수놓은 옷, 보석까지 내놓았고, 경매는 두 달 동안 이어졌다고 합니다."],
  (2, "close-up of a table at a Roman auction with folded silk robes embroidered with gold thread, a golden cup and a small open box of jewels in bright sunlight, hands of bidders reaching" + HANDS, "r")),
 (f"{EMP} standing at the edge of a sunlit Roman forum in a plain cloak, watching palace furniture being carried away by porters, a calm, unbothered, dignified face", "e", [
  "전쟁이 끝난 뒤 그는, 산 물건을 돌려주면 값을 되돌려 주겠다고 알렸습니다.",
  "그러나 돌려주지 않은 사람에게는 아무것도 강요하지 않았습니다. 『로마 황제 열전』과 에우트로피우스의 『로마사 개요』에 남은 기록입니다."]),
 (f"{EMP} sitting in a plain, almost empty stone room with only a wooden table and a stool, reading a scroll in clear morning light, a serene face", "e", [
  "그 선택 뒤에는 이런 생각이 있었습니다.",
  "사람으로서 사람에게 속하지 않는 것들은, 그 사람의 것이라 부를 수 없다. [5.15]",
  "그런 것을 덜 가지거나 빼앗기고도, 담담히 견딜수록, 그만큼 더 나은 사람이다.",
  "황제에게 금잔과 비단옷은 잠시 맡아 둔 물건이었을 뿐, 그 사람 자체는 아니었다는 뜻입니다."],
  (1, "a bare stone room in a Roman house with a single wooden table, a stool and one rolled scroll lit by a shaft of morning sun" + NOP, "r")),
 (f"{M} sitting on a bench in a small apartment playground in the afternoon, his little granddaughter about 6 leaning on his knee laughing as he ties her shoe, a warm, gentle smile, bright sunlight", "m", [
  "오늘은 내가 가진 것 말고, 내가 어떤 사람인지를 세 줄로 적어 보십시오.",
  "약속을 지키는 사람, 손주에게 다정한 사람, 이웃에게 먼저 인사하는 사람. 그 목록은 어떤 불경기에도 반 토막 나지 않습니다.",
  "살림은 형편에 따라 늘고 줄지만, 그런 사람됨은 나이가 들수록 오히려 깊어집니다."]),

 # ── 6. 할 줄 아는 일에 기대라 [4.31]
 ("c6", "c", ["여섯 번째. 할 줄 아는 일에, 기대십시오."]),
 (f"{M} wearing a canvas work apron, fixing a wobbly wooden chair with a screwdriver in a small neighbourhood repair corner, focused and content, warm afternoon sunlight", "m", [
  "예를 들어 평생 다닌 회사를 나오고 나니, 내세울 것이 없다는 생각에 사람 만나는 일까지 꺼려집니다.",
  "그런데 이웃의 고장 난 의자나 문고리를 하나둘 고쳐 주다 보면, 작은 일거리가 생기기도 합니다.",
  "그렇게 들어오는 돈은 크지 않아도, 내 손이 아직 쓸모 있다는 느낌이 하루를 단단히 붙잡아 줍니다."],
  (1, f"{M} handing a repaired wooden chair back to a smiling neighbour woman at an apartment doorway, both laughing, bright daylight", "m")),
 (f"{EMP} standing in a small Roman carpenter's workshop with wood shavings on the floor, watching an old craftsman plane a wooden board, a warm, respectful smile, afternoon sun through the open door", "e", [
  "황제는 아무리 작은 기술이라도 그것을 아끼라고 적었습니다.",
  "네가 배운 기술을, 그것이 아무리 보잘것없어도 사랑하고, 그것으로 만족하라. [4.31]",
  "남은 삶은, 가진 모든 것을 온 마음으로 신들께 맡긴 사람처럼 지나가라. 누구의 폭군도 되지 말고, 누구의 노예도 되지 마라.",
  "돈 때문에 누구에게 매이지도, 누구를 휘두르지도 않는 삶. 그것이 할 줄 아는 일 하나가 주는 자유입니다."],
  (2, "close-up of an old Roman craftsman's weathered hands guiding a wooden plane along a board, curls of wood shavings, warm sunlight" + HANDS, "r")),
 (f"{W} sitting at a sunny window table writing in a small notebook with a pencil, pausing to think with a pleased, hopeful face, bright morning light", "m", [
  "오늘은 남들이 나에게 자주 부탁했던 일이 무엇이었는지, 세 가지만 떠올려 적어 보십시오.",
  "그 안에, 앞으로 기댈 수 있는 작은 기술이 숨어 있을지 모릅니다.",
  "작은 기술은 돈만 벌어 주는 것이 아니라, 아침에 일어날 이유를 하나 더 만들어 줍니다."]),

 # ── 7. 가진 몫으로 사는 연습을 미리 하라 [5.27] — 세네카의 가난 연습
 ("c7", "c", ["일곱 번째. 가진 몫으로 사는 연습을, 미리 해 두십시오."]),
 ("an elderly Roman philosopher with a bald head and a short white beard, in a coarse rough brown wool tunic, sitting on a plain wooden stool and eating dry bread from a clay bowl in a bare stone room, morning light, a calm, curious face", "r", [
  "황제보다 한 세기 앞서 산 로마의 철학자 세네카는, 친구에게 보낸 편지에서 이상한 연습을 권했습니다.",
  "며칠을 정해, 가장 거칠고 값싼 음식과 투박한 옷으로만 지내 보라는 것이었습니다.",
  "그는 부유한 사람이었지만, 넉넉하고 걱정 없을 때 미리 마음을 단련해 두어야 어려운 날이 와도 놀라지 않는다고 보았습니다.",
  "그리고 그동안 스스로에게 이렇게 물으라고 했습니다. 내가 그토록 두려워하던 것이, 바로 이것이었나.",
  "세네카가 『루킬리우스에게 보낸 편지』의 열여덟 번째 편지에 남긴 말입니다."],
  (2, "a rough clay bowl with a piece of dry bread, a cup of water and a coarse folded wool cloak on a plain wooden table in a bare Roman room, morning light" + NOP, "r")),
 (f"{EMP} sitting on a stone step outside his army tent at dawn, breaking a piece of plain bread from a clay bowl, a peaceful, content face, first golden sunlight", "e", [
  "황제는 자기에게 주어진 몫에 만족하는 삶을, 신들과 함께 사는 삶이라고 불렀습니다.",
  "신들과 함께 산다는 것은, 자기에게 나누어 준 몫에 영혼이 만족하고 있음을 늘 보여 주는 것이다. [5.27]",
  "그 몫이 많은지 적은지는 묻지 않았습니다. 주어진 것에 만족하는 영혼, 그것을 그는 가장 귀하게 여겼습니다.",
  "두려움은 겪어 보지 않은 가난 앞에서 가장 크고, 한 번 미리 살아 본 소박함 앞에서는 놀랄 만큼 작아집니다."]),
 (f"{W} and her husband about 63 eating a simple home meal of rice, soup and kimchi at a small table in the evening, smiling at each other, warm light", "m", [
  "이번 주에 하루를 정해, 가장 소박한 밥상과 돈 들지 않는 산책만으로 지내 보십시오.",
  "그리고 저녁에 스스로에게 물어보십시오. 내가 그토록 두려워하던 것이, 바로 이것이었나.",
  "생각보다 견딜 만하다는 것을 몸으로 한 번 알고 나면, 밤의 계산도 한결 조용해집니다."],
  (1, f"an older Korean couple about 63 walking slowly along a riverside path at sunset, arm in arm, a peaceful, relaxed face, golden light", "m")),

 # ── 정리
 (f"{EMP} standing on a palace terrace in the late afternoon, a rolled scroll in one hand, looking out over the city with a composed, kindly face", "e", [
  "일곱 가지를 다시 짚어 보겠습니다.",
  "첫째, 숫자보다 무서운 것은 머릿속 계산이니, 계산은 낮에 한 번만 하십시오. 둘째, 잃은 돈을 실제보다 키우지 마십시오.",
  "셋째, 얼마면 충분한지 숫자로 정해 두십시오. 넷째, 많이 가진다고 마음이 편해지지는 않습니다.",
  "다섯째, 살림이 줄어도 사람은 줄지 않습니다. 여섯째, 할 줄 아는 일에 기대십시오.",
  "일곱째, 가진 몫으로 사는 연습을 미리 해 두십시오."],
  (3, "a quiet Roman garden at golden afternoon with cypress trees, a stone bench and a small fountain" + NOP, "r")),
 # ── 맺음
 (f"{EMP} standing at a window of a stone room at night beside a {LAMP}, looking out at the stars with a calm, peaceful face", "e", [
  "황제는 황실의 금잔을 내놓던 날에도, 자기 자신은 하나도 내놓지 않았습니다.",
  "가진 것이 줄어드는 날에도, 지켜야 할 나는 그대로 남아 있습니다.",
  "노후가 막막한 밤에도, 통장의 숫자가 당신이라는 사람의 크기를 정하지는 못합니다.",
  "오늘 밤에는 계산을 내려놓고, 내일 아침에 할 일 하나만 정한 채 편히 주무시기 바랍니다."]),
]
ALT = {g: e[3] for g, e in enumerate(G, 1) if len(e) > 3}
G = [e[:3] for e in G]

# 썸네일 3장 — 모두 황제(그 편 상황 속). 프롬프트 머리말·꼬리말은 scripts/side/gen/EDL261213-thv.json 과 같고 가운데 상황 문장만 바꾼다.
# 지난 편(lf06~lf13 e1): 금화 주머니 밀어냄·빗속·별밤·두루마리 등 → 오늘은 밤 동전 세기 / 노을 경매장 / 새벽 소박한 빵.
THV_TAIL = (" Ancient Roman setting only: stone, wood, clay, bronze, wool. No modern objects, no modern furniture, no glass. Photorealistic cinematic film still, shallow depth of field. "
            "Composition for a horizontal 16:9 frame: the man is on the right side, his head and shoulders large, his face filling the right 40 percent of the frame with eyes in the upper third; "
            "the left 55 percent of the frame is a soft out-of-focus darker background with no objects and no people. Rich warm colours, crisp sharp detail on the skin and eyes, strong readable emotion on his face. No text, no letters, no logos.")
THUMBS = {
 f"{PFX}te_1": "He sits at a rough wooden table late at night and counts a few small bronze coins in his open palm, a " + LAMP + " beside him lighting his face from below, "
               "brows drawn together and lips pressed tight with a heavy, worried, anxious expression." + THV_TAIL,
 f"{PFX}te_2": "He stands in a Roman forum at sunset in front of a blurred table of golden cups and silk robes being auctioned off, looking straight at the camera with a firm, unshaken, "
               "almost defiant calm, jaw set, warm orange sunset light on one side of his face." + THV_TAIL,
 f"{PFX}te_3": "He sits on a stone step at dawn holding a piece of plain bread over a simple clay bowl, a gentle, peaceful, relieved half-smile with softened eyes, "
               "pale golden morning light on his face and soft blue shadow." + THV_TAIL,
}
THV_TAIL_BRIGHT = THV_TAIL.replace("soft out-of-focus darker background", "soft out-of-focus bright sunlit background")
# 12/14 thumbs 검사: 세 장 모두 어두워 구도·색감이 같다고 실패 → 2·3번을 노을·밝은 아침 빛으로 다시
THUMBS[f"{PFX}te_2b"] = ("He stands outdoors in a sunlit Roman forum in strong late-afternoon sunset light, behind him a blurred auction table of golden cups and silk robes under a vivid orange and gold sky, "
                        "looking straight at the camera with a firm, unshaken, dignified calm, jaw set. Bright, high-key, vivid warm orange and gold colours, sun on his face." + THV_TAIL_BRIGHT)
THUMBS[f"{PFX}te_3b"] = ("He sits outdoors on a white stone step in bright early-morning sunshine, a clear pale blue sky and sunlit white stone walls behind him, holding a piece of plain bread over a simple clay bowl, "
                        "a gentle, peaceful, relieved smile with softened eyes. Bright, high-key, airy daylight, soft blue, white and cream colours." + THV_TAIL_BRIGHT)
REDO = {"lf14s_19b": "a cluttered ancient Roman storeroom crammed with stacked bronze vessels, clay amphorae, carved wooden chests and rolled wool rugs, dust floating in a shaft of light from a high window, no couches, no sofas" + NOP}   # 12/14 격자: 현대식 가죽 소파가 보여 다시
CROP = {"lf14r_19b": "lf14r_19c"}   # 12/14 다시 만든 창고 그림 왼쪽 위 창(유리처럼 보임)을 잘라 냄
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
        json.dump(J, open(os.path.join(gd, f"EDL{DAY}-lf14{sys.argv[3] if len(sys.argv) > 3 else 'r'}.json"), "w"), ensure_ascii=False, indent=1)
        print(f"다시 만들 그림 {len(J)}장"); return
    if len(sys.argv) <= 2 or sys.argv[2] == "img":
        json.dump(E_, open(os.path.join(gd, f"EDL{DAY}-lf14e.json"), "w"), ensure_ascii=False, indent=1)
        json.dump(S_ + T_, open(os.path.join(gd, f"EDL{DAY}-lf14s.json"), "w"), ensure_ascii=False, indent=1)
    if len(sys.argv) <= 2 or sys.argv[2] == "voice":
        V = []
        for r in R_:
            rt = r["k"] in RETAKE
            V.append({"name": r["k"], "id": EMPV, "line": r["text"], "emotion": "tonedown",
                      "tempo": 0.9 if rt else (OPEN_TEMPO if r["n"] <= OPEN_N else TEMPO), **({"take": RETAKE[r["k"]]} if rt else {})})
        json.dump({"requested": "2026-12-14T09:40", "note": "lf14 노후가 막막할 때 7가지 · 황제 명일 첫 8줄 0.95 뒤 0.86", "tag": TAG, "keep": True,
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
         "id": "edl_lf14", "voice_dir": f"social/side/voice_samples/{TAG}", "voice_files": vf, "subs": subs,
         "monologue_voices": [r["k"] for r in R_], "music": mus, "shots": shots, "cast_voices": []}
    json.dump(S, open(os.path.join(HERE, "spec_lf14.json"), "w"), ensure_ascii=False, indent=1)
    print(f"장면 {n}개")


if __name__ == "__main__":
    {"gen": gen, "spec": spec}[sys.argv[1]]()
