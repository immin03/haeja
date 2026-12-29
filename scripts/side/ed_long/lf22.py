"""롱폼 B 목록 낭독 lf22 (12/29 화 18:00) 「동창 모임만 다녀오면 마음이 쓰린 진짜 이유 | 명상록」
계획 ed_longform_plan 12/29 행: 8권 · '동창 모임 다녀와 남과 비교돼 마음이 쓰릴 때 7가지'(쇼츠 비교 1,287·1,058회 근거).
12/28 대표 결정: '~7가지'만 반복하지 않는다(앞 편 lf21 이 '7가지' 틀) → '진짜 이유' 틀, 항목 6개(이유 + 가라앉히는 법).
인용 절은 전부 장부에서 안 쓴 절: 8.7 12.2 7.52 8.11 8.43 8.21 7.34 12.8. 주인공 권 8권(앞 편 lf21 은 6권).
황제(명일) 한 목소리. 첫 8줄 속도 0.95 + 쉼 0.6초, 그 뒤 0.86 + 1.3초. 명상록·황제 소개 없음.
첫 20초 그림 4장(줄마다 한 장, 5~7초) · 검은 띠 없음(spec bar 0) · 자막 1.35 → 1.55.
항목마다 생활 장면(예를 들어 수준, 이름 없음): 현관에서 구두를 못 벗는 밤 · 단체방 크루즈 사진 · 아들 임원 자랑하던 친구의 속사정 ·
 주식·골프 잘하는 동창 · 전화 받으러 들락거리는 대표이사 동창 · 시시해 보이는 텃밭과 탁구 · 삼십 년 전 가장 잘나가던 동창.
실제 사례 — 기록된 일화 3개(앞 편들에 안 쓴 것):
 플루타르코스 『마음의 평정에 대하여』 — 사람들은 자기보다 나은 사람만 올려다보고, 자기 아래의 수많은 사람은 보지 않는다,
 에픽테토스 『엥케이리디온』 25 — 상추 한 단 값 한 오볼로스: 값을 낸 사람은 상추를, 안 낸 사람은 오볼로스를 가졌다,
 소크라테스가 시장에 늘어놓인 물건을 보며 '내게 필요 없는 것이 이렇게 많구나'(디오게네스 라에르티오스 2.25).
황제(e)와 현대 장면(m)은 한 화면에 섞지 않는다.

저장소 루트에서:
  python3 scripts/side/ed_long/lf22.py gen    → scripts/side/gen/EDL261229-lf22{e,s,q}.json(그림·썸네일) + voices_req.json(tag lf22)
  python3 scripts/side/ed_long/lf22.py spec   → spec_lf22.json
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
TAG = "lf22"
PFX = "lf22"
DAY = "261229"
EMPV = "tc_62d66c2d1523be99355fda02"   # 명일(황제) — 한 목소리
TEMPO = 0.86
GAP = 1.3
OPEN_N, OPEN_TEMPO, OPEN_GAP = 8, 0.95, 0.6   # 12/13 점검: 첫 30초에 절반이 나감 → 첫 8줄은 빠르고 촘촘하게
RETAKE = {"d038": 2, "d051": 2, "d003": 2}   # d003: 12/29 1차 렌더에서 1번 카드가 31.8초 → 3·4번째 줄을 한 줄로 합쳐 새로 녹음, d004 는 빼고(SKIP) 번호는 그대로   # 12/29 조각 검사: d038 소리 끌림 0.63초 · d051 끝소리 끌기 1.59초 → take 2·0.9
RETAKE_FILE = {}
SKIP = {"d004"}
VOICE_ONLY = {"d003"}   # 이번 녹음 요청만   # 녹음 번호를 그대로 두려고 줄은 남기고 렌더·검사에서만 뺀다
TITLE = "동창 모임만 다녀오면 마음이 쓰린 진짜 이유 | 명상록"
THESIS = "남과 비교돼 쓰린 것은 그의 한 장면과 내 전부를 견주고, 겉옷만 보고, 한 가지 앞선 것을 전부로 여기고, 그가 치른 값을 안 보고, 내 기쁨을 잊고, 모두 곧 지나간다는 걸 잊어서이니, 전부를 전부와 견주고 내 기쁨으로 돌아가라"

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

M = "a Korean man about 63 with neatly combed grey hair, clean-shaven, in a charcoal wool coat over a grey turtleneck"
MH = "a Korean man about 63 with neatly combed grey hair, clean-shaven, in a grey turtleneck"
WF = "a Korean woman about 61 with a short grey bob in a soft lavender cardigan"
F1 = "a Korean man about 63 with dyed black slicked-back hair and a broad confident grin, in a camel blazer"
F2 = "a Korean man about 63 with a round face, a short white crew cut and gold-rimmed glasses, in a dark green golf jacket"
F3 = "a Korean man about 63 with thinning grey hair and a tired face, in an expensive dark navy suit"
F4 = "a Korean man about 63 with a grey goatee and a flat cap, in a beige trench coat"
GRP = "five Korean men and women in their early sixties in smart casual clothes"

CARDS = {1: ("그의 한 장면과, 내 전부를 견주어서", "Compare all the parts together"),
         2: ("모임에서는 누구나, 겉옷만 보여 주어서", "Bared of the material vesture"),
         3: ("한 가지 앞선 것을, 전부 진 것으로 여겨서", "He is not more modest"),
         4: ("그가 치른 값은, 보지 않아서", "What is it in itself?"),
         5: ("내가 무엇을 좋아하는지, 잊어서", "Different things delight different people"),
         6: ("자랑도 부러움도, 곧 지나간다는 걸 잊어서", "Short-lived are the praiser and the praised")}

# (장면, 종류, [줄...], 선택: (나눌 줄 위치, 두 번째 장면, 종류)) 종류: e=황제(grok+ref, 로마) / r=로마 / g=그리스 / n=자연 / m=현대 / c=번호 카드
# 줄 끝 [권.절] = 화면 위 출처 표기. 한 줄 = 녹음 한 줄.
G = [
 # ── 0초: 생활 장면 + 얻는 것 — 12/28 대표: 첫 20초 그림 3~4장(줄마다 한 장)
 (f"{M} sitting alone on the low step of his apartment entrance hallway at night, one dress shoe half off, staring at the floor with a hollow, wistful, bitter face, a warm small ceiling light above", "m", [
  "예순셋, 동창 모임에서 돌아와 현관에 앉은 채, 한참 구두를 벗지 못하던 밤이 있으셨을 겁니다."]),
 (f"{M} walking slowly home alone along a quiet lamp-lit neighbourhood street at night, hands in his coat pockets, head slightly lowered, deep in thought", "m", [
  "남과 비교돼 쓰린 그 마음이 왜 생기는지, 진짜 이유 여섯 가지와, 가라앉히는 법을 짚어 드리겠습니다."]),
 (f"{GRP} laughing and talking around a long table at a lively Korean restaurant reunion dinner, {F1} at the centre raising his glass and talking proudly, warm evening light", "m", [
  "임원이 된 아들, 제주에 지은 집 얘기를 웃으며 듣고 온 밤, 내 사십 년이 갑자기 초라해 보입니다."]),
 (f"{MH} sitting alone on a sofa in a dim quiet living room at night, his coat thrown over the armrest, looking at an old framed family photo on the side table with a sad, self-doubting face, warm lamp light", "m", [
  "그런데 집에 와 앉으니, 내가 살아온 사십 년이 갑자기 초라해 보입니다."]),

 # ── 1. 그의 한 장면과 내 전부를 견주어서 [8.7] — 단체방 크루즈 사진 · 플루타르코스
 ("c1", "c", ["첫 번째 이유. 그의 가장 좋은 한 장면과, 내 삶 전부를 견주기 때문입니다."]),
 (f"{MH} lying awake in bed at midnight in a dark bedroom, his face lit softly by his phone screen, looking at it with a envious, sinking face, his wife asleep beside him", "m", [
  "예를 들어 밤 열두 시, 동창 단체방에 한 친구가 부부 크루즈 여행 사진을 올립니다.",
  "푸른 바다, 하얀 배, 환하게 웃는 두 사람. 나는 그 사진 한 장을, 내 지난 삶 전체와 나란히 놓습니다.",
  "그러고는 이불 속에서, 나는 그동안 뭘 했나, 하고 한숨을 쉽니다."],
  (2, "a large white cruise ship sailing on a bright turquoise sea under a clear blue sky in warm afternoon sun" + NOP, "n")),
 (f"{EMP} standing at a long wooden table in a sunlit Roman storehouse, weighing two heaps of grain on a bronze balance scale, looking at both sides with a careful, fair, thoughtful face, warm morning light", "e", [
  "황제는 이렇게 적었습니다.",
  "한 가지를 다른 한 가지와 견주어, 모든 점에서 같은지 따지지 말라. 한쪽의 모든 부분을 함께 모아, 다른 쪽의 모든 부분과 함께 견주어 보라. [8.7]",
  "사진 한 장은, 그 사람 일 년 가운데 가장 좋았던 하루입니다. 나는 그 하루를, 내 삼백육십오 일과 견주고 있습니다.",
  "그 사진에는, 배에 오르기 전 병원에서 보낸 몇 달도, 다녀와서 쌓인 걱정도 찍혀 있지 않습니다.",
  "견주는 것이 꼭 나쁜 것은 아닙니다. 다만 견주려면, 공평하게 견주어야 합니다."],
  (2, "a bronze balance scale with two shallow pans of golden grain on a worn wooden table in a sunlit Roman storehouse" + NOP, "r")),
 ("an ancient Greek writer about 60 with a neat grey beard and a kind thoughtful face, in a white wool himation, sitting at a stone table in a sunlit courtyard of a Greek town, holding a papyrus scroll and looking up as if speaking to a younger friend, bright daylight", "g", [
  "그리스의 플루타르코스는, 『마음의 평정에 대하여』라는 글에서 이런 이야기를 했습니다.",
  "사람들은 늘 자기보다 나은 사람만 올려다보고, 자기 아래에 있는 수많은 사람은 보지 않는다. 그래서 가진 것을 누리지 못한다.",
  "이천 년 전에도, 사람들은 남의 가장 좋은 한 장면을 올려다보며 속을 끓였습니다."],
  (2, "a quiet sunlit courtyard of an ancient Greek house with a stone table, a clay cup and a rolled scroll in the shade of a plane tree" + NOP, "g")),
 (f"{WF} and {MH} sitting side by side at a small kitchen table in bright morning light, sharing tea and looking through an old paper photo album together, both smiling warmly", "m", [
  "오늘 남의 사진이 부러우면, 그 사진에 안 찍힌 것까지 한 번 떠올려 보십시오.",
  "그리고 내 쪽도 한 장면만 꺼내 보십시오. 아이 졸업식 날, 첫 월급으로 부모님 내복을 사 드린 날. 내 삶에도, 그만한 사진은 있습니다.",
  "가장 좋은 장면은 가장 좋은 장면끼리, 전부는 전부끼리. 그러면 쓰린 마음이, 조금은 공평해집니다."]),

 # ── 2. 모임에서는 누구나 겉옷만 보여 주어서 [12.2] — 아들 임원 자랑하던 친구의 속사정
 ("c2", "c", ["두 번째 이유. 모임에서는 누구나, 겉옷만 보여 주기 때문입니다."]),
 (f"{F1} standing at a restaurant reunion table holding up his phone to show a photo, boasting loudly with a proud wide grin, the others clapping politely, warm evening light", "m", [
  "예를 들어 모임 내내, 아들이 임원이 됐다고 자랑하던 친구가 있습니다. 그날은 술값도 그 친구가 냈습니다.",
  "몇 달 뒤, 둘만 남은 자리에서 그 친구가 털어놓습니다. 사실 아들 얼굴 본 지가, 일 년이 넘었네.",
  "그 말을 듣고서야 알았습니다. 그날 내가 부러워한 것은, 그 친구의 겉옷이었다는 것을.",
  "그날 밤 나는, 그 친구의 가장 좋은 옷과, 내 낡은 속옷을 견주고 있었던 셈입니다."],
  (2, f"{F1} sitting alone at a quiet late-night pocha table under a plastic tent, his grin gone, staring into his glass with a lonely, heavy face, {M} sitting across from him listening kindly, warm dim light", "m")),
 (f"{EMP} standing in a sunlit marble hall of a Roman palace, watching richly dressed senators in fine purple-bordered togas pass by, his gaze calm and searching as if looking past their clothes into their hearts, warm afternoon light", "e", [
  "황제는 이렇게 적었습니다.",
  "신은 모든 사람의 마음을, 겉옷과 껍질과 때를 벗긴 채로 본다. 너도 이렇게 보는 버릇을 들이면, 많은 근심을 덜게 될 것이다. [12.2]",
  "그리고 이어서 적었습니다. 제 몸을 감싼 살덩이에도 매이지 않는 사람이, 옷이나 집이나 명성 같은 겉치레를 쫓아다닐 리 없다고.",
  "로마 원로원에는, 자줏빛 띠를 두른 사람들이 가득했습니다. 황제는 그 옷이 아니라, 그 옷 속의 마음을 보려 했습니다.",
  "동창 모임은, 사십 년 만에 꺼내 입은 가장 좋은 옷입니다. 누구도 그 자리에서, 밤잠 못 드는 얘기는 꺼내지 않습니다."],
  (3, "a sunlit marble colonnade of a Roman palace with long warm shadows, a folded purple-bordered wool toga resting on a stone bench" + NOP, "r")),
 (f"{M} and {F1} walking together along a quiet riverside path at dusk, talking openly, the friend smiling a small genuine smile, warm golden light", "m", [
  "다음 모임에서는, 누가 무엇을 이뤘는지 대신, 이렇게 한 번 물어보십시오. 요즘 잠은 잘 자나.",
  "겉옷 대신 속을 묻는 사람에게, 친구는 겉옷을 벗습니다. 그러면 부러움 대신, 우정이 남습니다.",
  "그리고 내 얘기도 하나 꺼내 보십시오. 요즘 나는 무릎이 시원찮네. 그 한마디가, 모임을 경쟁에서 안부로 바꿉니다."]),

 # ── 3. 한 가지 앞선 것을 전부 진 것으로 여겨서 [7.52] — 주식·골프 잘하는 동창
 ("c3", "c", ["세 번째 이유. 그가 앞선 한 가지를, 내가 전부 진 것으로 여기기 때문입니다."]),
 (f"{F2} swinging a golf club confidently on a bright green golf course fairway, laughing, while {M} in a light jacket watches from the side with a stiff, envious, forced smile, bright daylight", "m", [
  "예를 들어 주식으로 큰돈을 벌었다는 동창이 있습니다. 골프도 잘 치고, 말솜씨도 좋습니다.",
  "그 친구 앞에 서면, 나는 돈도, 운동도, 말도, 다 진 사람 같습니다.",
  "돌아오는 길에는, 내 인생 전체가 그 친구에게 진 것만 같습니다."],
  (2, "a bright empty green golf course fairway with a lone flag on the distant green under a clear sky in warm afternoon light" + NOP, "m")),
 (f"{EMP} standing at the edge of a sandy Roman wrestling ground in a sunlit palaestra, watching two young wrestlers grapple, his face calm, wise and gently amused, warm afternoon light", "e", [
  "황제는 이렇게 적었습니다.",
  "다른 이가 씨름에서 상대를 더 잘 넘어뜨릴 수는 있다. 그러나 그가 더 어울려 살 줄 알거나, 더 겸손하거나, 일어나는 모든 일에 더 잘 단련되어 있거나, 이웃의 허물에 더 너그러운 것은 아니다. [7.52]",
  "씨름에서 졌다고, 사람으로서 진 것은 아닙니다.",
  "그 친구가 앞선 것은, 돈을 불리는 솜씨 한 가지입니다. 그가 나보다 더 다정한 남편인지, 더 정직한 친구인지는, 아무도 재 보지 않았습니다.",
  "한 가지 솜씨로 사람 전체를 재면, 그 저울은 처음부터 기울어 있습니다."],
  (3, "an empty sunlit sandy wrestling ground of a Roman palaestra surrounded by a stone colonnade, footprints in the raked sand" + NOP, "r")),
 (f"{MH} sitting at his desk in a small cosy study in the evening, writing in a paper notebook with a pen, a gentle, quietly proud, reflective face, warm lamp light", "m", [
  "오늘 밤 공책을 펴고, 내가 지켜 온 것 하나를 적어 보십시오.",
  "사십 년을 한 직장에서 버틴 것, 아이 셋 학비를 다 댄 것, 아내와 한 약속을 지켜 온 것.",
  "남과 견주어 지는 것 말고, 내가 지켜서 이긴 것이, 누구에게나 하나는 있습니다.",
  "그 공책은, 다음 모임에 가기 전에 한 번 펴 보십시오."]),

 # ── 4. 그가 치른 값은 보지 않아서 [8.11] — 대표이사 동창 · 에픽테토스 상추
 ("c4", "c", ["네 번째 이유. 그 자리에 오르려고 그가 치른 값은, 보지 않기 때문입니다."]),
 (f"{F3} standing alone outside a restaurant entrance at night, talking anxiously on his phone with a tense, exhausted face, the warm glow of the reunion dinner behind him through the doorway", "m", [
  "예를 들어 큰 회사 대표가 된 동창이 있습니다. 모두가 부러워하는 자리입니다.",
  "그런데 그 친구는 모임 내내, 전화를 받으러 들락거립니다. 주말에도 쉰 적이 없고, 아내와 여행 한 번 제대로 가 본 적이 없답니다.",
  "그래도 나는 돌아와서, 그 친구의 자리만 부러워합니다."],
  (2, f"{F3} sitting alone in the back seat of a car at night, loosening his tie, eyes closed, head leaned back with a drained, lonely face, soft passing street light", "m")),
 (f"{EMP} standing in a sunlit Roman market street, holding a bundle of fresh green lettuce in one hand and a small bronze coin in the other, looking from one to the other with a wise, gently amused face, warm morning light", "e", [
  "황제는 무엇이든 부러워지면, 이렇게 따져 보라고 적었습니다.",
  "이것은 그 자체로 무엇인가. 무엇으로 이루어졌는가. 세상에서 무엇을 하고 있는가. 그리고 얼마나 오래 가는가. [8.11]",
  "그 질문에, 하나를 더 보탤 수 있습니다. 그것을 얻으려고, 무엇을 내주었는가.",
  "대표 자리는, 쉬지 못한 주말과 비어 있던 저녁 식탁으로 산 것입니다. 그 값까지 함께 보아야, 제대로 본 것입니다."],
  (2, "a sunlit stall in an ancient Roman market street with bundles of fresh green lettuce in a wicker basket and a few small bronze coins on the wooden counter" + NOP, "r")),
 ("an ancient Greek teacher about 60 with a lame leg leaning on a wooden staff, a long grey beard and a plain worn cloak, speaking warmly to a few young students on the stone steps of a sunlit Greek school, gesturing with an open hand, bright daylight", "g", [
  "황제가 젊어서부터 즐겨 읽은 에픽테토스는, 이렇게 가르쳤습니다.",
  "시장에서 상추 한 단이 한 오볼로스라고 하자. 누가 한 오볼로스를 내고 상추를 받아 갔다면, 값을 내지 않은 너는 그보다 못한 것이 아니다. 그가 상추를 가졌듯이, 너는 내지 않은 오볼로스를 가졌다.",
  "그는 이 말을, 잔치에 초대받지 못했다고 서운해하는 사람에게 했습니다. 그 초대의 값은, 주인 비위를 맞추는 일이었기 때문입니다. 『엥케이리디온』 스물다섯 번째 장의 이야기입니다."],
  (2, "the worn stone steps of a sunlit ancient Greek school courtyard with a wooden staff leaning against a column" + NOP, "g")),
 (f"{MH} and {WF} walking hand in hand through a quiet sunny autumn park on a weekday morning, relaxed and smiling, yellow ginkgo leaves on the path", "m", [
  "그 친구는 대표 자리를 가졌고, 나는 그 값을 내지 않은 평일 아침을 가졌습니다.",
  "오늘 부러운 것이 생기면, 네 가지를 물어보고, 마지막에 이것을 물어보십시오. 그 값을, 나는 치를 생각이 있었나.",
  "대개는 아니라는 답이 나옵니다. 그러면 부러움은, 내 오볼로스를 세는 마음으로 바뀝니다."]),

 # ── 5. 내가 무엇을 좋아하는지 잊어서 [8.43] — 시시해 보이는 텃밭·탁구 · 소크라테스 시장
 ("c5", "c", ["다섯 번째 이유. 내가 무엇을 좋아하는 사람인지, 잊어버렸기 때문입니다."]),
 (f"{MH} in a work cap kneeling in a small rooftop vegetable garden in morning light, holding a harvested cucumber but looking at it with a flat, joyless, distracted face, his phone on the edge of the planter", "m", [
  "예를 들어 아파트 옥상 텃밭에서, 오이 몇 개 따는 재미로 살던 분이 있습니다. 동네 탁구장에서 땀 흘리는 날도 좋았습니다.",
  "그런데 동창 모임을 다녀오면, 그 텃밭도 탁구도, 갑자기 시시해 보입니다.",
  "남들은 해외로 다니는데, 나는 고작 이거나 하고 있나, 하는 생각이 듭니다."],
  (2, "a small sunny rooftop vegetable garden in Korea with wooden planters of cucumbers, lettuce and chili plants, a watering can on the floor, bright morning light" + NOP, "m")),
 (f"{EMP} sitting peacefully on a low stone wall in a sunlit vineyard at the edge of a small Roman villa farm, holding a bunch of grapes and smiling softly with a content, unhurried face, warm golden afternoon light", "e", [
  "황제는 이렇게 적었습니다.",
  "사람마다 기뻐하는 것이 다르다. 내 기쁨은 내 마음의 중심을 건강하게 지키는 것이다. 어떤 사람에게서도, 사람에게 일어나는 어떤 일에서도 등 돌리지 않고, 모든 것을 반가운 눈으로 보고 받아들이며, 저마다 그 값어치대로 쓰는 것이다. [8.43]",
  "누군가는 바다 건너 여행에서 기쁨을 찾고, 누군가는 옥상 오이 한 개에서 기쁨을 찾습니다. 둘 다, 그 사람의 기쁨입니다.",
  "그런데 비교는, 남의 기쁨을 내 기쁨의 자리에 슬그머니 앉힙니다."],
  (2, "rows of a sunlit vineyard beside a low stone wall of a small Roman villa farm in warm golden afternoon light" + NOP, "r")),
 ("an ancient Greek philosopher about 65, short and stocky with a snub nose, a bald head and a bushy white beard, barefoot in a plain worn cloak, walking slowly through a crowded sunlit Athenian agora market full of pottery, fine cloth and silver cups on stalls, looking around with a cheerful, amused, contented face, bright daylight", "g", [
  "디오게네스 라에르티오스의 『철학자 열전』에는 소크라테스의 이야기가 나옵니다.",
  "소크라테스는 아테네 시장에 갈 때마다, 늘어놓인 비싼 물건들을 한참 둘러보고는 이렇게 말했습니다. 내게 필요 없는 것이, 이렇게나 많구나.",
  "남이 가진 것을 보면서, 자기가 무엇 없이도 잘 사는지를 헤아린 사람입니다.",
  "가진 것을 세는 대신, 없어도 되는 것을 세면, 마음이 가벼워집니다."],
  (2, "a crowded sunlit ancient Athenian agora market with stalls of painted pottery, folded fine cloth and silver cups under cloth awnings, no people in focus" + NOP, "g")),
 (f"{MH} in a sports shirt playing table tennis in a bright neighbourhood community table tennis hall, laughing heartily with sweat on his brow, a paddle in his hand, bright daylight", "m", [
  "모임 다녀온 다음 날에는, 일부러 내가 좋아하는 일을 하나 하십시오.",
  "텃밭에 물을 주고, 탁구장에 가서 한 판 치십시오. 그리고 땀을 닦으며 이렇게 말해 보십시오. 이게 내 재미지.",
  "내 기쁨의 자리를, 내가 다시 앉아 지키는 것입니다."]),

 # ── 6. 자랑도 부러움도 곧 지나간다는 걸 잊어서 [8.21][7.34] — 삼십 년 전 가장 잘나가던 동창
 ("c6", "c", ["여섯 번째 이유. 자랑도, 부러움도, 곧 지나간다는 걸 잊기 때문입니다."]),
 (f"{GRP} sitting around a reunion table looking together at a faded old group photo from their youth, laughing and pointing, {F4} among them shrugging with a modest smile, warm evening light", "m", [
  "예를 들어 삼십 년 전 동창 모임에서, 가장 잘나가던 친구가 있었습니다. 다들 그 친구 옆자리에 앉으려 했습니다.",
  "그런데 지금, 그 시절 그 친구 얘기를 꺼내는 사람은 아무도 없습니다.",
  "그때 그 친구를 부러워하며 잠을 설쳤던 내 마음도, 이제는 기억조차 희미합니다."],
  (2, "a faded old paper group photo of young Korean men and women from the 1990s lying on a wooden restaurant table beside a glass of barley tea, warm light" + NOP, "m")),
 (f"{EMP} standing alone at the crest of a wind-swept sand dune by the sea at sunset, watching fine sand blow over the ridge and cover the old tracks, his red cloak moving in the wind, his face serene and wise, golden light", "e", [
  "황제는 이렇게 적었습니다.",
  "칭찬하는 사람도 칭찬받는 사람도, 기억하는 사람도 기억되는 사람도, 모두 잠깐이다. 그것도 세상의 한 귀퉁이에서 일어나는 일이다. [8.21]",
  "그리고 또 적었습니다. 모래가 쌓이고 또 쌓여 먼저 쌓인 모래를 덮듯이, 삶에서도 앞선 일은 뒤에 오는 일에 곧 덮인다. [7.34]",
  "오늘 그 친구의 자랑도, 내 쓰린 마음도, 다음 모임쯤이면 새 이야기에 덮여 있을 것입니다.",
  "로마를 다스린 사람도, 자기 이름이 모래처럼 덮일 것을 알았습니다. 그래서 남의 이름에 마음을 오래 두지 않았습니다.",
  "곧 덮일 일에, 오늘 밤잠까지 내줄 까닭은 없습니다."],
  (3, "fine golden sand blowing over the ridge of a sand dune by the sea at sunset, softly covering old footprints" + NOP, "n")),
 (f"{M} and {F4} standing together at a bus stop after a reunion dinner at night, laughing warmly and patting each other on the shoulder, warm street light", "m", [
  "다음 모임에 갈 때는, 한 가지만 마음먹고 가십시오. 오늘은 성적표를 받으러 가는 게 아니라, 친구 얼굴을 보러 간다.",
  "그리고 잘된 친구에게는, 진심으로 한마디 건네십시오. 잘됐네, 고생 많았네. 축하는, 부러움을 녹이는 가장 빠른 약입니다.",
  "그렇게 가면, 돌아오는 길이 쓰리지 않고, 따뜻합니다."]),

 # ── 정리
 (f"{EMP} sitting on a stone bench in a quiet sunlit villa garden in the late afternoon, an open scroll resting on his knee, looking toward the viewer with a warm, patient, composed face", "e", [
  "여섯 가지 이유를 다시 짚어 보겠습니다.",
  "첫째, 그의 가장 좋은 한 장면과 내 삶 전부를 견주기 때문입니다. 둘째, 모임에서는 누구나 겉옷만 보여 주기 때문입니다.",
  "셋째, 그가 앞선 한 가지를 내가 전부 진 것으로 여기기 때문입니다. 넷째, 그가 치른 값은 보지 않기 때문입니다.",
  "다섯째, 내가 무엇을 좋아하는 사람인지 잊었기 때문입니다. 그리고 여섯째, 자랑도 부러움도 곧 지나간다는 걸 잊기 때문입니다."],
  (2, "a wide view of a peaceful sunlit Roman villa garden at golden hour with a stone bench, a fig tree and long soft shadows" + NOP, "r")),
 # ── 맺음
 (f"{EMP} standing in the doorway of a simple Roman stone house at dusk, a {LAMP} glowing on a niche beside him, looking out at the evening with a calm, kind, settled face, warm light", "e", [
  "황제는 이런 말도 남겼습니다. 누가 자기 근심의 원인인지 살펴보라. 아무도 남에게 방해받지 않으며, 모든 것은 생각이다. [12.8]",
  "비교로 쓰린 마음은, 친구가 준 것이 아니라, 돌아오는 길에 내가 만든 것입니다. 그러니 내가 내려놓을 수도 있습니다.",
  "친구가 잘된 것은, 친구의 몫입니다. 박수는 쳐 주되, 내 몫까지 내주지는 마십시오.",
  "여섯 가지를 다 기억하지 않으셔도 됩니다. 오늘 밤은 하나만 기억하십시오. 전부는 전부와 견주라.",
  "그러면 내 사십 년도, 결코 초라하지 않습니다."],
  (2, "the warm glowing doorway of a simple ancient Roman stone house at dusk with a small terracotta oil lamp on a niche, the sky deep blue" + NOP, "r")),
 (f"{MH} and {WF} sitting together at a cosy dinner table at home in warm evening light, eating a simple Korean home meal and laughing gently, peaceful and content", "m", [
  "오늘 모임에서 돌아왔다면, 구두를 벗고, 식구 얼굴부터 한 번 보십시오. 그게 내 삶의 전부 가운데, 가장 좋은 장면입니다."]),
]

ALT = {g: e[3] for g, e in enumerate(G, 1) if len(e) > 3}
G = [e[:3] for e in G]

# 썸네일 — 12/28 대표: t1 = 상황 속 황제 · t2 = 현대 인물(50~60대 실사 한 명) · t3 = 문구만. 밝기 상한 1.3.
# 황제 후보 4장: 지난 썸네일 색(사프란·은록·남색 횃불·장밋빛·구리·모래·이끼·청회색·버건디)과 다르게 — 짙은 청록 황혼·연한 밀밭 한낮·황토벽 등잔 밤·라일락 저녁 정원.
THV_TAIL = (" Ancient Roman setting only: stone, wood, clay, bronze, wool. No modern objects, no modern furniture, no glass. Photorealistic cinematic film still, shallow depth of field. "
            "Composition for a horizontal 16:9 frame: the man is on the right side, his head and shoulders large, his face filling the right 40 percent of the frame with eyes in the upper third; "
            "the left 55 percent of the frame is a soft out-of-focus darker background with no objects and no people. Rich warm colours, crisp sharp detail on the skin and eyes, strong readable emotion on his face. No text, no letters, no logos.")
THV_TAIL_BRIGHT = THV_TAIL.replace("soft out-of-focus darker background", "soft out-of-focus bright sunlit background")
THUMBS = {
 f"{PFX}te_1": ("He sits alone at an emptied banquet couch after a feast, holding a bronze wine cup and looking down into it with a wistful, quietly hurt, self-doubting face, then glancing toward the camera, "
                "deep teal twilight falling through the columns behind him." + THV_TAIL),
 f"{PFX}te_2": ("He stands at the roadside watching a rich official's gilded carriage pass by off-frame, looking toward the camera with a faint bittersweet, envious yet self-aware half-smile, "
                "pale golden wheat field in bright midday sun behind him." + THV_TAIL_BRIGHT),
 f"{PFX}te_3": ("He sits at night by a " + LAMP + ", his hand on his cheek, looking toward the camera with a tired, reflective, slightly sad face as if measuring his own life, "
                "warm ochre plaster wall and amber lamplight." + THV_TAIL),
 f"{PFX}te_4": ("He stands in a garden at dusk looking down at his own open weathered hands, then up toward the camera with a gentle, accepting, warm smile, "
                "soft lilac and lavender evening sky behind him." + THV_TAIL_BRIGHT),
}
TM_TAIL = (" Photorealistic cinematic portrait photo, present-day Korea. Composition for a horizontal 16:9 frame: the man is on the right side, his head and shoulders large, "
           "his face filling the right 40 percent of the frame with eyes in the upper third; the left 55 percent of the frame is a soft out-of-focus dark background with no objects and no people. "
           "Crisp sharp detail on the skin and eyes, strong readable emotion. No text, no letters, no logos, no phone, no money.")
THUMBS_M = {   # t2 후보 — 현대 인물(황제와 한 화면에 섞지 않음)
 f"{PFX}tm_1": "A Korean man about 63 with neatly combed grey hair, clean-shaven, in a charcoal wool coat, sitting alone in a dim apartment entrance at night after a reunion, looking toward the camera with a bitter, wistful, quietly hurt face, warm small ceiling light." + TM_TAIL,
 f"{PFX}tm_2": "A Korean man about 63 with neatly combed grey hair and a grey turtleneck, standing on a cold street at night after a reunion dinner, glancing back toward the camera with a forced smile that does not reach his sad eyes, deep blue night and warm orange street light." + TM_TAIL,
 f"{PFX}tm_3": "A Korean woman about 62 with a short grey bob and pearl earrings in a dark navy coat, sitting alone in a quiet taxi at night after a reunion, looking toward the camera with a lonely, envious, thoughtful face, soft passing amber street light." + TM_TAIL,
}
REDO = {   # 12/29 격자: 사구 위 황제가 떠 있는 듯 작음(e_30) · 시장 배경에 현대 옷차림 사람들(s_26b) · 옛 사진 대신 젊은이들이 앉아 있음(s_29b) · 아내가 젊어 보임(s_06)
 "lf22e_30": f"{EMP} standing firmly on the sandy crest of a low sea dune at sunset, seen from the waist up and close, fine golden sand blowing past his feet, his red cloak moving in the wind, looking at the drifting sand with a serene, wise face, golden light",
 "lf22s_26b": "the empty stalls of an ancient Athenian agora market at dawn before opening, painted clay pots, folded wool cloth and silver cups on wooden tables under linen awnings, stone colonnade behind. Empty scene with no people at all",
 "lf22s_29b": "close-up of one faded old printed paper group photograph with curled edges lying flat on a wooden restaurant table beside a glass of barley tea, the photo shows small blurry figures of a group of young people, warm light. Empty scene with no people at all",
 "lf22s_06": f"{MH} lying awake in bed at midnight in a dark bedroom, his face lit softly by his phone screen, looking at it with an envious, sinking face, beside him {WF} asleep with her eyes closed, both clearly in their sixties",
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
        json.dump({"requested": "2026-12-29T09:40", "note": "lf22 동창 모임 비교 진짜 이유 6가지 · 황제 명일 첫 8줄 0.95 뒤 0.86", "tag": TAG, "keep": True,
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
