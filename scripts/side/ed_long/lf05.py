"""롱폼 형식 실험 D — 문답 대화극 (lf05, 12/4 17:30) 「왜 착한 사람이 늘 손해를 볼까, 황제에게 묻다 | 명상록」
계획 LONGFORM-5FORMAT-PLAN-2026-11-30 의 D. 묻는 현대인(50대 여성, 지선) + 답하는 황제(명일). 해설 없음.
두 사람을 한 화면에 섞지 않는다: 현대인 줄은 현대 장면(현대인 기준 얼굴 ref, 또는 사람 없는 현대 장면),
황제 줄은 로마 장면(황제 기준 얼굴 ref, 또는 사람 없는 로마·자연 장면). 질문 카드 Q1~Q7(현대인 목소리).
적용 규칙(12/1 대표): 첫 30초 안에 본론, 소개 4줄 안, 속도 0.86 + 쉼 1.3초, 로마 장면 현대 물건 금지, 실사·밝고 따뜻하게.

저장소 루트에서:
  python3 scripts/side/ed_long/lf05.py gen    → scripts/side/gen/EDL261204-lf05{e,w,s}.json(그림) + voices_req.json(tag lf05)
  python3 scripts/side/ed_long/lf05.py spec   → spec_lf05.json
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
TAG = "lf05"
QV = "tc_6a4f2130d153a5cac8e19996"     # 지선(중년 여성) — 묻는 현대인
EMPV = "tc_62d66c2d1523be99355fda02"   # 명일(황제)
TEMPO = 0.86
RETAKE = {k: 2 for k in "q042 q066 q081 q082 q095".split()}   # 12/4 녹음 직후 조각 검사: 소리 끌림 5줄(지선) → take 2·0.9
TITLE = "왜 착한 사람이 늘 손해를 볼까, 황제에게 묻다 | 명상록"

ROMAN = ("Photorealistic cinematic film still, warm soft natural light, gentle amber and cream tones, medium contrast, bright, not dark, "
         "shallow depth of field, 35mm film look with subtle grain, horizontal 16:9, subject in the middle of the frame. "
         "Ancient Roman, stone walls, clay oil lamp, wood, bronze, wool. No modern objects, no modern furniture, no glass, "
         "no text, no letters, no readable writing, no logos.")
MODERN = ("Photorealistic cinematic film still, bright warm natural light, gentle amber and cream tones, clear face, medium contrast, not dark, "
          "shallow depth of field, 35mm film look with subtle grain, horizontal 16:9, subject in the middle of the frame, contemporary Korea. "
          "No ancient or Roman elements, no other famous people, no text, no letters, no readable screens, no logos.")
NATURE = ("Photorealistic cinematic film still of a timeless natural landscape, bright warm natural light, gentle amber and cream tones, not dark, "
          "35mm film look with subtle grain, horizontal 16:9. No buildings, no modern objects, no people, no text, no logos.")
EMP_REF = "social/side/gen/ref_emp_face.jpeg"
EMP_ID = ("The man is exactly the person in the reference image: the same face, the same curly grey hair and grey curly beard, "
          "brown tunic and red cloak with a round bronze brooch. Keep his face identical to the reference.")
EMP = "the same man as the reference image (Roman emperor Marcus Aurelius)"
W_REF = "social/side/gen/ref_lf05_woman_b.png"
W_ID = ("The woman is exactly the person in the reference image: the same face, the same shoulder-length black hair with a few grey strands, "
        "about 55 years old, Korean. Keep her face identical to the reference. She is the only main person; no Roman or ancient people.")
W = "the same woman as the reference image"
NOP = " Empty scene with no people at all."

# (장면, 종류, [줄...]) 종류: e=황제(grok+황제 ref, 로마) / r=로마 배경(z-image) / n=자연(z-image) — 황제 목소리
#                              w=현대인(grok+현대인 ref, 현대) / m=사람 없는 현대 장면(z-image) / c=질문 카드 — 현대인 목소리
# 줄 끝 [권.절] = 화면 위 출처 표기.
CARDS = {1: ("부탁을 거절하면, 나쁜 사람이 될까요", "Is saying no wrong?"),
         2: ("잘해 줄수록, 왜 만만하게 볼까요", "Why am I taken for granted?"),
         3: ("착하게 살면, 언젠가 보상받나요", "Will goodness be repaid?"),
         4: ("나를 이용한 사람, 어떻게 용서하나요", "How do I forgive?"),
         5: ("가족에게도 선을 그어야 하나요", "Even with family?"),
         6: ("착하게 산 내가, 바보 같아요", "Was I a fool?"),
         7: ("이제, 어떻게 살아야 할까요", "How shall I live now?")}
EV = set("ern"); QK = set("wmc")
G = [
 # 바로 본론 — 질문(0초) → 황제의 핵심 답(30초 안)
 (f"{W} sitting alone at her kitchen table in the late afternoon, hands around a mug of tea, a tired wistful face, looking down", "w", [
  "저는 평생 착하게 살았습니다. 부탁은 거절한 적이 없고, 싫은 소리 한 번 못 했어요.",
  "그런데 쉰다섯이 된 지금, 남은 건 서운함뿐입니다. 왜 착한 사람은, 늘 손해를 볼까요?"]),
 (f"{EMP} seated on a carved wooden chair in a sunlit Roman villa room, looking up gently as if answering someone, kind calm eyes", "e", [
  "착해서 손해를 보는 것이 아닙니다. 당신의 착함을, 남의 손에 맡겨 두었기 때문입니다.",
  "나는 로마의 황제, 마르쿠스 아우렐리우스입니다. 이천 년 전, 나도 같은 질문을 밤마다 나에게 던졌습니다."]),
 (f"{EMP} writing on a papyrus scroll with a reed pen by a small terracotta clay oil lamp inside a military leather tent at night, warm lamplight on his face, only ancient objects", "e", [
  "그 밤의 글을, 사람들은 명상록이라 부릅니다. 오늘은 당신의 질문에, 그 글로 답하겠습니다."]),

 # Q1 거절 [12.4][2.8]
 ("c1", "c", ["첫 번째로 묻고 싶어요. 부탁을 거절하면, 제가 나쁜 사람이 되는 걸까요?"]),
 (f"{W} on the phone in her bright living room, forcing a polite smile while her other hand presses her forehead, tired eyes", "w", [
  "친구는 돈을 빌려 달라고 하고, 동생은 아이를 좀 봐 달라고 해요.",
  "몸이 힘든 날에도, 싫다는 말이 목에서 안 나옵니다.",
  "어쩌다 거절이라도 하면, 밤새 마음이 불편해요. 내가 못된 사람이 된 것 같아서요."]),
 (f"{EMP} in a marble Roman audience hall as a line of petitioners in tunics and togas wait with scrolls, he listens patiently", "e", [
  "황제에게도 부탁은 끝이 없었습니다. 하루에도 수십 명이, 무언가를 바라며 나를 찾아왔지요.",
  "그런데 모든 부탁을 들어주는 마음은, 착함이 아니라 두려움일 때가 많습니다.",
  "미움받을까 봐, 좋은 사람이라는 이름을 잃을까 봐 두려운 마음이지요."]),
 (f"{EMP} smiling wryly and shaking his head gently, seated in a plain Roman villa study with rough stone walls, a terracotta clay oil lamp and rolled scrolls on a wooden shelf, no metal pots, no kettle", "e", [
  "나는 이 마음을 이렇게 적었습니다.",
  "사람은 누구나 자기 자신을 가장 사랑하면서, 왜 자기에 대한 자기 생각보다, 남의 생각을 더 무겁게 여기는가. [12.4]",
  "거절은 관계를 끊는 일이 아닙니다. 내가 줄 수 있는 만큼을, 정직하게 말하는 일입니다."]),
 (f"{W} sitting on the edge of a sofa holding her phone in her lap, an anxious questioning look, soft afternoon light", "w", [
  "그래도 제가 거절하면, 상대가 서운해하잖아요.",
  "저를 뒤에서 나쁘게 말하고 다닐까 봐, 사실 그게 제일 무서워요."]),
 (f"{EMP} standing calmly in a sunlit Roman courtyard with cypress trees, speaking with an open palm, gentle steady face", "e", [
  "그 서운함은, 그 사람이 다스릴 몫입니다. 나는 이렇게도 썼습니다.",
  "남의 마음속에서 일어나는 일을 살피지 않는다고, 불행해진 사람은 드물다. [2.8]",
  "그러나 자기 마음의 움직임을 살피지 않는 사람은, 반드시 불행해진다. [2.8]",
  "+|남의 마음을 다 책임지려 하면, 정작 당신 마음은 아무도 돌보지 않게 됩니다."]),
 ("a stone sundial on a pedestal in a sunny ancient Roman courtyard with cypress trees, long soft shadow" + NOP, "r", [
  "거절이 서툴다면, 이렇게 시작해 보십시오.",
  "이번에는 어렵겠어요. 그 한마디는 상대를 해치지 않습니다.",
  "오히려, 다음에 진심으로 도울 힘을 당신에게 남겨 줍니다."]),

 # Q2 만만하게 봄 [5.6]
 ("c2", "c", ["두 번째 질문이요. 제가 잘해 줄수록, 사람들은 왜 저를 만만하게 볼까요?"]),
 (f"{W} washing a big pile of dishes alone in a home kitchen after a family gathering, laughter of relatives blurred in the living room behind, tired face", "w", [
  "명절이면 설거지는 늘 제 차지예요. 회사에서도 궂은일은 결국 제게 옵니다.",
  "처음엔 고맙다던 사람들이, 이젠 당연하게 여겨요.",
  "제가 더 잘해 줄수록, 오히려 더 쉽게 대하는 것 같아요."]),
 (f"{EMP} writing thoughtfully at a wooden desk in a Roman villa study, afternoon light through a small open window, scrolls and a clay oil lamp", "e", [
  "베푼 것을 마음속 장부에 적어 두면, 상대의 무심함이 더 크게 보입니다.",
  "나는 사람을 세 가지로 나누어 보았습니다.",
  "어떤 사람은 남에게 좋은 일을 하고 나면, 곧바로 그것을 빚으로 적어 둔다. [5.6]"]),
 ("a grapevine heavy with ripe purple grapes on an old stone wall in a sunny ancient Roman vineyard" + NOP, "r", [
  "그러나 또 어떤 사람은, 포도송이를 맺은 포도나무와 같다. 열매를 맺고 나면, 그 밖에 아무것도 바라지 않는다. [5.6]",
  "포도나무는 누가 고맙다고 말해 주어서, 다음 해에 열매를 맺는 것이 아닙니다."]),
 (f"{EMP} walking through a sunny Roman vineyard touching a bunch of grapes, thoughtful face", "e", [
  "다만, 포도나무가 되라는 말이 아무에게나 다 내주라는 뜻은 아닙니다.",
  "당연하게 여기는 사람에게는, 당연하지 않다고 말해야 합니다.",
  "이 일은 이제 나누어서 합시다. 이 말은 화가 아니라, 공정함입니다."]),
 (f"{EMP} standing in a bright Roman law court basilica with stone columns, listening fairly to two Roman citizens, calm just face", "e", [
  "나는 평생 정의를 가장 귀한 덕으로 여겼습니다.",
  "그런데 정의는 남에게만 베푸는 것이 아닙니다. 당신도, 공정하게 대접받아야 할 사람입니다.",
  "+|공정함을 말하는 데에는, 미안해할 이유가 없습니다."]),
 (f"{W} calmly speaking to her grown son and daughter at a family table, raising one hand gently, the adult children listening and nodding", "w", [
  "올해는 설거지, 다 같이 나눠서 하자. 그렇게 한번 말해 볼게요."]),

 # Q3 보상 [9.42][9.20]
 ("c3", "c", ["세 번째예요. 착하게 살면, 언젠가는 보상받는 거 아닌가요?"]),
 (f"{W} looking out of a bus window at a busy city street, a quiet disappointed face, evening light", "w", [
  "어릴 때부터, 착하게 살면 복을 받는다고 배웠어요.",
  "그런데 둘러보면, 얌체처럼 사는 사람들이 더 잘 사는 것 같아요. 그럴 때면 정말 억울합니다.",
  "누가 알아주기라도 하면 좋겠는데, 아무도 몰라요."]),
 (f"{EMP} sitting on a stone bench in a quiet Roman garden at golden hour, speaking with a gentle knowing smile", "e", [
  "선한 행동의 보상은, 바깥에서 오지 않습니다.",
  "좋은 일을 했고 상대가 그것을 받았다면, 어리석은 사람처럼 왜 그 밖의 세 번째 것을 찾는가. 칭찬이든, 보답이든. [9.42]",
  "눈이 본다고 품삯을 바라지 않고, 발이 걷는다고 대가를 바라지 않는다. [9.42]"]),
 ("an old dirt road through golden wheat fields stretching to distant hills under a bright afternoon sky", "n", [
  "알아주는 사람이 없어도, 해는 매일 뜹니다. 해는 박수를 받으려고 뜨는 것이 아닙니다.",
  "선한 일은, 선한 사람이 자기 본성대로 산 것입니다. 그것으로 이미 다 받은 셈이지요.",
  "얌체처럼 사는 사람이 얻는 것은 눈앞의 이익일지 모르지만, 잃는 것은 자기 자신입니다."]),
 (f"{EMP} looking out from a Roman stone balcony at morning clouds over green hills, calm clear eyes, a plain stone balustrade, no pots, no kettle", "e", [
  "남의 셈법을 내 마음에 들이지 마십시오.",
  "다른 사람의 잘못은, 그 잘못이 있는 자리에 그대로 두어라. [9.20]",
  "그 사람이 어떻게 사는지는, 그 사람의 일입니다. 당신이 어떻게 사는지가, 당신의 일입니다.",
  "+|남과 견주는 저울을 내려놓으면, 억울함도 조금씩 가벼워집니다."]),

 # Q4 용서 [6.6][4.7]
 ("c4", "c", ["네 번째로요. 저를 이용한 사람을, 어떻게 용서할 수 있을까요?"]),
 (f"{W} sitting on her bed at night looking at an old photo of two smiling women friends, a small warm bedside lamp, hurt sad face", "w", [
  "이십 년 넘게 믿었던 친구에게 큰돈을 빌려줬어요. 그 뒤로 연락이 끊겼습니다.",
  "그 친구 생각만 하면, 지금도 잠이 안 와요."]),
 (f"{EMP} standing in a military camp at dusk holding a sealed letter, a grave hurt expression, Roman soldiers and tents in soft focus behind", "e", [
  "나에게도 그런 사람이 있었습니다. 가장 믿었던 장군 카시우스가, 나를 배신하고 스스로 황제라 칭했지요.",
  "그때 나는 복수보다 먼저, 나 자신에게 물었습니다. 이 일로 내가 더 나쁜 사람이 될 것인가.",
  "반란이 끝난 뒤, 나는 그와 주고받은 편지들을 읽지 않고 불태웠습니다. 누가 그의 편이었는지 알면, 미워하게 될 것 같았으니까요."]),
 (f"{EMP} writing by a terracotta clay oil lamp at night in a stone Roman room, serious thoughtful face, only ancient objects", "e", [
  "그리고 이렇게 적었습니다.",
  "가장 좋은 복수는, 그와 같은 사람이 되지 않는 것이다. [6.6]",
  "해를 입었다는 생각을 버려라. 그러면 해를 입었다는 느낌도 사라진다. [4.7]"]),
 ("a calm wide lake at sunrise reflecting mountains, perfectly still water" + NOP, "n", [
  "용서는 그 사람을 위한 일이 아닙니다. 그 사람이, 당신 마음에 세 들어 살지 못하게 하는 일입니다.",
  "돈은 돌려받지 못할 수도 있습니다. 하지만 그 사람이, 당신의 잠까지 가져가게 두지는 마십시오.",
  "+|미움은 상대보다, 미워하는 사람을 먼저 지치게 합니다."]),
 (f"{EMP} walking alone in a quiet sunlit Roman garden with cypress trees, calm content face", "e", [
  "그리고 다음에는, 돌려받지 못해도 괜찮은 만큼만 빌려주십시오.",
  "그것은 의심이 아니라, 착함을 오래 지키는 지혜입니다."]),
 ("a softly lit modern bedroom at night with a neatly made bed, a small warm lamp and a closed photo album on the nightstand" + NOP, "m", [
  "잊으려고 애쓰지 않고, 그냥 그 자리에 두어 볼게요. 오늘은, 좀 자고 싶어요."]),

 # Q5 가족 [1.17]
 ("c5", "c", ["다섯 번째 질문이에요. 남이라면 몰라도, 가족에게도 선을 그어야 하나요?"]),
 (f"{W} handing a thick envelope to her grown son about 30 at the front door of an apartment, a worried motherly face", "w", [
  "자식이 힘들다는데, 다 해 주고 싶은 게 부모 마음이잖아요.",
  "모아 둔 돈도 보태 주고, 손주도 봐 주고. 그런데 요즘은 저도 지칩니다.",
  "이런 마음이 드는 것조차, 엄마로서 미안해요."]),
 (f"{EMP} gently holding the shoulder of a young Roman boy in a tunic in a sunny villa courtyard, a tender fatherly face", "e", [
  "나에게도 아이가 많았습니다. 그리고 그 가운데 여럿을, 먼저 떠나보냈지요.",
  "그래서 압니다. 다 해 주고 싶은 마음이, 얼마나 큰지."]),
 (f"{EMP} seated at a wooden desk reading a letter with a soft understanding expression, sunlight through a small window of a stone Roman room", "e", [
  "나는 명상록 첫 권에, 어머니에게서 배운 것을 적었습니다.",
  "어머니에게서는, 나쁜 일을 하지 않을 뿐 아니라 생각조차 하지 않는 법과, 부자들의 습관과는 먼 소박한 삶을 배웠다. [1.3]",
  "어머니는 나에게 모든 것을 다 해 주신 분이 아니라, 어떻게 살아야 하는지를 보여 주신 분이었습니다.",
  "다 해 주는 사랑은, 자식이 스스로 설 자리를 빼앗기도 합니다.",
  "부모가 지쳐 쓰러지면, 자식은 기댈 곳을 잃습니다.",
  "당신을 돌보는 것도, 가족을 위한 일입니다."]),
 ("an old olive tree with a young olive sapling growing beside it on a sunny Italian hillside" + NOP, "n", [
  "큰 나무가 제 뿌리를 지켜야, 어린 나무도 그 그늘에서 자랍니다.",
  "도와줄 것과 맡길 것을 나누십시오. 그것은 사랑을 줄이는 일이 아니라, 사랑을 오래 하는 방법입니다."]),
 (f"{W} and her grown son sitting side by side on a park bench, talking calmly, warm autumn sunlight", "w", [
  "이번 달부터 손주는 일주일에 두 번만 봐 줄게. 미안해하지 않고, 그렇게 말해 볼게요.",
  "+|그래도 손주 얼굴은 자주 보고 싶어요. 그건 제가 좋아서 하는 일이니까요."]),

 # Q6 바보 같다 [10.16][7.15][11.18]
 ("c6", "c", ["여섯 번째요. 가끔은, 착하게 살아온 제가 바보 같아요."]),
 (f"{W} looking at her reflection in a bathroom mirror in the morning, a quiet self-doubting face, soft light", "w", [
  "남들은 영리하게 사는데, 나만 바보처럼 산 것 같아요.",
  "이제라도 독하게 살아야 하나, 그런 생각까지 듭니다."]),
 (f"{EMP} holding up a small green emerald gem between his fingers by a clay oil lamp, looking at it with a gentle smile, Roman study", "e", [
  "착함은 어리석음이 아닙니다. 다만 착함에도, 눈이 있어야 합니다.",
  "누가 무엇을 하든, 무슨 말을 하든, 나는 선해야 한다. [7.15]",
  "에메랄드가 늘 이렇게 말하는 것처럼. 누가 무엇을 하든, 나는 에메랄드로서 내 빛깔을 지킨다. [7.15]"]),
 ("a single green emerald gem resting on rough ancient stone in a beam of warm sunlight" + NOP, "r", [
  "남이 알아주지 않아도, 에메랄드는 에메랄드입니다.",
  "독해질 필요는 없습니다. 당신의 착함은 버릴 것이 아니라, 당신의 빛깔입니다."]),
 (f"{EMP} standing calmly with a gentle face while an angry Roman senator gestures at him in a marble hall", "e", [
  "나는 이렇게도 썼습니다.",
  "친절은, 그것이 진실하고 꾸밈이 없을 때 누구도 이길 수 없다. [11.18]",
  "억지로 웃는 착함은 지치지만, 진심에서 나온 착함은 꺾이지 않습니다.",
  "+|화를 내는 사람 앞에서도 나는 온화함을 지키려 했습니다. 약해서가 아니라, 그것이 가장 강한 것이기 때문입니다."]),
 (f"{EMP} looking straight ahead with a warm encouraging face in golden light, Roman garden", "e", [
  "좋은 사람이란 어떤 사람인가를, 더 이상 논하지 마라. 그런 사람이 되어라. [10.16]",
  "당신은 이미 그런 사람이 되려고 평생을 살았습니다. 이제는 그 사람을, 당신 자신도 아껴 주십시오."]),

 # Q7 어떻게 살까 — 세 가지 [에픽테토스]
 ("c7", "c", ["마지막으로 묻고 싶어요. 그럼 저는, 이제 어떻게 살아야 할까요?"]),
 (f"{W} sitting by a sunny window with a notebook and pen, looking up with a hopeful curious face", "w", [
  "착함을 버리고 싶지는 않아요. 그런데 더는 손해 보며 살고 싶지도 않습니다."]),
 (f"{EMP} reading a scroll in a bright Roman library with niches of rolled scrolls, attentive face", "e", [
  "내가 젊을 때 배운 철학자, 에픽테토스는 이렇게 가르쳤습니다.",
  "어떤 것은 우리에게 달려 있고, 어떤 것은 우리에게 달려 있지 않다. [에픽테토스 「엥케이리디온」 1]",
  "남이 고마워하는지는, 당신에게 달려 있지 않습니다. 당신이 어떤 사람으로 사는지는, 당신에게 달려 있습니다."]),
 (f"{EMP} holding up three fingers gently while explaining, seated in a sunny Roman villa room, kind face", "e", [
  "그러니 세 가지만 기억하십시오.",
  "첫째, 부탁을 받으면 바로 대답하지 말고, 하루를 두고 생각하십시오.",
  "둘째, 베푼 것은 장부에 적지 마십시오. 대신 줄 수 있는 만큼만 주십시오.",
  "셋째, 하루에 한 번은, 당신 자신에게도 착하게 대하십시오.",
  "셋 가운데 하나만 지켜도, 내일의 당신은 오늘보다 조금 덜 지칠 겁니다."]),
 ("a clear mountain stream flowing over smooth stones in bright morning sun, green moss" + NOP, "n", [
  "착함을 버리는 것이 아닙니다. 착함에, 울타리를 치는 것입니다.",
  "울타리가 있는 정원이라야, 꽃이 오래 핍니다."]),

 # 맺음
 (f"{W} smiling softly while watering flowers on a sunny apartment balcony, a relieved peaceful face", "w", [
  "황제님, 이제 조금 알 것 같아요.",
  "착한 게 잘못이 아니었네요. 제 착함을, 남에게만 쓰고 저에게는 한 번도 안 쓴 게 문제였어요.",
  "그동안 참 애썼다고, 저 자신에게 처음으로 말해 주고 싶어요."]),
 (f"{EMP} smiling gently in a Roman garden at golden hour, warm light, relaxed shoulders", "e", [
  "그렇습니다. 나는 매일 나에게 이렇게 일렀습니다.",
  "단순하고, 선하고, 순수하고, 진지하며, 꾸밈없고, 정의를 사랑하고, 친절하고, 다정하게. 그렇게 너 자신을 지켜라. [6.30]",
  "그 다정함의 목록에, 오늘부터는 당신 자신의 이름도 적어 두십시오."]),
 (f"{W} walking along a riverside path at sunset with light steps, a calm content smile", "w", [
  "부탁은 하루 두고 생각하고, 베푼 건 잊고, 하루 한 번은 나에게 착하게.",
  "오늘 밤에는, 저 자신에게 먼저 따뜻한 차 한 잔을 타 줄게요."]),
 (f"{EMP} smiling gently at the viewer in a Roman garden at golden hour, warm light", "e", [
  "착한 사람이 손해를 보는 세상이 아니라, 착한 사람이 자신을 지키는 세상이기를.",
  "매일 밤, 황제처럼 생각하십시오."]),
]

# 12/4 격자 점검 뒤 다시 만들 장면: {그룹 번호: 새 장면}
REDO = {13: f"{EMP} sitting at a rough wooden desk holding an unrolled papyrus scroll in both hands, reading thoughtfully, plain Roman study with stone walls, light from a small window, no kettle, no teapot, no pen",
        45: f"{EMP} explaining earnestly with one open hand raised palm up, seated in a sunny Roman villa room with stone walls, kind face, no hand gestures with fingers"}   # 12/4 격자: 13 연필 같은 펜, 45 브이 손짓

SRC_RE = re.compile(r"\s*\[([^\]]+)\]\s*$")


def rows():
    out = []; n = 0; m0 = 0; x = 0   # 12/4: 길이 보충 줄("+|")은 x01~ 키 — 기존 줄 키(q001~)와 재녹음 표시가 밀리지 않게
    for g, (scene, kind, lines) in enumerate(G, 1):
        if kind == "c": img = scene
        else:
            img = f"lf5{ {'e': 'e', 'w': 'w'}.get(kind, 's') }_{g:02d}"
            if g in REDO: img, scene = f"lf5{'m' if g == 13 else 'n'}_{g:02d}", REDO[g]   # 13 은 두 번째 다시 만들기(lf5m_)
        for t in lines:
            n += 1
            if t.startswith("+|"): t = t[2:]; x += 1; key = f"x{x:02d}"
            else: m0 += 1; key = f"q{m0:03d}"
            m = SRC_RE.search(t); src = m.group(1) if m else None
            out.append({"k": key, "n": n, "g": g, "img": img, "scene": scene, "kind": kind, "emp": kind in EV,
                        "text": SRC_RE.sub("", t).strip(), "src": src})
    return out


def jobs():
    E_, W_, S_ = [], [], []; seen = set()
    for r in rows():
        if r["kind"] == "c" or r["img"] in seen: continue
        seen.add(r["img"])
        if r["kind"] == "e":
            p = EMP_ID + " " + r["scene"] + ". " + ROMAN; assert len(p) <= 900, (r["img"], len(p))
            E_.append({"id": r["img"], "kind": "image", "endpoint": "xai/grok-imagine-image-2.0", "ref": [EMP_REF], "body": {"aspect_ratio": "16:9", "prompt": p}})
        elif r["kind"] == "w":
            p = W_ID + " " + r["scene"] + ". " + MODERN; assert len(p) <= 900, (r["img"], len(p))
            W_.append({"id": r["img"], "kind": "image", "endpoint": "xai/grok-imagine-image-2.0", "ref": [W_REF], "body": {"aspect_ratio": "16:9", "prompt": p}})
        else:
            p = r["scene"] + ". " + {"r": ROMAN, "n": NATURE, "m": MODERN}[r["kind"]]; assert len(p) <= 780, (r["img"], len(p))
            S_.append({"id": r["img"], "kind": "image", "endpoint": "z-image/turbo", "raw_prompt": True, "body": {"prompt": p, "aspect_ratio": "16:9"}})
    return E_, W_, S_


def gen():
    E_, W_, S_ = jobs(); R_ = rows(); gd = os.path.join(ROOT, "scripts/side/gen")
    if len(sys.argv) > 2 and sys.argv[2] == "redo":
        J = [j for j in E_ + W_ + S_ if j["id"].startswith("lf5m_")]
        json.dump(J, open(os.path.join(gd, "EDL261204-lf05n.json"), "w"), ensure_ascii=False, indent=1); print(f"다시 만들 그림 {len(J)}장"); return
    if len(sys.argv) <= 2 or sys.argv[2] == "img":
        json.dump(E_, open(os.path.join(gd, "EDL261204-lf05e.json"), "w"), ensure_ascii=False, indent=1)
        json.dump(W_ + S_, open(os.path.join(gd, "EDL261204-lf05w.json"), "w"), ensure_ascii=False, indent=1)
    if len(sys.argv) <= 2 or sys.argv[2] == "voice":
        V = []
        for r in R_:
            rt = r["k"] in RETAKE
            V.append({"name": r["k"], "id": EMPV if r["emp"] else QV, "line": r["text"], "emotion": "tonedown",
                      "tempo": 0.9 if rt else TEMPO, **({"take": RETAKE[r["k"]]} if rt else {})})
        json.dump({"requested": "2026-12-04T09:30", "note": "lf05 문답 대화극 — 현대인 지선 0.86 + 황제 명일 0.86", "tag": TAG, "keep": True,
                   "lang": "kor", "model": "ssfm-v30", "emotion": "tonedown", "tempo": 1.0, "voices": V},
                  open(os.path.join(ROOT, "scripts/side/voices_req.json"), "w"), ensure_ascii=False, indent=1)
    print(f"그림 황제 {len(E_)}장 · 현대인 {len(W_)}장 · 배경 {len(S_)}장 · 녹음 {len(R_)}줄(황제 {sum(r['emp'] for r in R_)}) · 글자 {sum(len(r['text']) for r in R_)}")


def subs_of(txt):
    out = []
    for s in re.split(r"(?<=[.?])\s+", txt.strip()):
        if len(s) <= 40 or ", " not in s: out.append(s); continue
        parts = s.split(", "); best = min(range(1, len(parts)), key=lambda i: abs(len(", ".join(parts[:i])) - len(s) / 2))
        out += [", ".join(parts[:best]) + ",", ", ".join(parts[best:])]
    return out


def label(src):
    if not src[0].isdigit(): return src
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
            shots.append({"type": "card", "num": f"Q{num}", "num_size": 200, "title": ttl, "en": en, "voice": [r["k"] for r in rs], "dur": 4.5,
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
         "intro": {"logo": "docs/emperor/profile_final.png"}, "monologue_fx": "highpass=f=70,", "narr_fx": "", "voice_gain": {"mono": 3.8, "narr": 1.2, "cast": 1.2},
         "cap_scale": 1.35, "corner_logo": "scripts/side/ed_long/corner_logo.png",
         "id": "edl_lf05", "voice_dir": f"social/side/voice_samples/{TAG}", "voice_files": vf, "subs": subs,
         "monologue_voices": [r["k"] for r in R_ if r["emp"]], "music": mus, "shots": shots, "cast_voices": [r["k"] for r in R_ if not r["emp"]]}
    json.dump(S, open(os.path.join(HERE, "spec_lf05.json"), "w"), ensure_ascii=False, indent=1)
    print(f"장면 {n}개")


if __name__ == "__main__":
    {"gen": gen, "spec": spec}[sys.argv[1]]()
