"""롱폼 B 목록 낭독 lf13 (12/13 17:30) 「이익 앞에서 양심을 지키는 사람의 7가지 | 명상록」
계획 ed_longform_plan 12/13 행: 3권 · 출발점 3.7 3.12 외 3권 안 쓴 절(모두 안 쓴 절이라 그대로 쓴다). 주인공 권 3권(앞 편 lf12 는 10권).
인용 절은 전부 ed_verse_use 장부에서 안 쓴 절(verse_pool.py pool): 3.7 3.8 3.16 3.6 9.4 9.2 3.12 7.28 7.44 7.45.
황제(명일) 한 목소리, 속도 0.86 + 줄 사이 쉼 1.3초. 대표 12/6: 소개 없이 0초부터 본론, 항목마다 실제 사례 + 새 구절 + 오늘 할 일 한 줄.
실제 사례 출처:
 레굴루스 — 카르타고의 포로, 포로 교환 협상을 맹세하고 로마에 와서 원로원에 교환 반대를 권한 뒤 맹세대로 돌아감(키케로 『의무론』 3.99~100),
 리비우스 드루수스 — 팔라티누스 집을 짓는 건축가에게 '내가 무엇을 하든 모두가 볼 수 있게 지어 달라'(벨레이우스 파테르쿨루스 『로마사』 2.14),
 파브리키우스 — 피로스의 금을 거절, 다음 날 코끼리에도 '어제는 금이, 오늘은 짐승이 나를 움직이지 못한다'(플루타르코스 『피로스 전』 20),
 스파르타의 글라우코스 — 맡은 돈을 거짓 맹세로 가지려 델포이에 물음, '신을 떠본 것과 저지른 것은 같다', 자손이 끊김(헤로도토스 『역사』 6.86),
 마르쿠스가 전쟁 비용을 원로원에 정식으로 청함 '우리가 사는 집조차 여러분의 것'(카시우스 디오 『로마사』 71(72).33),
 아리스테이데스 — 글 모르는 농부의 도편에 자기 이름을 써 줌(플루타르코스 『아리스테이데스 전』 7),
 소크라테스 — 30인 정권의 살라미스의 레온 체포 명령을 거부하고 집으로 감(플라톤 『소크라테스의 변론』 32c~d).
황제(e)와 현대 장면(m)은 한 화면에 섞지 않는다.

저장소 루트에서:
  python3 scripts/side/ed_long/lf13.py gen    → scripts/side/gen/EDL261213-lf13{e,s}.json(그림·썸네일) + voices_req.json(tag lf13)
  python3 scripts/side/ed_long/lf13.py spec   → spec_lf13.json
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
TAG = "lf13"
PFX = "lf13"
DAY = "261213"
EMPV = "tc_62d66c2d1523be99355fda02"   # 명일(황제) — 한 목소리
TEMPO = 0.86
GAP = 1.3
RETAKE = {"d035": 2}   # 12/13 조각 검사: d035 끝소리 끌기 1.48초 → 문장을 동사로 끝나게 바꿔 take 2 · 0.9
TITLE = "이익 앞에서 양심을 지키는 사람의 7가지 | 명상록"
THESIS = "약속과 양심을 깨게 하는 이익은 이익이 아니니, 숨길 곳이 필요한 일은 하지 말고 손해보다 옳은지를 먼저 물어라"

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
M = "a Korean man about 57 with short salt-and-pepper hair, rimless glasses and a grey suit"
W = "a Korean woman about 58 with shoulder-length wavy hair and a beige cardigan"

CARDS = {1: ("약속을 깨게 하는 이익은 이익이 아니다", "Never value what makes you break your promise"),
         2: ("커튼 뒤가 필요한 일은 하지 마라", "Nothing that seeks a hiding-place"),
         3: ("정의보다 큰 이익은 없다", "Nothing better than justice"),
         4: ("남을 속이면 내가 먼저 다친다", "He who does wrong wrongs himself"),
         5: ("맡은 것은 돌려줄 것처럼 다뤄라", "As if bound to give it back"),
         6: ("아무도 몰라줘도 바른 쪽에 서라", "Content with doing what is just"),
         7: ("손해보다 옳은지를 먼저 물어라", "Only whether it is just or unjust")}

# (장면, 종류, [줄...]) 종류: e=황제(grok+ref, 로마) / r=로마 배경·로마인(z-image, 황제 없음) / g=그리스 / m=현대(z-image) / n=자연 / c=번호 카드
# 줄 끝 [권.절] = 화면 위 출처 표기. 한 줄 = 녹음 한 줄.
G = [
 # ── 0초: 핵심 한 줄
 (f"close-up of {M}'s hand holding a red name seal stamp frozen just above a document on an office desk, a thick white envelope pushed toward him across the desk, warm afternoon window light", "m", [
  "양심은 큰돈 앞에서가 아니라, 아무도 모를 것 같은 작은 이익 앞에서 먼저 무너집니다.",
  "서류에 도장 하나만 찍으면 일이 쉽게 풀리고, 영수증 한 장만 바꾸면 몇만 원이 남고, 모른 척 한 번만 하면 모두가 편해지는 순간이 있습니다.",
  "그 순간 우리 안에서는, 이 정도는 괜찮다는 목소리와 그래도 이건 아니라는 목소리가 함께 들립니다."]),
 (f"{EMP} sitting at a wooden table in a plain stone office of the palace in the morning, a pile of sealed scrolls and a bronze coin box beside him, resting his chin on his hand with a serious, thoughtful face", "e", [
  "제국의 금고와 수많은 사람의 생사를 손에 쥐었던 한 사람도, 그 두 목소리 사이에서 날마다 자신을 다잡았습니다.",
  "그는 이익이 양심을 부를 때 붙잡을 생각들을, 자기 자신에게 쓰는 글에 거듭 적어 두었습니다.",
  "그 생각들을 일곱 가지로 나누어, 그가 직접 적은 문장과 역사에 남은 실제 이야기로 짚어 보겠습니다."]),

 # ── 1. 약속을 깨게 하는 이익은 이익이 아니다 [3.7]
 ("c1", "c", ["첫 번째. 약속을 깨게 하는 이익은, 이익이 아닙니다."]),
 (f"{M} sitting in his office holding a phone to his ear, looking down at a contract on the desk with a torn, hesitant face, bright office light", "m", [
  "예를 들어 오래 거래해 온 곳과 말로 약속을 해 두었는데, 다른 곳에서 훨씬 좋은 조건을 들고 찾아옵니다.",
  "계약서에 도장을 찍은 것도 아니니, 말만 조금 바꾸면 남는 돈이 몇 배가 됩니다.",
  "다들 이 정도는 한다는 생각이 머리를 스칩니다."]),
 ("a grey-haired Roman general in a plain toga walking away through a crowd at a stone city gate toward the harbour, his wife and young children reaching out to him in tears, senators watching gravely, morning light", "r", [
  "이천이백여 년 전, 로마의 장군 레굴루스는 카르타고와의 전쟁에서 포로가 되었습니다.",
  "카르타고는 그를 로마로 보내며 맹세를 받았습니다. 포로 교환을 이루지 못하면, 반드시 카르타고로 돌아오라고.",
  "로마에 온 그는 원로원에서 오히려 교환을 하지 말라고 말했습니다. 젊은 적장들을 돌려주는 것은 로마에 손해라고 보았기 때문입니다.",
  "가족과 친구들이 붙잡았지만, 그는 맹세를 지켜 적에게로 돌아갔고, 그곳에서 끔찍한 죽음을 맞았다고 전해집니다. 키케로가 『의무론』에 남긴 이야기입니다."]),
 (f"{EMP} reading a scroll by a {LAMP} on a wooden table inside a plain Roman army tent at night, a grave, resolute face", "e", [
  "황제는 이 이치를 이렇게 적었습니다.",
  "약속을 깨게 하거나, 스스로에 대한 존중을 잃게 하거나, 누군가를 미워하고 의심하고 저주하게 하거나, 겉과 속이 다르게 만드는 것을, 결코 너에게 이로운 것으로 여기지 마라. [3.7]",
  "이익이 크게 보일수록, 그 이익이 나에게서 무엇을 가져가는지를 먼저 따져 보라는 말입니다."]),
 (f"{M} sitting at his kitchen table in the early morning writing two short columns in a small notebook with a pen, a cup of coffee beside him, a calm, resolved face, bright window light", "m", [
  "오늘 할 일은 하나입니다. 마음에 걸려 있는 약속 하나를 떠올리고, 그 약속을 지키면 잃는 것과 깨면 잃는 것을 나란히 적어 보십시오.",
  "돈으로 적히는 손해는 다시 벌 수 있지만, 깨진 약속으로 잃은 믿음은 좀처럼 다시 벌리지 않습니다."]),

 # ── 2. 커튼 뒤가 필요한 일은 하지 마라 [3.7][3.8][3.16]
 ("c2", "c", ["두 번째. 커튼 뒤가 필요한 일은, 하지 마십시오."]),
 (f"{M} standing at a restaurant counter at night paying with a card, glancing over his shoulder at his family at a table behind him, a slightly uneasy face, warm restaurant light", "m", [
  "예를 들어 가족과 저녁을 먹고 회사 카드로 계산한 뒤, 영수증에는 거래처 접대라고 적습니다.",
  "아무도 확인하지 않으리라는 걸 알지만, 이상하게 그 영수증만은 서랍 깊숙이 넣어 두게 됩니다.",
  "숨기고 싶어진다는 것, 그것이 이미 대답입니다."]),
 ("a Roman nobleman in a white toga with a purple stripe standing on a half-built stone house on the Palatine hill, talking with an architect who holds a wax tablet of plans, the open city below, bright morning", "r", [
  "로마의 호민관 리비우스 드루수스가 팔라티누스 언덕에 집을 지을 때였습니다.",
  "건축가가 말했습니다. 바깥에서 아무도 안을 들여다볼 수 없도록, 사람들의 눈을 피할 수 있게 지어 드리겠습니다.",
  "드루수스는 대답했습니다. 그런 재주가 있다면, 오히려 내가 무엇을 하든 모든 사람이 볼 수 있도록 지어 주시오.",
  "역사가 벨레이우스 파테르쿨루스가 『로마사』에 남긴 말입니다."]),
 (f"{EMP} walking through an open sunlit stone colonnade with wide open doors on every side, bright daylight pouring in, a clear, untroubled face", "e", [
  "황제도 숨을 곳이 필요한 삶을 경계했습니다. 같은 글에서 그는, 벽과 커튼이 필요한 것은 무엇이든 바라지 말라고 적었습니다. [3.7]",
  "스스로를 다스리고 깨끗이 한 사람의 마음에는, 썩은 것도 더러운 것도, 덮어 둔 채 곪은 상처도 없다. 비난받을 것도, 숨을 곳을 찾는 것도 없다. [3.8]",
  "그리고 경고했습니다. 나라를 배신하는 자들도, 닫힌 문 뒤에서 부끄러운 일을 하는 자들도, 머리를 쓰는 재주만큼은 가지고 있다. [3.16]",
  "똑똑함이 양심을 대신하지는 못한다는 말입니다."]),
 (f"{W} standing at her front door in the morning holding the door wide open, sunlight streaming into the hallway, a light, relieved smile", "m", [
  "오늘은 무언가를 하기 전에 이렇게 물어 보십시오. 이 일을 가족이 옆에서 지켜본다면, 나는 똑같이 할 수 있을까.",
  "망설여진다면, 그 일에는 이미 커튼이 필요하다는 뜻입니다."]),

 # ── 3. 정의보다 큰 이익은 없다 [3.6]
 ("c3", "c", ["세 번째. 정의보다 큰 이익은, 없습니다."]),
 (f"{M} sitting across a meeting table from a smiling businessman who slides a thick white envelope toward him, {M} leaning back with a wary, stiff face, bright office light", "m", [
  "예를 들어 결재 서류를 넘기는데, 상대가 잘 좀 봐 달라며 조용히 두툼한 봉투를 내밉니다.",
  "받아도 아무도 모를 것 같고, 거절하면 일이 껄끄러워질 것 같습니다."]),
 ("inside a large ancient war tent, a proud Greek king in a bronze crown and rich purple cloak offering an open wooden chest of gold coins to a plain, lean Roman envoy in a simple wool toga who refuses with a calm raised hand, warm lamp light", "g", [
  "그리스의 왕 피로스가 로마와 싸우던 때, 로마의 사절 파브리키우스가 포로 문제로 그의 진영을 찾았습니다.",
  "피로스는 그가 가난하다는 것을 알고, 따로 불러 많은 금을 내밀었습니다. 파브리키우스는 받지 않았습니다.",
  "다음 날 피로스는 커다란 코끼리를 휘장 뒤에 숨겨 두었다가, 갑자기 그의 머리 위에서 울부짖게 했습니다.",
  "파브리키우스는 조용히 웃으며 말했습니다. 어제는 당신의 금이, 오늘은 당신의 짐승이, 나를 움직이지 못하는군요. 플루타르코스의 『영웅전』에 남은 이야기입니다."]),
 (f"{EMP} standing on the steps of a Roman law court in the bright morning sun, a balance scale of bronze on a stone pedestal beside him, looking down at the forum with a firm face", "e", [
  "황제는 무엇을 가장 앞에 둘지 분명히 적어 두었습니다.",
  "사람의 삶에서 정의와 진실과 절제와 용기보다 더 나은 것을 찾았다면, 온 마음으로 그쪽으로 가라. [3.6]",
  "그러나 그보다 나은 것이 보이지 않는다면, 다른 어떤 것에도 자리를 내주지 마라. 사람들의 칭찬도, 권력도, 즐거움도, 그것과 견주게 두어서는 안 된다.",
  "한 번 그쪽으로 기울기 시작하면, 너의 진짜 좋은 것을 흔들림 없이 고를 수 없게 된다."]),
 (f"{M} standing by an office window in the morning, saying something politely but firmly with one hand raised slightly, a clear, dignified face, bright daylight", "m", [
  "오늘은 거절의 말을 미리 한 문장 만들어 두십시오. 마음은 감사하지만, 이건 받을 수 없습니다.",
  "준비된 한 문장이, 흔들리는 순간의 나를 지켜 줍니다."]),

 # ── 4. 남을 속이면 내가 먼저 다친다 [9.4][9.2]
 ("c4", "c", ["네 번째. 남을 속이면, 가장 먼저 내가 다칩니다."]),
 (f"{W} lying awake in bed at night staring at the ceiling, her phone glowing face down on the bedside table, a troubled, sleepless face, soft dim warm lamp light", "m", [
  "예를 들어 타던 차를 팔면서, 크게 사고가 났던 이력을 슬쩍 빼고 말합니다.",
  "몇백만 원을 더 받았지만, 그날부터 그 차가 어디서 고장 나지는 않을까, 전화가 오지는 않을까 마음이 편하지 않습니다."]),
 ("a Spartan man in a red wool cloak kneeling before a priestess seated on a tripod inside a dim ancient Greek temple at Delphi, smoke rising, columns of stone, golden light from the doorway", "g", [
  "헤로도토스의 『역사』에는 스파르타 사람 글라우코스의 이야기가 나옵니다.",
  "정직하기로 이름난 그에게, 밀레토스의 한 사람이 큰돈을 맡겼습니다. 세월이 흘러 그 사람의 아들들이 증표를 들고 돈을 찾으러 왔습니다.",
  "글라우코스는 기억나지 않는다며 돌려보낸 뒤, 델포이의 신탁에 물었습니다. 맹세하고 모른다고 하면, 이 돈을 가져도 되겠느냐고.",
  "신탁은 거짓 맹세를 한 자의 집안은 끊어진다고 답했습니다. 그가 용서를 빌자, 신탁은 말했습니다. 신을 떠본 것과 실제로 저지른 것은 같다.",
  "그는 돈을 돌려주었지만, 헤로도토스는 스파르타에 그의 자손이 하나도 남지 않았다고 적었습니다."]),
 (f"{EMP} sitting alone on a stone bench in a quiet Roman garden at dusk, a scroll resting on his knee, looking into the distance with a sober, reflective face", "e", [
  "황제는 같은 이치를 짧게 적었습니다.",
  "잘못을 저지르는 사람은 자기 자신에게 잘못을 저지른다. 불의를 행하는 사람은 자기를 나쁘게 만들기에, 자기에게 불의를 행하는 것이다. [9.4]",
  "또 이렇게도 적었습니다. 거짓과 위선과 사치와 오만의 맛을 한 번도 보지 않고 세상을 떠나는 것이, 사람에게 가장 복된 일이다. [9.2]"]),
 (f"{W} at a small neighbourhood shop counter in the morning handing back extra change to a surprised shopkeeper, both smiling, bright daylight", "m", [
  "오늘은 최근에 대충 넘어간 작은 거짓 하나를 바로잡아 보십시오. 잘못 받은 거스름돈, 부풀린 숫자, 둘러댄 핑계 하나면 됩니다.",
  "작은 거짓 하나를 바로잡을 때마다, 밤에 잠드는 일이 조금씩 가벼워집니다."]),

 # ── 5. 맡은 것은 돌려줄 것처럼 다뤄라 [3.12]
 ("c5", "c", ["다섯 번째. 맡은 것은, 언제든 돌려줄 것처럼 다루십시오."]),
 (f"{W} sitting at her dining table in the evening counting cash from a club fund envelope beside an open bankbook, pausing with a conflicted face, warm lamp light", "m", [
  "예를 들어 오래된 모임의 총무를 맡아, 회비 통장을 내가 관리하게 되었습니다.",
  "잠깐 빌려 쓰고 다음 달에 채워 두면 아무도 모를 것 같은 날이 옵니다.",
  "맡은 돈이 내 돈처럼 느껴지는 순간, 양심은 가장 조용하게 무너집니다."]),
 (f"{EMP} standing and speaking in the Roman senate house before rows of seated senators in white togas, one hand open toward them, an earnest, humble face, sunlight from high windows", "e", [
  "황제가 북쪽 전쟁에 다시 나서기 전, 큰 전쟁 비용이 필요했습니다. 나라 금고의 돈은 사실상 그의 뜻대로 쓸 수 있었습니다.",
  "그런데도 그는 원로원에 나가, 금고의 돈을 써도 되겠느냐고 정식으로 물었습니다.",
  "카시우스 디오의 『로마사』에 따르면, 그는 이렇게 말했습니다. 우리에게는 우리 것이 하나도 없습니다. 우리가 사는 이 집조차 여러분의 것입니다."]),
 (f"{EMP} reading a scroll at a wooden table by a sunny window in a plain stone room in the morning, a calm, clear face", "e", [
  "그리고 자기 자신에게는 이렇게 일렀습니다.",
  "눈앞의 일을 바른 이성에 따라 진지하게, 힘껏, 차분하게 하라. 네 안의 신성한 부분을, 당장 돌려주어야 할 것처럼 깨끗하게 지켜라. [3.12]",
  "말 한마디, 소리 하나에도 영웅다운 진실을 담는다면, 너는 행복하게 살 것이다. 그리고 아무도 이것을 막을 수 없다."]),
 (f"close-up of {W}'s hands neatly placing a bankbook and a small envelope into a wooden drawer with a written label, warm morning window light" + HANDS, "m", [
  "오늘은 내가 맡고 있는 남의 것, 돈이든 물건이든 비밀이든, 하나를 떠올려 그대로 잘 있는지 확인해 보십시오.",
  "돌려줄 날을 생각하며 다루면, 손이 저절로 깨끗해집니다."]),

 # ── 6. 아무도 몰라줘도 바른 쪽에 서라 [3.16][7.28]
 ("c6", "c", ["여섯 번째. 아무도 알아주지 않아도, 바른 쪽에 서십시오."]),
 (f"{M} sitting alone at the end of a long meeting table, colleagues around the table turned away from him with cold faces, he keeps his back straight with a quiet, steady face, bright office light", "m", [
  "예를 들어 회의에서 다들 넘어가자는 숫자를, 혼자 이건 틀렸다고 말합니다.",
  "그날부터 말을 걸어 주는 사람이 줄고, 융통성 없는 사람이라는 말이 들려옵니다."]),
 ("an ancient Athenian marketplace on voting day, a dignified older Greek man in a plain cloak writing on a broken clay pottery shard for a rough illiterate farmer in a tunic who holds it out to him, citizens crowding around, bright morning sun", "g", [
  "아테네에는 정의로운 사람이라는 별명으로 불린 아리스테이데스가 있었습니다.",
  "사람들이 도편 추방 투표를 하던 날, 글을 모르는 한 농부가 그에게 질그릇 조각을 내밀며, 여기에 아리스테이데스라고 써 달라고 했습니다.",
  "그가 그 사람이 당신에게 무슨 잘못을 했느냐고 묻자, 농부는 말했습니다. 아무 잘못도 없소. 다만 어딜 가나 정의로운 사람이라고 부르는 소리가 듣기 싫을 뿐이오.",
  "아리스테이데스는 아무 말 없이 조각에 자기 이름을 써서 돌려주었습니다. 플루타르코스의 『영웅전』에 남은 장면입니다."]),
 (f"{EMP} standing alone on a quiet hill above a Roman town at golden evening, wind moving his red cloak, a peaceful, self-possessed face", "e", [
  "황제는 이런 사람을 이렇게 그렸습니다.",
  "진실에 어긋나는 말을 하지 않고, 정의에 어긋나는 일을 하지 않는다. 모든 사람이 그가 소박하게 산다는 것을 믿어 주지 않아도, 그는 누구에게도 화내지 않고 자기 길을 간다. [3.16]",
  "그리고 덧붙였습니다. 네 안으로 물러나라. 다스리는 이성은 옳은 일을 할 때 스스로 만족하고, 그것으로 평온을 얻는다. [7.28]"]),
 (f"{M} walking home alone along a quiet tree-lined street at sunset with his jacket over his shoulder, a small, contented smile, warm golden light", "m", [
  "오늘은 남이 알아주지 않았던 바른 선택 하나를 떠올리고, 스스로에게 잘했다고 말해 주십시오.",
  "박수는 밖에서 오지 않아도 됩니다. 평온은 안에서 옵니다."]),

 # ── 7. 손해보다 옳은지를 먼저 물어라 [7.44][7.45]
 ("c7", "c", ["일곱 번째. 손해를 계산하기 전에, 옳은지를 먼저 물으십시오."]),
 (f"{M} standing in an office corridor holding a printed report, looking back toward a closed glass office door with a tense, torn face, bright fluorescent and window light", "m", [
  "예를 들어 윗사람이 조용히 불러, 보고서의 숫자를 조금만 고쳐 달라고 합니다.",
  "거절하면 승진이 늦어질 수도 있고, 자리가 불편해질 수도 있습니다. 머릿속에서 손익 계산이 빠르게 돌아갑니다."]),
 ("an old barefoot Greek philosopher with a snub nose and a white beard in a plain cloak calmly walking away down a sunny Athenian street toward home, four other men in cloaks heading the opposite way toward the harbour, bright afternoon", "g", [
  "아테네가 서른 명의 독재자에게 다스려지던 때, 그들은 소크라테스와 다른 네 사람을 불러 살라미스의 레온을 잡아 오라고 명령했습니다. 그를 죽이기 위해서였습니다.",
  "다른 네 사람은 살라미스로 갔지만, 소크라테스는 그냥 집으로 돌아갔습니다.",
  "훗날 법정에서 그는 말했습니다. 그 정권이 곧 무너지지 않았다면, 나는 그 일로 죽었을지도 모릅니다. 그러나 나는 죽음보다, 옳지 않은 일을 하는 것을 더 마음에 두었습니다.",
  "플라톤의 『소크라테스의 변론』에 남은 말입니다."]),
 (f"{EMP} reading a scroll by a {LAMP} on a wooden table in a plain stone room at night, a deeply serious, determined face", "e", [
  "황제는 소크라테스의 말을 자기 글에 그대로 옮겨 적었습니다.",
  "조금이라도 쓸모 있는 사람이라면 살고 죽는 위험을 따져서는 안 된다. 무엇을 하든, 그것이 옳은지 그른지, 좋은 사람의 일인지 나쁜 사람의 일인지만 보아야 한다. [7.44]",
  "사람이 가장 좋다고 여겨 스스로 선 자리, 또는 맡겨진 자리가 있다면, 거기 머물러 위험을 견뎌야 한다. 죽음도 그 무엇도, 자리를 버리는 부끄러움보다 앞세우지 말고. [7.45]"]),
 (f"{M} sitting at his desk in the morning setting down a printed report and looking up with a clear, settled face, sunlight across the desk", "m", [
  "오늘은 결정을 앞두고, 손익을 따지기 전에 이 질문부터 해 보십시오. 이것은 옳은가.",
  "그 질문에 먼저 답한 사람은, 나중에 손해를 보더라도 자기 자신을 잃지는 않습니다."]),

 # ── 정리
 ("a bronze balance scale standing on a stone table in an empty sunlit Roman courtyard at golden morning, its two pans perfectly level, soft light and long shadows" + NOP, "r", [
  "다시 짚어 보겠습니다.",
  "첫째, 약속을 깨게 하는 이익은 이익이 아닙니다.",
  "둘째, 커튼 뒤가 필요한 일은 하지 마십시오.",
  "셋째, 정의보다 큰 이익은 없습니다.",
  "넷째, 남을 속이면 가장 먼저 내가 다칩니다.",
  "다섯째, 맡은 것은 언제든 돌려줄 것처럼 다루십시오.",
  "여섯째, 아무도 알아주지 않아도 바른 쪽에 서십시오.",
  "일곱째, 손해를 계산하기 전에 옳은지를 먼저 물으십시오."]),
 # ── 맺음
 (f"{EMP} standing on a palace terrace at dusk looking over the lights of Rome, a {LAMP} on the stone ledge beside him, a calm, peaceful face", "e", [
  "이익은 지나가지만, 이익 앞에서 내가 어떤 사람이었는지는 남습니다.",
  "황제는 금고의 열쇠를 쥐고도, 그 안의 것이 자기 것이 아니라는 사실을 끝까지 잊지 않으려 했습니다.",
  "오늘 조금 손해를 보았더라도, 숨길 것 없는 하루는 누구 앞에서도 고개를 들게 해 줍니다.",
  "오늘 밤에는 커튼이 필요 없었던 하루를 떠올리며, 편히 쉬시기 바랍니다."]),
]

# 썸네일 전용 새 장면 — 감정이 강한 얼굴 클로즈업, 얼굴이 화면 오른쪽 40%를 채우게, 밝고 채도 높게.
# t1 현대 50대 남자, 돈봉투를 앞에 두고 흔들리는 얼굴 / t2 황제, 정면을 쏘아보는 경고 / t3 현대 60대 여자, 억울함을 삼킨 눈물 맺힌 쓴웃음
FACE = ("Extreme close-up portrait: the face fills the right 40 percent of a horizontal 16:9 frame, eyes level with the upper third, "
        "the left 60 percent of the frame a soft out-of-focus plain background with no objects. Bright vivid saturated colours, "
        "crisp sharp detail on the skin and eyes, strong emotional expression. No text, no letters, no logos.")
THUMBS = {
 f"{PFX}t_1": "a Korean man about 56 with short salt-and-pepper hair, close-up of his face with wide startled eyes darting sideways, sweat on his forehead, lips pressed tight in temptation and guilt, "
              "bright warm yellow office light with a hint of green, background a blurred office. Present-day Korea, photorealistic. " + FACE,
 f"{PFX}te_2": "Close-up of his face, head turned toward the camera with a cold, stern, disappointed glare, jaw set hard, eyebrows lowered, "
               "bright dramatic golden side light, background a blurred deep teal Roman stone wall. Ancient Roman setting only, photorealistic cinematic. " + FACE,
 f"{PFX}t_3": "a Korean woman about 63 with short permed grey hair, close-up of her face with tears welling in her red eyes and a trembling, bitter but proud half-smile, chin raised, "
              "bright warm sunset orange light, background a blurred vivid purple and orange evening sky. Present-day Korea, photorealistic. " + FACE,
}

# 줄이 많은 장면은 뒤쪽 줄에 두 번째 그림을 붙인다(목록형 45~60장). {G 번호(1부터): (나눌 줄 위치, 장면, 종류)}
ALT = {
 1: (2, f"{M} sitting back in his office chair staring at a document with a conflicted, uneasy face, a thick envelope on the desk in front of him, warm afternoon light", "m"),
 2: (2, "an empty Roman treasury room with heavy wooden chests bound with bronze, stacks of coins and a single shaft of morning light from a high window" + NOP, "r"),
 4: (2, f"{M} looking at two printed documents side by side on his desk, rubbing his forehead, bright office light", "m"),
 5: (2, "the Roman senate house interior with grey-haired senators in white togas arguing, one older man in a plain toga standing calmly in the middle speaking, sunlight from high windows", "r"),
 6: (2, "a wax tablet and a rolled scroll resting on a wooden camp table beside a small clay cup inside a leather Roman tent, morning light through the open flap" + NOP, "r"),
 10: (2, "a bright open Roman villa courtyard with wide open doors and windows on every side, sunlight flooding a marble floor, a small fountain" + NOP, "r"),
 11: (2, "a narrow dark Roman alley at night with a heavy curtain half drawn across a doorway, a thin line of lamp light behind it" + NOP, "r"),
 15: (2, "a large grey war elephant with a red saddle cloth rearing and trumpeting behind a pulled-back tent curtain in an ancient military camp, startled soldiers around, warm lamp light", "g"),
 16: (2, "a bronze balance scale on a stone pedestal in front of a sunlit Roman basilica, citizens in togas passing by in the distance, morning light", "r"),
 20: (2, "ancient Greek temple ruins on a mountainside at Delphi at sunset, the stone columns glowing gold, wild olive trees on the slope" + NOP, "g"),
 21: (2, "a quiet Roman garden path at dusk with cypress trees and an empty stone bench, the last golden light on the leaves" + NOP, "r"),
 24: (2, f"close-up of {W}'s hands holding an open bankbook and a pen over a white envelope on a dining table, warm lamp light" + HANDS, "m"),
 25: (2, "the Roman senate house seen from outside on a sunny morning, senators in white togas climbing the stone steps, the forum busy around it", "r"),
 30: (2, "close-up of a weathered hand writing letters on a broken clay pottery shard with a bronze stylus in bright sunlight, other shards scattered on a stone table" + HANDS, "g"),
 31: (2, "a quiet Roman hillside path at golden evening with olive trees and long shadows, a small town below in soft haze" + NOP, "r"),
 35: (2, "the bright sunlit stone courtroom of ancient Athens with rows of citizen jurors on wooden benches, an old barefoot philosopher with a white beard standing calmly to speak", "g"),
 36: (2, "a single small terracotta oil lamp burning steadily on a wooden table beside a rolled scroll in a dark stone room at night" + NOP, "r"),
 38: (4, "a wide sunny Roman forum at morning seen from a high terrace, temples and a law court with columns, people going about their business in the distance", "r"),
 39: (2, "the city of ancient Rome at dusk seen from a hill, warm lamps lighting up in the windows, the sky glowing soft pink and gold" + NOP, "r"),
}
REDO = {}
# 12/13 Higgsfield 크레딧 0(not_enough_credits)으로 새 그림 54장이 전부 안 만들어짐 → 장면마다 라이브러리에서 가장 가까운 그림으로 바꿨다(웹툰체 lf3_* 제외, 유리 등잔 그림 제외).
CROP = {"lf13s_01": "lf1_cafe_envelope",
        "lf13s_01b": "lf1_ys_office",
        "lf13e_02": "lf5e_33",
        "lf13s_02b": "lf10s_07b",
        "lf13s_04": "lf10s_22",
        "lf13s_04b": "lf10s_14",
        "lf13s_05": "cep1i_senate",
        "lf13s_05b": "lf7s_071",
        "lf13e_06": "lf6e_03",
        "lf13s_06b": "lf4s_10",
        "lf13s_07": "lf1_ys_pen",
        "lf13s_09": "lf4s_06",
        "lf13s_10": "lf10s_45",
        "lf13s_10b": "lf10s_19",
        "lf13e_11": "lf10e_12",
        "lf13s_11b": "e4_rumor",
        "lf13s_12": "lf4s_20",
        "lf13s_14": "lf3r_056",
        "lf13s_15": "lf10s_17",
        "lf13s_15b": "c1_chest",
        "lf13e_16": "lf5e_06",
        "lf13s_16b": "lf4s_39",
        "lf13s_17": "lf11s_32",
        "lf13s_19": "lf3r_002",
        "lf13s_20": "lf11s_35b",
        "lf13s_20b": "lf10s_24b",
        "lf13e_21": "lf5e_20",
        "lf13s_21b": "lf10s_45b",
        "lf13s_22": "lf11s_26",
        "lf13s_24": "lf4s_45",
        "lf13s_24b": "lf11s_10",
        "lf13e_25": "lf5e_40",
        "lf13s_25b": "lf9s_12",
        "lf13e_26": "lf8e_14",
        "lf13s_27": "lf1_envelopes",
        "lf13s_29": "lf11s_28",
        "lf13s_30": "lf10s_24",
        "lf13s_30b": "lf11r_24b",
        "lf13e_31": "lf6e_25",
        "lf13s_31b": "lf11s_25",
        "lf13s_32": "lf4s_07",
        "lf13s_34": "lf4s_52",
        "lf13s_35": "lf11s_18",
        "lf13s_35b": "lf10r_24",
        "lf13e_36": "lf9e_32",
        "lf13s_36b": "lf6e_14",
        "lf13s_37": "lf4s_12",
        "lf13s_38": "lf11s_02b",
        "lf13s_38b": "lf9t_3",
        "lf13e_39": "lf11e_42",
        "lf13s_39b": "lf7s_035"}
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
        json.dump(J, open(os.path.join(gd, f"EDL{DAY}-lf13{sys.argv[3] if len(sys.argv) > 3 else 'r'}.json"), "w"), ensure_ascii=False, indent=1)
        print(f"다시 만들 그림 {len(J)}장"); return
    if len(sys.argv) <= 2 or sys.argv[2] == "img":
        json.dump(E_, open(os.path.join(gd, f"EDL{DAY}-lf13e.json"), "w"), ensure_ascii=False, indent=1)
        json.dump(S_ + T_, open(os.path.join(gd, f"EDL{DAY}-lf13s.json"), "w"), ensure_ascii=False, indent=1)
    if len(sys.argv) <= 2 or sys.argv[2] == "voice":
        V = []
        for r in R_:
            rt = r["k"] in RETAKE
            V.append({"name": r["k"], "id": EMPV, "line": r["text"], "emotion": "tonedown",
                      "tempo": 0.9 if rt else TEMPO, **({"take": RETAKE[r["k"]]} if rt else {})})
        json.dump({"requested": "2026-12-13T10:30", "note": "lf13 이익 앞에서 양심 7가지 · 황제 명일 0.86", "tag": TAG, "keep": True,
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
         "id": "edl_lf13", "voice_dir": f"social/side/voice_samples/{TAG}", "voice_files": vf, "subs": subs,
         "monologue_voices": [r["k"] for r in R_], "music": mus, "shots": shots, "cast_voices": []}
    json.dump(S, open(os.path.join(HERE, "spec_lf13.json"), "w"), ensure_ascii=False, indent=1)
    print(f"장면 {n}개")


if __name__ == "__main__":
    {"gen": gen, "spec": spec}[sys.argv[1]]()
