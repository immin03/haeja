"""롱폼 형식 실험 B — N가지 목록형 (lf04, 12/3 17:30) 「나이 들수록 곁에 두면 안 되는 사람 7가지 | 명상록」
계획 LONGFORM-5FORMAT-PLAN-2026-11-30 의 B. 해설 건석 + 명상록 인용은 황제(명일). 번호 카드(1~7) + 실사 장면.
각 항목 = 생활 장면(현대, 50~60대 한국인) + 명상록 한 구절(권·절, 황제 장면은 로마 배경에 황제 혼자).
적용 규칙(12/1 대표): 인트로 짧게·본론부터(첫 30초 안에 본론), 속도 0.86 + 쉼 1.3초, 황제는 기준 얼굴(ref),
황제와 현대인 한 화면에 섞지 않기, 로마 장면에 현대 물건 금지, 실사·밝고 따뜻하게, 썸네일은 이번 편 새 장면 3종.

저장소 루트에서:
  python3 scripts/side/ed_long/lf04.py gen    → scripts/side/gen/EDL261203-lf04{m,a,b}.json(그림) + voices_req.json(tag lf04)
  python3 scripts/side/ed_long/lf04.py spec   → spec_lf04.json
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
TAG = "lf04"
NARR = "tc_6731b2e0855f351b98d30c48"   # 건석(해설)
EMPV = "tc_62d66c2d1523be99355fda02"   # 명일(황제) — 명상록 인용 줄
TEMPO = 0.86
RETAKE = {k: 2 for k in "d006 d007 d008 d009 d012 d042 d046 d066 d072 d085 d092 d093 d097 d098 d110 d117 d125 d126".split()}
RETAKE.update({k: 3 for k in "d007 d072 d098 d110 d117".split()})
RETAKE.update({"d029": 2, "d115": 2})   # 12/3 완성본 음성 관문: 완성본 대조 상관 0.797·0.799(기준 0.80) → 새 테이크   # 2·3차 검사에도 남은 5줄 → 문장을 바꿔 새로 녹음   # 12/3 녹음 직후 음성 관문 조각 검사: 소리 끌림·끝소리 끌기 18줄 → 새 테이크, 이 줄만 0.9
TITLE = "나이 들수록 곁에 두면 안 되는 사람 7가지 | 명상록"

ROMAN = ("Photorealistic cinematic film still, warm soft natural light, gentle amber and cream tones, medium contrast, bright, not dark, "
         "shallow depth of field, 35mm film look with subtle grain, horizontal 16:9, subject in the middle of the frame. "
         "Ancient Roman, stone walls, clay oil lamp, wood, bronze, wool. No modern objects, no modern furniture, no glass, "
         "no text, no letters, no readable writing, no logos.")
MODERN = ("Photorealistic cinematic film still, bright warm natural light, gentle amber and cream tones, clear faces, medium contrast, not dark, "
          "shallow depth of field, 35mm film look with subtle grain, horizontal 16:9, subject in the middle of the frame, contemporary Korea. "
          "No ancient or Roman elements, no text, no letters, no readable screens, no logos.")
NATURE = ("Photorealistic cinematic film still of a timeless natural landscape, bright warm natural light, gentle amber and cream tones, not dark, "
          "35mm film look with subtle grain, horizontal 16:9. No buildings, no modern objects, no people, no text, no logos.")
EMP_REF = "social/side/gen/ref_emp_face.jpeg"
EMP_ID = ("The man is exactly the person in the reference image: the same face, the same curly grey hair and grey curly beard, "
          "brown tunic and red cloak with a round bronze brooch. Keep his face identical to the reference.")
EMP = "the same man as the reference image (Roman emperor Marcus Aurelius)"
NOP = " Empty scene with no people at all."
P = "a Korean man about 60 with greying short hair"
W = "a Korean woman about 58 with a short permed bob"

# 그림 한 장 = 줄 여러 개. (장면, 종류, [줄...]) 종류: e=황제(grok+ref, 로마) / m=현대(z-image) / r=로마 배경·로마인(z-image) / n=자연 풍경(z-image) / c=번호 카드
# 줄 앞 "M|" = 황제 목소리(명상록 인용), 줄 끝 [권.절] = 화면 위 출처 표기.
CARDS = {1: ("남의 험담을 즐기는 사람", "The one who lives on gossip"),
         2: ("무슨 일이든 불평부터 하는 사람", "The one who always complains"),
         3: ("사소한 일에도 화를 내는 사람", "The one quick to anger"),
         4: ("앞에서와 뒤에서가 다른 사람", "The wolf's friendship"),
         5: ("나를 남과 비교하게 만드는 사람", "The one who makes you compare"),
         6: ("걱정과 겁을 옮기는 사람", "The one who spreads fear"),
         7: ("잘못을 절대 인정하지 않는 사람", "The one who is never wrong")}
G = [
 # 바로 본론 (첫 30초 안에 핵심)
 (f"{P} and {W}, a married couple in their late fifties, sitting quietly together on a park bench in autumn sunlight, calm faces", "m", [
  "나이가 들수록, 곁에 누가 있느냐가 남은 인생의 기분을 정합니다.",
  "젊을 때는 아는 사람이 많을수록 좋은 줄 알았습니다."]),
 (f"{P} walking alone along a quiet riverside path in golden afternoon light, peaceful, relieved face", "m", [
  "그런데 쉰을 넘기고 예순이 가까워지면 알게 됩니다.",
  "사람을 줄이는 것은 외로워지는 일이 아니라, 남은 시간과 마음을 지키는 일이라는 것을.",
  "오늘은 나이 들수록 곁에 두면 안 되는 사람 일곱 가지를, 이천 년 전 한 황제의 기록과 함께 짚어 보겠습니다."]),
 # 황제 소개 4줄
 (f"{EMP} standing in a grand marble Roman audience hall surrounded by bowing courtiers in togas, calm watchful eyes", "e", [
  "마르쿠스 아우렐리우스. 로마의 황제였고, 평생 수많은 사람에게 둘러싸여 살았던 사람입니다.",
  "아첨하는 신하들과 등을 돌린 장군, 그리고 뒤에서 수군대던 원로원까지."]),
 (f"{EMP} writing on a scroll with a reed pen by a clay oil lamp inside a military leather tent at night, warm lamplight on his face", "e", [
  "그는 그 사람들 사이에서 자기 마음을 지키려고, 밤마다 자신에게 짧은 글을 썼습니다. 그 글이 명상록입니다."]),

 # 1. 험담 [3.4]
 ("c1", "c", ["그럼 첫 번째. 만나기만 하면 남의 험담을 하는 사람입니다."]),
 ("a group of Korean friends in their late fifties at a class reunion dinner in a bright Korean restaurant, one man leaning in and whispering gossip, others listening", "m", [
  "오랜만에 나간 동창 모임. 한 친구가, 그 자리에 없는 사람 이야기를 꺼냅니다.",
  "누구는 사업이 망했다더라, 누구네 자식은 아직 취직을 못 했다더라."]),
 (f"{P} walking home alone on a quiet residential street at dusk after a dinner, thoughtful heavy expression, warm street lights", "m", [
  "처음에는 맞장구를 치다가, 집에 오는 길에 이상하게 마음이 무겁습니다.",
  "그리고 문득 이런 생각이 듭니다. 내가 없는 자리에서는, 저 사람이 내 이야기를 하겠구나."]),
 ("an empty restaurant table after a gathering, used cups and plates, chairs pushed back, warm evening light" + NOP, "m", [
  "남의 이야기를 들고 오는 사람은, 내 이야기도 들고 나갑니다."]),
 (f"{EMP} writing thoughtfully at a wooden desk in a Roman villa study, afternoon light through a small open window", "e", [
  "마르쿠스는 이렇게 썼습니다.",
  "M|공동의 이익과 상관없는 일이라면, 남에 대해 이런저런 생각을 하느라 남은 삶을 허비하지 마라. [3.4]",
  "M|저 사람이 무엇을 하는지, 무슨 말을 하는지, 무슨 생각을 하는지 궁리하는 동안, 너는 다른 일을 할 기회를 잃는다. [3.4]"]),
 ("an hourglass with golden sand running on a rough wooden table beside a clay oil lamp, ancient Roman room, soft light" + NOP, "r", [
  "험담은 남의 삶을 구경하느라, 내 삶을 비워 두는 일입니다.",
  "나이가 들수록 남은 시간은 줄어듭니다. 그 시간을 남의 집 사정에 쓰기에는, 너무 아깝습니다."]),
 (f"{W} smiling and gently changing the topic while talking with a friend over coffee in a bright cafe", "m", [
  "이런 사람을 만나면, 화제를 조용히 바꾸십시오. 요즘 뭐 재미있는 거 없어? 그 한마디면 충분합니다.",
  "그래도 계속 남의 이야기만 한다면, 만나는 횟수를 조금씩 줄이면 됩니다.",
  "싸울 필요도, 끊겠다고 선언할 필요도 없습니다. 그저 조금 멀어지면 됩니다."]),

 (f"{P} reading a book peacefully in a sunny armchair at home, a cup of tea beside him, calm content face", "m", [
  "정리하면, 험담하는 사람은 당신의 남은 시간을 가져갑니다."]),

 # 2. 불평 [8.50]
 ("c2", "c", ["두 번째. 무슨 일이든 불평부터 하는 사람입니다."]),
 (f"{P} frowning and complaining at a restaurant table, pushing a bowl of soup away, his friend looking tired", "m", [
  "날씨가 좋으면 덥다고, 비가 오면 꿉꿉하다고.",
  "식당에 가면 음식이 짜다고, 자식이 전화를 하면 왜 이제야 하느냐고."]),
 (f"{W} sitting on a sofa listening to a long complaint on the phone, eyes tired, hand on her forehead", "m", [
  "이런 사람 곁에 오래 있으면, 나도 모르게 세상이 다 못마땅해 보이기 시작합니다.",
  "불평은 감기처럼 옮습니다."]),
 (f"{EMP} walking calmly on a dirt path past a thorny bush in the Roman countryside, holding a cucumber, sunny afternoon", "e", [
  "마르쿠스는 짧고 단호하게 썼습니다.",
  "M|오이가 쓰다면, 버려라. 길에 가시덤불이 있다면, 비켜 가라. 그것으로 충분하다. [8.50]",
  "M|세상에 왜 이런 것이 생겼느냐고, 덧붙이지 마라. [8.50]"]),
 ("a narrow dirt path bending around a thorny bramble bush in a sunny green Italian meadow" + NOP, "n", [
  "쓴 오이는 버리면 되고, 가시덤불은 돌아가면 됩니다.",
  "그런데 불평하는 사람은, 쓴 오이를 손에 쥐고 하루 종일 쓰다고 말합니다.",
  "문제를 푸는 것이 아니라, 문제를 곱씹는 것이지요."]),
 (f"{P} pointing a finger and blaming while watching TV news in a living room, irritated face", "m", [
  "늘 불평하는 사람은 대개 남 탓을 함께 합니다. 나라 탓, 회사 탓, 자식 탓, 배우자 탓.",
  "남 탓이 습관이 된 사람은, 언젠가 그 화살을 당신에게도 돌립니다."]),
 (f"{W} asking a calm question to a friend across a kitchen table, open palm, gentle face", "m", [
  "이런 사람에게는 맞장구 대신, 한 가지만 물어보십시오. 그럼 어떻게 하면 좋을까.",
  "해결을 찾는 사람이라면 대답할 것이고, 불평만 하고 싶은 사람이라면 말을 돌릴 겁니다.",
  "그 대답이, 곁에 둘 사람인지 알려 줍니다."]),

 (f"{W} opening the curtains of a bright living room to warm morning sunlight, gentle smile", "m", [
  "불평하는 사람은, 당신 눈에 비친 세상을 조금씩 어둡게 만듭니다."]),

 # 3. 화 [11.18]
 ("c3", "c", ["세 번째. 사소한 일에도 쉽게 화를 내는 사람입니다."]),
 (f"{P} raising his voice at a young waiter in a restaurant, the waiter bowing apologetically, other diners uncomfortable", "m", [
  "식당 종업원에게 함부로 말하고, 운전대만 잡으면 언성을 높이는 사람.",
  "처음에는 나에게 내는 화가 아니니 괜찮다고 생각합니다.",
  "하지만 약한 사람에게 화를 내는 사람은, 언젠가 나에게도 똑같이 합니다."]),
 (f"{W} sitting stiffly at a dinner table, glancing nervously at her husband's face, tense quiet room", "m", [
  "그 곁에 있는 사람은, 늘 눈치를 보며 살게 됩니다.",
  "오늘은 기분이 괜찮을까. 이 말을 하면 또 화를 낼까.",
  "그런 긴장 속에 오래 살면, 마음이 쉽게 지칩니다."]),
 (f"{EMP} standing calmly with a gentle face while an angry Roman senator gestures at him in a marble hall", "e", [
  "마르쿠스는 화에 대해 이렇게 썼습니다.",
  "M|화를 내는 것은 사내다운 것이 아니다. 온화하고 부드러운 것이 더 사람답고, 그래서 더 사내답다. [11.18]",
  "M|힘과 기개와 용기는, 화내는 사람이 아니라 온화한 사람에게 있다. [11.18]"]),
 ("a calm wide lake at sunrise reflecting mountains, perfectly still water" + NOP, "n", [
  "큰소리는 힘이 아니라, 자기 마음을 다스리지 못한다는 고백입니다.",
  "이런 사람 앞에서 같이 목소리를 높이면, 둘 다 지는 싸움이 됩니다."]),
 (f"{W} stepping out onto an apartment balcony to take a calm breath, potted plants, morning light", "m", [
  "화가 가라앉을 때까지 자리를 피하십시오. 그리고 차분할 때 한 번만 말하십시오. 그런 말투는 듣기 힘들다고.",
  "그래도 바뀌지 않는다면, 그 사람의 화는 그 사람의 몫으로 남겨 두십시오."]),

 (f"{P} and {W} drinking tea quietly together by a sunny window in the morning, relaxed faces", "m", [
  "화내는 사람은, 당신을 늘 긴장하게 만듭니다. 평온은 남은 인생에서 가장 귀한 재산입니다."]),

 # 4. 늑대의 우정 [11.15]
 (f"c4", "c", ["네 번째. 앞에서와 뒤에서가 다른 사람입니다."]),
 (f"{P} in a cardigan sitting alone at home after retirement, looking at a silent phone with no messages, afternoon light", "m", [
  "내가 잘나갈 때는 매일 전화하던 사람이, 퇴직을 하고 나니 연락이 뚝 끊깁니다.",
  "내 앞에서는 칭찬만 하던 사람이, 뒤에서는 전혀 다른 말을 하고 다녔다는 걸 알게 되기도 하지요."]),
 (f"{EMP} seated on a carved wooden chair in a Roman palace hall as smiling courtiers in togas bow and offer gifts, his face calm and unconvinced", "e", [
  "나이가 들면, 이런 일을 한 번쯤은 겪습니다.",
  "황제였던 마르쿠스는 더 많이 겪었습니다. 황제 곁에는, 늘 웃는 얼굴이 가득했으니까요."]),
 (f"{EMP} writing by a clay oil lamp at night in a stone Roman room, serious thoughtful face", "e", [
  "그는 이렇게 썼습니다.",
  "M|늑대의 우정만큼 부끄러운 것은 없다. 무엇보다 그것을 피하라. [11.15]",
  "M|선하고 진실한 사람은, 그 눈빛만 보아도 알 수 있다. [11.15]"]),
 ("a lone grey wolf standing at the edge of a misty pine forest at dawn, soft golden light", "n", [
  "늑대의 우정이란, 친구의 얼굴을 하고 이익을 따라 움직이는 관계를 말합니다.",
  "이런 사람을 가려내는 방법은 의외로 단순합니다."]),
 (f"{W} visiting {P} in a bright hospital room, bringing a thermos of soup, both smiling warmly", "m", [
  "내가 아무것도 줄 수 없을 때, 누가 곁에 남는지를 보면 됩니다.",
  "병원에 있을 때 찾아와 준 사람, 일을 그만두었을 때 밥을 사 준 사람.",
  "그 사람들이 당신의 진짜 사람입니다. 나머지는, 조용히 놓아 주어도 괜찮습니다."]),

 ("a lone old pine tree standing on a rocky cliff above a calm sea in clear winter sunlight" + NOP, "n", [
  "앞뒤가 다른 사람은, 당신의 믿음을 갉아먹습니다. 사람은 많을 때가 아니라, 어려울 때 알아봅니다."]),

 # 5. 비교 [12.4][4.18]
 ("c5", "c", ["다섯 번째. 만날 때마다 나를 남과 비교하게 만드는 사람입니다."]),
 (f"a Korean woman about 60 in pearls proudly showing photos on her phone to {W} at a cafe table, {W} smiling politely", "m", [
  "누구네 아들은 대기업 임원이 됐다더라. 누구는 이번에 넓은 집으로 옮겼다더라.",
  "그런 이야기를 듣고 온 날이면, 괜히 내 삶이 초라하게 느껴집니다."]),
 (f"{W} sitting alone at her kitchen table at evening, looking at a family photo on the fridge, pensive", "m", [
  "그 사람은 자랑을 했을 뿐인데, 나는 하루 종일 내 자식과 내 집을 깎아내리고 있습니다."]),
 (f"{EMP} smiling wryly and shaking his head gently, seated in a Roman villa study by a clay oil lamp", "e", [
  "마르쿠스는 이 마음을 늘 이상하게 여겼습니다.",
  "M|사람은 누구나 자기 자신을 가장 사랑하면서, 왜 자기에 대한 자기 생각보다 남의 생각을 더 무겁게 여기는가. [12.4]"]),
 ("an old Roman bronze balance scale on a rough wooden table, one pan empty, warm lamplight, stone wall" + NOP, "r", [
  "비교는 남의 잣대를 빌려 와, 내 삶을 재는 일입니다.",
  "그 잣대로 재면, 누구의 삶도 넉넉해 보이지 않습니다."]),
 (f"{EMP} walking alone in a quiet sunlit Roman garden with cypress trees, calm content face", "e", [
  "그는 또 이렇게 썼습니다.",
  "M|이웃이 무엇을 말하고 무엇을 하고 무엇을 생각하는지 살피지 않는 사람은, 얼마나 많은 여유를 얻는가. [4.18]"]),
 (f"{P} and {W} eating a simple warm dinner together at home, smiling, steam from rice and soup, cozy kitchen", "m", [
  "내 자식에게는 내 자식의 길이 있고, 내 집에는 내 집만의 저녁이 있습니다.",
  "만남이 늘 비교로 끝난다면, 그 만남은 줄여도 됩니다."]),

 (f"{W} watering flowers on a sunny apartment balcony with a content smile", "m", [
  "비교하게 만드는 사람은, 당신이 이미 가진 것을 보지 못하게 만듭니다."]),

 # 6. 걱정·겁 [8.47][7.8]
 ("c6", "c", ["여섯 번째. 늘 걱정과 겁을 옮기는 사람입니다."]),
 (f"{W} holding a guitar beginner's class brochure, while a relative shakes her head disapprovingly across a living room table", "m", [
  "그러다 큰일 난다, 요즘 세상이 얼마나 무서운데, 그 나이에 뭘 새로 해.",
  "무엇을 해 보려고 하면, 늘 안 되는 이유부터 말해 주는 사람이 있습니다."]),
 (f"{W} putting the brochure back into a drawer with a disappointed face, quiet afternoon", "m", [
  "나를 걱정해서 하는 말이라지만, 듣고 나면 힘이 쭉 빠집니다.",
  "배우고 싶던 것을 포기하게 되고, 가 보고 싶던 곳을 미루게 됩니다."]),
 (f"{EMP} looking out from a Roman stone balcony at morning clouds over hills, calm clear eyes", "e", [
  "마르쿠스는 이렇게 썼습니다.",
  "M|바깥의 어떤 일 때문에 괴롭다면, 너를 괴롭히는 것은 그 일이 아니라, 그 일에 대한 너의 판단이다. [8.47]",
  "걱정을 옮기는 사람은, 일 대신 판단을 건네줍니다. 그것도 가장 어두운 판단을요."]),
 (f"{EMP} standing on a hill at sunrise above a Roman army camp, wind in his red cloak, steady face", "e", [
  "M|앞날의 일로 마음을 어지럽히지 마라. 필요하다면 너는 그 일에 닿을 것이다. 지금 쓰고 있는 그 이성을 그대로 지닌 채. [7.8]"]),
 (f"{W} happily playing an acoustic guitar in a bright community class with other students in their sixties, teacher smiling", "m", [
  "조심하라는 말과 겁을 주는 말은 다릅니다.",
  "조심하라는 사람은 방법을 함께 말해 주고, 겁을 주는 사람은 그냥 하지 말라고 합니다.",
  "나이가 들수록 새로 시작하는 데에는 용기가 더 필요합니다. 그 용기를 깎는 사람은, 곁에 오래 두지 마십시오."]),

 (f"{P} hiking up a sunny mountain trail with a small backpack, autumn leaves, bright determined face", "m", [
  "겁을 옮기는 사람은, 당신이 하고 싶던 일을 하나씩 빼앗아 갑니다."]),

 # 7. 잘못 인정 안 함 [6.21]
 ("c7", "c", ["일곱 번째. 자기 잘못을 절대 인정하지 않는 사람입니다."]),
 (f"{W} waiting alone at a cafe table looking at her watch, an empty chair across from her", "m", [
  "분명히 약속을 어겼는데, 사과 대신 핑계가 먼저 나옵니다.",
  "서운하다고 털어놓으면, 오히려 내가 예민하다는 말을 듣습니다."]),
 (f"{P} sitting on the edge of his bed at night, rubbing his temples, confused and doubting himself, small lamp", "m", [
  "대화를 할수록, 이상하게 내가 잘못한 사람이 되어 있습니다.",
  "이런 관계가 오래되면, 나는 내 마음을 의심하게 됩니다."]),
 (f"{EMP} listening attentively to an elderly Roman advisor who points at a scroll, the emperor nodding humbly, Roman study", "e", [
  "마르쿠스는 세상에서 틀렸다는 말을 듣지 않아도 되는, 단 한 사람이었습니다.",
  "그런데도 그는 이렇게 썼습니다.",
  "M|누군가 내 생각이나 행동이 옳지 않다는 것을 보여 준다면, 나는 기꺼이 고치겠다. [6.21]"]),
 (f"{EMP} writing by lamplight with a humble sincere expression, stone Roman room at night", "e", [
  "M|나는 진실을 찾는다. 진실 때문에 해를 입은 사람은 없다. 해를 입는 것은, 잘못과 무지 속에 머무는 사람이다. [6.21]",
  "황제도 고치겠다고 했습니다."]),
 (f"{P} bowing his head slightly and apologizing sincerely to {W} at a kitchen table, she softens, warm light", "m", [
  "잘못을 인정하는 것은 지는 것이 아니라, 관계를 지키는 일입니다.",
  "미안하다는 말을 한 번도 하지 않는 사람과는, 깊은 관계를 이어 가기 어렵습니다.",
  "그리고 이 항목은 거울처럼 나에게도 묻습니다. 나는 최근에, 누구에게 미안하다고 말해 보았는가."]),

 ("a clear mountain stream flowing over smooth stones in bright morning sun, green moss" + NOP, "n", [
  "잘못을 인정하지 않는 사람은, 당신이 당신 자신을 믿지 못하게 만듭니다."]),

 # 맺음 — 미워하지 말 것, 곁에 둘 사람
 (f"{EMP} washing his face from a clay basin at dawn in a Roman tent, morning light through the opening", "e", [
  "지금까지 일곱 가지 사람을 살펴보았습니다. 다만, 그들을 미워하자는 말은 아닙니다.",
  "마르쿠스는 아침마다 이렇게 마음을 다졌습니다.",
  "M|오늘 나는 참견하는 사람, 고마워할 줄 모르는 사람, 오만한 사람을 만날 것이다. 그들은 무엇이 선인지 몰라서 그러는 것이다. [2.1]"]),
 (f"{EMP} clasping hands warmly with a Roman soldier by a campfire, friendly face", "e", [
  "M|우리는 서로 돕기 위해 태어났다. 두 손과 두 발처럼, 위아래 치아처럼. [2.1]",
  "미워하지 않되, 곁에 두지 않는 것. 거리를 두는 것도, 서로를 위한 일입니다."]),
 ("Seneca, a balding Roman philosopher about 65 with a short white beard and a plain wool toga, writing a letter on a wax tablet at a wooden table in a bright Roman room, clay oil lamp, stone walls", "r", [
  "그렇다면 누구를 곁에 두어야 할까요.",
  "마르쿠스보다 앞서 살았던 로마의 철학자 세네카는, 친구에게 보낸 편지에 이렇게 썼습니다.",
  "너를 더 나아지게 할 사람들과 함께 지내라. 네가 더 낫게 해 줄 수 있는 사람들을 받아들여라. [세네카 「도덕 서한」 7]"]),
 (f"{EMP} writing a long list on a scroll by lamplight with a fond grateful smile", "e", [
  "명상록의 첫 권은, 그런 사람들의 이름으로 가득합니다.",
  "M|할아버지에게서는 온화함을, 어머니에게서는 소박하게 사는 법을 배웠다. [1권]",
  "기운이 없을 때 그는, 곁에 있는 사람들의 좋은 점을 하나씩 떠올렸습니다. [6.48]"]),
 (f"{P} and {W} looking through an old photo album together on a sofa, soft smiles, warm lamp light", "m", [
  "다시 한 번 정리하면, 험담하는 사람, 불평하는 사람, 쉽게 화내는 사람, 앞뒤가 다른 사람.",
  "비교하게 만드는 사람, 겁을 옮기는 사람, 그리고 잘못을 인정하지 않는 사람입니다."]),
 (f"three Korean friends in their sixties laughing together on a mountain hiking trail rest stop in autumn, sharing tangerines, bright sunlight", "m", [
  "곁에 둘 사람은 많지 않아도 됩니다.",
  "험담 대신 안부를 묻는 사람, 불평 대신 방법을 찾는 사람, 내가 아무것도 줄 수 없을 때도 곁에 남는 사람.",
  "그런 사람 두세 명이면, 남은 인생은 충분히 따뜻합니다."]),
 (f"{P} smiling while making a phone call on a sunny apartment balcony with potted plants", "m", [
  "오늘, 그 사람에게 먼저 안부 한마디를 건네 보십시오.",
  "그리고 당신도, 누군가에게 그런 사람이 되어 주십시오."]),
 (f"{EMP} smiling gently at the viewer in a Roman garden at golden hour, warm light", "e", [
  "M|매일 밤, 황제처럼 생각하라."]),
]

# 12/3 격자 점검: 로마 장면에 현대 물건(주전자 2·연필 같은 펜·유리 모래시계·유리 등잔) 보인 5장 → 다시 만든다(lf4n_)
REDO = {4: f"{EMP} writing on a papyrus scroll with a thin reed pen by a small terracotta clay oil lamp inside a military leather tent at night, warm lamplight on his face, only ancient objects",
        10: "a stone sundial on a pedestal in a sunny ancient Roman courtyard with cypress trees, long soft shadow" + NOP,
        38: f"{EMP} smiling wryly and shaking his head gently, seated in a plain Roman villa study with rough stone walls, a terracotta clay oil lamp and rolled scrolls on a wooden shelf, no metal pots, no kettle, no teapot",
        46: f"{EMP} looking out from a Roman stone balcony at morning clouds over green hills, calm clear eyes, a plain stone balustrade, no pots, no kettle, no teapot",
        59: "Seneca, a balding Roman philosopher about 65 with a short white beard and a plain wool toga, writing on a wax tablet with a stylus at a rough wooden table in a bright ancient Roman room, a small terracotta clay oil lamp with an open flame, stone walls, no lantern"}

SRC_RE = re.compile(r"\s*\[([^\]]+)\]\s*$")


def rows():
    out = []; n = 0; ng = 0
    for g, (scene, kind, lines) in enumerate(G, 1):
        if kind == "c": img = scene
        else:
            ng += 1; img = f"lf4{'m' if kind == 'e' else 's'}_{g:02d}"
            if g in REDO: img, scene = f"lf4n_{g:02d}", REDO[g]
        for t in lines:
            n += 1
            emp = t.startswith("M|"); t = t[2:] if emp else t
            m = SRC_RE.search(t); src = m.group(1) if m else None
            out.append({"k": f"d{n:03d}", "n": n, "g": g, "img": img, "scene": scene, "kind": kind, "emp": emp,
                        "text": SRC_RE.sub("", t).strip(), "src": src})
    return out


def gen():
    R_ = rows(); seen = set(); M_, S_ = [], []
    for r in R_:
        if r["kind"] == "c" or r["img"] in seen: continue
        seen.add(r["img"])
        if r["kind"] == "e":
            p = EMP_ID + " " + r["scene"] + ". " + ROMAN
            assert len(p) <= 900, (r["img"], len(p))
            M_.append({"id": r["img"], "kind": "image", "endpoint": "xai/grok-imagine-image-2.0", "ref": [EMP_REF],
                       "body": {"aspect_ratio": "16:9", "prompt": p}})
        else:
            p = r["scene"] + ". " + {"r": ROMAN, "n": NATURE, "m": MODERN}[r["kind"]]
            assert len(p) <= 780, (r["img"], len(p))
            S_.append({"id": r["img"], "kind": "image", "endpoint": "z-image/turbo", "raw_prompt": True, "body": {"prompt": p, "aspect_ratio": "16:9"}})
    gd = os.path.join(ROOT, "scripts/side/gen")
    if len(sys.argv) > 2 and sys.argv[2] == "redo":
        J = [j for j in M_ + S_ if j["id"].startswith("lf4n_")]
        json.dump(J, open(os.path.join(gd, "EDL261203-lf04n.json"), "w"), ensure_ascii=False, indent=1); print(f"다시 만들 그림 {len(J)}장"); return
    json.dump(M_, open(os.path.join(gd, "EDL261203-lf04m.json"), "w"), ensure_ascii=False, indent=1)
    h = (len(S_) + 1) // 2
    json.dump(S_[:h], open(os.path.join(gd, "EDL261203-lf04a.json"), "w"), ensure_ascii=False, indent=1)
    json.dump(S_[h:], open(os.path.join(gd, "EDL261203-lf04b.json"), "w"), ensure_ascii=False, indent=1)
    V = []
    for r in R_:
        rt = r["k"] in RETAKE
        V.append({"name": r["k"], "id": EMPV if r["emp"] else NARR, "line": r["text"], "emotion": "tonedown",
                  "tempo": 0.9 if rt else TEMPO, **({"take": RETAKE[r["k"]]} if rt else {})})
    json.dump({"requested": "2026-12-03T11:55", "note": "lf04 목록형 — 해설 건석 0.86 + 인용 명일 0.86", "tag": TAG, "keep": True,
               "lang": "kor", "model": "ssfm-v30", "emotion": "tonedown", "tempo": 1.0, "voices": V},
              open(os.path.join(ROOT, "scripts/side/voices_req.json"), "w"), ensure_ascii=False, indent=1)
    print(f"그림 황제 {len(M_)}장 · 그 밖 {len(S_)}장 · 녹음 {len(V)}줄(황제 {sum(r['emp'] for r in R_)}) · 글자 {sum(len(v['line']) for v in V)}")


def subs_of(txt):
    out = []
    for s in re.split(r"(?<=[.?])\s+", txt.strip()):
        if len(s) <= 40 or ", " not in s: out.append(s); continue
        parts = s.split(", "); best = min(range(1, len(parts)), key=lambda i: abs(len(", ".join(parts[:i])) - len(s) / 2))
        out += [", ".join(parts[:best]) + ",", ", ".join(parts[best:])]
    return out


def label(src):
    if src.startswith("세네카"): return src
    if src == "1권": return "명상록 1권"
    return f"명상록 {src.replace('.', '권 ', 1)}절"


def spec():
    R_ = rows()
    vf = {r["k"]: f"voice_{TAG}_{r['n']:02d}_{r['k']}.mp3" for r in R_}
    vf.update({"o1": "../lf01/voice_lf01_105_o1.mp3", "o2": "../lf01/voice_lf01_106_o2.mp3"})
    subs = {r["k"]: subs_of(r["text"]) for r in R_}
    subs["o1"] = ["좋아요와 구독은, 영상 제작에 큰 힘이 됩니다."]; subs["o2"] = ["감사합니다."]
    shots = [{"type": "black", "dur": 0.3, "fixed": True}]
    groups = {}
    for r in R_: groups.setdefault(r["g"], []).append(r)
    j = 0
    for g, rs in sorted(groups.items()):
        if rs[0]["kind"] == "c":
            num = int(rs[0]["img"][1:]); ttl, en = CARDS[num]
            shots.append({"type": "card", "num": str(num), "num_size": 220, "title": ttl, "en": en, "voice": [r["k"] for r in rs], "dur": 4.5,
                          "pre": 0.9, "post": 1.2, "nocap": True, "sfx": [["paper_3.mp3", 0.25, 0.4]]})
            continue
        s = {"type": "still", "src": rs[0]["img"], "voice": [r["k"] for r in rs], "pre": 0.8 if j == 0 else 0.6, "gap": 1.3, "post": 1.0,
             "move": {"zoom": [1.0, 1.07] if j % 2 == 0 else [1.07, 1.0]}, "tin": "dissolve", "fin": 0.8}
        srcs = [r["src"] for r in rs if r["src"]]
        if srcs:
            s["overlays"] = [{"kind": "caption", "text": " · ".join(dict.fromkeys(label(x) for x in srcs)), "at": 0.4, "pos": "top", "left": 150}]
        shots.append(s); j += 1
    shots.append({"type": "finale", "dur": 12.0, "voice": ["o1", "o2"], "pre": 0.8, "gap": 0.8, "post": 1.0, "nocap": True, "tin": "black",
                  "slogan": "매일 밤, 황제처럼 생각하라", "prev_kicker": "다른 이야기  ·  황제의 일기", "amb": ["wind_2.mp3", 0.15], "sfx": []})
    n = len(shots); q = n // 3
    mus = [{"file": f, "at_shot": a, "offset": 0.3, "start": 0, "until_shot": b, "vol": 0.08, "fin": 4, "fout": 4}
           for f, a, b in [("cinematic_0.mp3", 1, q), ("sad_3.mp3", q, 2 * q), ("cinematic_5.mp3", 2 * q, n)]]
    S = {"root": "../../..", "gen_dir": "social/side/gen", "sfx_dir": "social/side/ed_long/sfx", "music_dir": "social/side/ed_long/music", "out_dir": "_long",
         "intro": {"logo": "docs/emperor/profile_final.png"}, "monologue_fx": "highpass=f=70,", "narr_fx": "", "voice_gain": {"mono": 3.8, "narr": 1.2, "cast": 0.85},
         "cap_scale": 1.35, "corner_logo": "scripts/side/ed_long/corner_logo.png",
         "id": "edl_lf04", "voice_dir": f"social/side/voice_samples/{TAG}", "voice_files": vf, "subs": subs,
         "monologue_voices": [r["k"] for r in R_ if r["emp"]], "music": mus, "shots": shots, "cast_voices": []}
    json.dump(S, open(os.path.join(HERE, "spec_lf04.json"), "w"), ensure_ascii=False, indent=1)
    print(f"장면 {n}개")


if __name__ == "__main__":
    {"gen": gen, "spec": spec}[sys.argv[1]]()
