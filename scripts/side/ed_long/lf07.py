"""롱폼 E 수면 lf07 (12/7) 「잠들기 전 듣는 명상록 — 고마운 사람들 1시간 | 명상록」
계획 ed_longform_plan 12/7 행: 1권 · 1.2 1.4~1.15 (할아버지·어머니·스승들). 이전 롱폼이 쓴 1권 절(1.1 1.3 1.16 1.17)은 인용하지 않는다.
lf06 방식(속도 0.82, 줄 사이 쉼 2초, 장면마다 검은 화면 2.5초 페이드, 음악 0.05, grain 2.0·crf 21). 소개 없이 0초부터 본문.
대표 12/6: 바로 본론 + 실제 사례(마르쿠스의 생애·스승들의 기록된 일화 + 이름 없는 생활 장면 '예를 들어').
실제 사례 출처: 1권 본문(아버지를 일찍 여읨 1.2, 루스티쿠스가 빌려준 에픽테토스 기록 1.7, 시누에사 편지 1.7, 1권 끝 '콰디족 땅 그라누아 강가에서'),
 『로마 황제 전기(Historia Augusta)』 마르쿠스 2.6(열두 살 철학자 옷·맨바닥·어머니가 가죽 깐 침상), 안토니누스 10.4(아폴로니우스 '스승이 제자를 찾아가지 않는다'),
 필로스트라토스 『소피스트 전기』 2.1(황제가 서판을 들고 섹스투스 강의에 감), 섹스투스=플루타르코스의 조카, 프론토 서한(남아 있음), 아풀레이우스 『변론』(아프리카 총독 클라우디우스 막시무스 앞 재판).
황제(e)와 현대 장면(m)은 한 화면에 섞지 않는다. 현대 장면은 이름 없는 보편 장면.

저장소 루트에서:
  python3 scripts/side/ed_long/lf07.py gen    → scripts/side/gen/EDL261207-lf07{e,s,t}.json(그림) + voices_req.json(tag lf07)
  python3 scripts/side/ed_long/lf07.py spec   → spec_lf07.json
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
TAG = "lf07"
EMPV = "tc_62d66c2d1523be99355fda02"   # 명일(황제)
TEMPO = 0.82
GAP = 2.0
RETAKE = {"s068": 2, "s354": 2}   # 12/7 녹음 직후 조각 검사: s068 끝소리 끌기 1.28초, s354 느림 3.89자/초 → take 2·0.9
TITLE = "잠들기 전 듣는 명상록 — 고마운 사람들 1시간 | 명상록"
THESIS = "잠 못 드는 밤에는 고마운 사람을 하나씩 세어라"

NIGHT = ("Photorealistic cinematic film still of a peaceful evening or night scene that is still softly bright and warm: glowing amber lamplight "
         "and gentle warm moonlight, details clearly visible, honey and cream tones, calm and cozy, not dark, not gloomy, low contrast, "
         "shallow depth of field, 35mm film look with subtle grain, horizontal 16:9.")
ROMAN = NIGHT + (" Ancient Roman setting only: stone, wood, clay, bronze, wool. No modern objects, no modern furniture, no glass, "
                 "no text, no letters, no readable writing, no logos.")
NATURE = NIGHT + " Timeless natural landscape. No buildings, no modern objects, no people, no text, no logos."
MODERN = NIGHT + (" Present-day Korean home or city life, ordinary and real. No ancient Roman clothing or objects, "
                  "no text, no readable writing, no logos, no screens showing text.")
LAMP = "small flat open terracotta oil lamp shaped like a shallow saucer with one tiny flame at its spout, no chimney, no lantern, no glass"
EMP_REF = "social/side/gen/ref_emp_face.jpeg"
EMP_ID = ("The man is exactly the person in the reference image: the same face, the same curly grey hair and grey curly beard, "
          "brown tunic and red cloak with a round bronze brooch. Keep his face identical to the reference.")
EMP = "the same man as the reference image (Roman emperor Marcus Aurelius)"
NOP = " Empty scene with no people at all."

# (장면, 종류, [줄...]) 종류: e=황제(grok+황제 ref) / r=로마 배경(z-image, 사람 없음) / n=자연 밤 풍경(z-image) / m=현대 생활 장면(z-image, 황제 없음)
# 줄 끝 [권.절] = 화면 위 출처 표기. 한 줄 = 녹음 한 줄.
G = [
 # ── 0초: 바로 본론
 (f"{EMP} lying awake on a simple camp bed under a wool blanket inside a leather military tent at night, eyes open and calm, a {LAMP} on a wooden stool", "e", [
  "잠이 오지 않는 밤에는, 고마운 사람의 얼굴을 하나씩 떠올려 봅니다.",
  "양을 세는 대신, 나에게 무언가를 가르쳐 준 사람들을 셉니다.",
  "한 사람을 떠올리면, 그 사람이 남겨 준 한 가지가 함께 떠오릅니다.",
  "오늘 밤은, 그 얼굴들을 따라 천천히 걸어가 보겠습니다."]),
 ("a calm lake at dusk under a warm peach and lavender afterglow, the first stars appearing, soft reeds at the shore" + NOP, "n", [
  "먼저, 몸을 편하게 눕혀 주십시오.",
  "베개에 머리의 무게를, 그대로 맡겨 보십시오.",
  "어깨가 이불 속으로, 조금씩 내려앉습니다.",
  "숨을 천천히 들이쉬고, 더 천천히 내쉽니다."]),
 (f"a quiet ancient Roman villa bedroom at night, a low wooden bed with thick cream wool blankets, a {LAMP} glowing in a stone wall niche" + NOP, "r", [
  "오늘 있었던 일은, 문밖에 잠시 세워 두셔도 됩니다.",
  "끝내지 못한 일도, 내일의 몫으로 남겨 두십시오.",
  "지금은 따지는 시간이 아니라, 떠올리는 시간입니다.",
  "고마웠던 얼굴 하나만, 마음속에 불러오면 됩니다."]),
 (f"{EMP} seated at a rough wooden camp table inside a leather army tent at night, holding a closed rolled scroll in both hands, a thoughtful grateful face, a {LAMP} on the table", "e", [
  "나는 북쪽 전쟁터에서, 밤마다 나 자신에게 글을 적었습니다.",
  "게르만 부족들과 싸우던 해들, 강가 막사의 긴 밤이었습니다.",
  "그 글의 첫 권은, 처음부터 끝까지 고맙다는 말로 채워져 있습니다.",
  "누구에게서 무엇을 배웠는지, 한 사람씩 이름을 불러 가며 적었습니다."]),
 ("a wide northern river at night seen from a grassy bank, a distant ancient army camp with small campfires on the far shore, a bright moon over dark forests, no lanterns" + NOP, "r", [
  "그 첫 권 끝에는, 짧은 메모가 하나 붙어 있습니다.",
  "콰디족의 땅, 그라누아 강가에서.",
  "차가운 강바람이 부는 국경에서, 나는 원망 대신 감사를 적고 있었습니다.",
  "오늘 밤 당신도, 그렇게 해 보시면 좋겠습니다."]),

 # ── 아버지 [1.2]
 (f"{EMP} standing quietly in a lamplit Roman atrium at night, looking up with a tender expression at a plain marble portrait bust of an older man in a wall niche, a {LAMP} below it", "e", [
  "내 아버지는, 내가 아주 어릴 때 세상을 떠났습니다.",
  "그래서 나는 아버지의 목소리도, 얼굴도 잘 기억하지 못합니다.",
  "내가 아는 아버지는, 다른 사람들이 들려준 이야기 속의 아버지입니다."]),
 (f"an ancient Roman atrium at night with a shallow rain pool reflecting the moon, a marble portrait bust in a niche, a {LAMP} on a stone ledge" + NOP, "r", [
  "그런데도 나는, 첫 권의 앞부분에 아버지를 적었습니다.",
  "아버지에 대한 평판과 기억에서, 겸손과 사내다운 품성을 배웠다. [1.2]",
  "얼굴은 잊혔어도, 사람들이 그를 어떻게 기억하는지는 남아 있었습니다.",
  "그 이야기만으로도, 한 아이는 자라는 방향을 정할 수 있었습니다."]),
 ("close-up of the wrinkled hands of an elderly Korean man holding a faded old black and white family photograph at a wooden table at night, a warm table lamp, face not shown", "m", [
  "예를 들어, 일찍 부모님을 여읜 사람이 있습니다.",
  "그 사람은 친척 어른들에게서, 아버지가 어떤 분이었는지 조각조각 들으며 자랐습니다.",
  "손해를 봐도 남 탓을 하지 않던 분, 약속은 꼭 지키던 분.",
  "그 몇 마디가, 평생 그 사람의 기준이 되기도 합니다."]),
 ("a moonlit meadow with soft silver grass and a single old oak tree, gentle warm light on the horizon" + NOP, "n", [
  "당신에게도, 이제는 만날 수 없는 얼굴이 있을지 모릅니다.",
  "그 사람의 얼굴이 흐려졌어도, 괜찮습니다.",
  "그 사람이 남긴 한 가지는, 아직 당신 안에서 일하고 있습니다.",
  "지금, 그 한 가지에 조용히 고맙다고 말해 보십시오."]),
 ("a quiet country road at night lined with old trees, warm moonlight on the path" + NOP, "n", [
  "이제 숨을 한 번, 길게 내쉬어 보십시오.",
  "방 안의 공기가, 조금 더 고요해졌습니다.",
  "다음 얼굴로 넘어가기 전에, 잠시 이 고요함에 머물러 보십시오.",
  "서두를 것은, 아무것도 없습니다."]),

 # ── 증조할아버지 [1.4]
 (f"{EMP} reading an unrolled papyrus scroll by a {LAMP} in a quiet Roman home study with plain plastered walls at night, a gentle smile of remembrance", "e", [
  "증조할아버지에게서도, 배운 것이 있습니다.",
  "공립 학교에 다니지 않고, 집에서 좋은 선생님들에게 배운 것. [1.4]",
  "그리고 이런 일에는 아낌없이 돈을 써야 한다는 것을 알게 된 것. [1.4]"]),
 (f"a small ancient Roman courtyard at dusk with a wooden bench, a basket of rolled scrolls and two wooden writing tablets, a {LAMP} on the bench" + NOP, "r", [
  "그분은, 가르칠 사람을 고르는 일에 인색하지 않았습니다.",
  "집을 꾸미는 데보다, 아이 곁에 좋은 사람을 두는 데 돈을 썼습니다.",
  "그때는 몰랐지만, 그 선택이 내 평생을 받쳐 주었습니다."]),
 ("a small modest Korean kitchen table late at night with a worn old school textbook and a simple bowl of rice beside it, a warm hanging lamp, empty chairs" + NOP, "m", [
  "예를 들어, 살림이 넉넉하지 않던 집에도 이런 부모가 있었습니다.",
  "반찬은 줄여도, 아이의 책값만은 줄이지 않던 부모.",
  "아이는 그 책을 다 읽지 못했을지도 모릅니다.",
  "그래도 그 마음만은, 다 읽고 자랐습니다."]),
 ("an ancient gnarled olive tree on a hillside under a sky full of soft stars, warm moonlight on its silver leaves" + NOP, "n", [
  "지금 당신이 가진 것 가운데, 누군가 대신 아껴서 마련해 준 것이 있을지 모릅니다.",
  "그 사람은 아마, 고맙다는 말을 바라지도 않았을 겁니다.",
  "그래서 더, 오늘 밤 떠올려 볼 만합니다."]),

 # ── 가정교사 [1.5]
 ("the long empty sand track of the Circus Maximus in ancient Rome at dusk, stone seating tiers glowing gold, a warm rose sky" + NOP, "r", [
  "어릴 적, 로마의 아이들은 전차 경주에 열광했습니다.",
  "녹색 편이냐, 파란색 편이냐를 두고 어른들까지 목소리를 높였습니다.",
  "그런데 나를 돌보던 가정교사는, 이렇게 가르쳤습니다."]),
 (f"{EMP} walking slowly along a gravel path in a Roman villa garden in the evening, hands clasped behind his back, a calm unhurried face, cypress trees and warm lamplight", "e", [
  "경기장에서 녹색 편도 파란색 편도 들지 말고, 검투사 시합에서도 어느 편도 들지 말 것. [1.5]",
  "고된 일을 견디고, 적게 바라고, 내 손으로 일할 것. [1.5]",
  "남의 일에 참견하지 않고, 험담에 쉽게 귀 기울이지 않을 것. [1.5]"]),
 (f"a simple wooden workbench in an ancient Roman garden shed at evening with a clay pot, a pruning hook and a coil of rope, a {LAMP} on the bench" + NOP, "r", [
  "그분의 이름은, 나도 따로 남겨 두지 않았습니다.",
  "그저 나를 돌본 가정교사라고만 적었습니다.",
  "그런데 그 몇 줄은, 황제가 된 뒤에 더 자주 생각났습니다.",
  "편을 가르는 소리가, 궁전 안에서도 끊이지 않았기 때문입니다."]),
 ("an empty modern office break room late at night, two paper coffee cups left on a small round table, warm low lighting, chairs pushed back" + NOP, "m", [
  "예를 들어, 직장에서 누군가를 두고 험담이 오가는 자리가 있습니다.",
  "맞장구를 치지 않으면, 나만 어색해지는 것 같은 순간입니다.",
  "그때 조용히 자리를 뜨는 사람이, 어디에나 꼭 있습니다.",
  "그 사람은 말을 잘하는 사람보다, 오래 기억에 남습니다."]),
 ("a clear quiet stream flowing over smooth round stones in a forest at night, moonlight sparkling on the water" + NOP, "n", [
  "오늘 들었던 험담이 있다면, 이 밤에는 내려놓으셔도 됩니다.",
  "그 이야기는, 당신이 품고 잠들 이야기가 아닙니다.",
  "적게 바라고, 내 손으로 할 수 있는 일만 하는 것.",
  "그것만으로도, 하루는 충분히 단정해집니다."]),
 (f"a small ancient Roman kitchen garden at night with rows of herbs and a wooden bucket, moonlight, a {LAMP} on a low stone wall" + NOP, "r", [
  "내 손으로 일하라는 말은, 황제에게는 이상하게 들릴지 모릅니다.",
  "그러나 그분은, 남의 손에만 기대어 사는 사람이 되지 말라는 뜻으로 가르쳤습니다.",
  "작은 일이라도 내 손으로 하면, 마음이 땅에 닿습니다.",
  "오늘 당신이 손수 한 일들도, 그렇게 당신을 붙잡아 주었을 겁니다."]),

 # ── 디오그네투스 [1.6]
 (f"{EMP} sitting on the edge of a plain wooden plank bed covered with a single animal skin in a bare stone room at night, a faint amused smile of memory, a {LAMP} on the floor", "e", [
  "디오그네투스라는 스승도 있었습니다.",
  "그에게서, 사소한 일에 마음을 빼앗기지 않는 법을 배웠습니다. [1.6]",
  "주문이니 귀신을 쫓는다느니 하는, 신기한 재주꾼들의 말을 믿지 않는 것도 그에게서 배웠습니다. [1.6]"]),
 (f"an empty woven wicker bird cage resting on a stone bench in an ancient Roman courtyard at dusk, a few grains scattered, a {LAMP} nearby" + NOP, "r", [
  "그 시절에는, 메추라기를 길러 싸움을 붙이는 놀이가 있었습니다.",
  "그는 그런 일에 마음을 쏟지 말라고 했습니다. [1.6]",
  "그리고 누군가 솔직하게 말할 때, 그 말을 견디라고 했습니다. [1.6]"]),
 (f"a plain wooden plank bed with one thick animal skin spread on it in a bare ancient Roman stone room, moonlight through an open window hole, a {LAMP} on the floor" + NOP, "r", [
  "옛 로마 황제 전기에 따르면, 나는 열두 살 무렵 철학자의 옷을 입고 맨바닥에서 자려 했다고 합니다.",
  "어머니가 간신히 말려서, 가죽을 깐 침상에서 자게 되었다고 합니다.",
  "나도 첫 권에, 판자 침대와 가죽 한 장을 바랐다고 적었습니다. [1.6]",
  "그 어린 고집을 떠올리면, 지금도 조금 웃음이 납니다."]),
 ("a thin traditional Korean sleeping mat and a folded quilt on a warm wooden floor in a small modern room at night, moonlight from the window" + NOP, "m", [
  "예를 들어, 젊은 시절 괜히 어려운 길을 고르던 기억이 누구에게나 있습니다.",
  "남들 다 하는 것을 일부러 안 하고, 스스로를 시험해 보던 때.",
  "돌아보면 서툴렀지만, 그때 생긴 단단함이 아직 남아 있습니다."]),
 ("a quiet pine forest under a full moon, soft warm light between the trunks, a carpet of needles" + NOP, "n", [
  "오늘 밤, 사소한 일 하나가 자꾸 마음을 붙잡는다면.",
  "그것이 정말 오늘 밤까지 들고 갈 일인지, 한 번만 물어보십시오.",
  "대부분은, 메추라기 싸움 같은 일입니다.",
  "이제 그 새장을, 살며시 내려놓으십시오."]),

 # ── 루스티쿠스 [1.7] + 에픽테토스
 (f"{EMP} sitting on a stone bench under a portico at dusk, listening attentively with his head slightly bowed, a humble open face", "e", [
  "내 마음을 가장 많이 바꿔 놓은 사람은, 루스티쿠스입니다.",
  "그에게서, 내 성격에 고치고 다듬어야 할 데가 있다는 것을 처음 깨달았습니다. [1.7]",
  "듣기 좋은 말은, 결코 아니었습니다.",
  "그래도 그 말을 해 준 사람이 있어서, 나는 조금 덜 부끄러운 사람이 되었습니다."]),
 (f"an ancient Roman private library at night: wooden pigeonhole shelves filled with rolled scrolls, a reading table, a {LAMP} casting a warm glow" + NOP, "r", [
  "그는 나에게, 자기 서재에 있던 기록을 빌려주었습니다.",
  "에픽테토스의 가르침을 적은 기록이었습니다. [1.7]",
  "노예로 태어나 철학자가 된 사람의 말을, 나는 그렇게 처음 만났습니다."]),
 (f"{EMP} reading an unrolled scroll very closely by a {LAMP}, absorbed and moved, in a quiet stone room at night", "e", [
  "에픽테토스의 가르침을 모은 『엥케이리디온』은, 이렇게 시작합니다.",
  "어떤 것은 우리에게 달려 있고, 어떤 것은 우리에게 달려 있지 않다. [에픽테토스 엥케이리디온 1]",
  "이 한 줄이, 나에게는 평생의 등불이었습니다.",
  "그 등불을 처음 건네준 사람이, 루스티쿠스였습니다."]),
 (f"a single rolled letter scroll tied with a thin cord and sealed with a dab of wax, lying on a worn wooden table beside a {LAMP}" + NOP, "r", [
  "루스티쿠스는, 편지도 꾸밈없이 쓰라고 했습니다. [1.7]",
  "그가 시누에사에서 내 어머니께 보낸 편지처럼, 소박하게. [1.7]",
  "멋을 부린 문장보다, 마음이 곧게 보이는 문장이 낫다는 뜻이었습니다."]),
 ("an elderly Korean woman's hands folding a short handwritten letter on plain paper at a low table at night, a warm desk lamp, face not shown, the writing too small to read", "m", [
  "예를 들어, 멀리 사는 자식에게 짧은 편지를 쓰는 어머니가 있습니다.",
  "밥은 잘 먹느냐, 추운데 옷은 따뜻하게 입어라.",
  "그 두 줄에는, 꾸밈이 하나도 없습니다.",
  "그래서 받는 사람은, 그 편지를 오래 버리지 못합니다."]),
 (f"{EMP} standing at the open flap of a leather army tent at night, looking out at the moonlit camp with a softened, forgiving expression", "e", [
  "그에게서 배운 것이 하나 더 있습니다.",
  "말로 나를 언짢게 하거나 잘못한 사람이 화해하려는 기색을 보이면, 곧 마음을 풀고 화해할 것. [1.7]",
  "이것은 생각보다 어려운 일이었습니다.",
  "사과를 받는 순간에도, 마음 한쪽은 여전히 따지고 싶어 했으니까요."]),
 ("tall reeds at the edge of a wide calm river at dusk, a warm golden glow fading into blue, a few early stars" + NOP, "n", [
  "오늘 누군가 당신에게, 미안하다고 했다면.",
  "그 말을, 오늘 밤에는 그냥 받아 주셔도 됩니다.",
  "다 따지지 않아도, 당신은 이미 충분히 옳았습니다."]),
 (f"an ancient Roman reading desk with a long unrolled scroll weighted by two smooth stones and a reed pen resting beside it, a {LAMP} glowing" + NOP, "r", [
  "그리고 루스티쿠스는, 책을 꼼꼼히 읽으라고 했습니다. [1.7]",
  "대충 훑어보고 다 안다고 여기지 말고, 말 많은 사람에게 서둘러 동의하지 말 것. [1.7]",
  "빠르게 읽는 것보다, 한 줄을 오래 곱씹는 것.",
  "지금 이 글을 천천히 듣는 것도, 어쩌면 그런 읽기입니다."]),
 ("gentle rolling hills under a wide sky full of stars, a soft warm glow on the horizon" + NOP, "n", [
  "당신에게도, 듣기 싫은 말을 해 준 사람이 있었을 겁니다.",
  "그때는 서운했지만, 지금 생각하면 고마운 사람.",
  "그 얼굴을, 지금 한 번 떠올려 보십시오.",
  "그리고 마음속으로, 그때는 몰랐다고 말해 주십시오."]),
 ("ancient Rome at dusk seen from a hill, terracotta roofs, temples and a forum glowing in warm light, a rose sky" + NOP, "r", [
  "루스티쿠스는 훗날, 로마의 수도 장관을 맡아 도시를 다스렸습니다.",
  "내가 황제가 된 뒤에도, 나는 큰일이든 작은 일이든 먼저 그와 의논했습니다.",
  "제자가 황제가 되어도, 스승은 여전히 스승이었습니다.",
  "나는 끝까지, 그의 바른 말을 듣고 싶었습니다."]),

 # ── 아폴로니우스 [1.8] — 『로마 황제 전기』 안토니누스 10.4
 ("a long ancient Roman palace colonnade at dusk, marble columns glowing gold, warm light pooling on the stone floor" + NOP, "r", [
  "아폴로니우스라는 스승도 있었습니다.",
  "옛 로마 황제 전기에, 그에 대한 이야기가 하나 전합니다.",
  "내 양아버지 안토니누스 황제가, 나를 가르치라고 그를 궁전으로 불렀습니다."]),
 (f"{EMP} standing in a palace colonnade at golden dusk, a small warm smile as if remembering a funny story", "e", [
  "그런데 그는, 스승이 제자를 찾아가는 법은 없다고 했다고 합니다.",
  "제자가 스승을 찾아와야 한다는 것이었습니다.",
  "안토니누스는 웃으며 이렇게 말했다고 전합니다.",
  "칼키스에서 로마까지는 오면서, 자기 집에서 궁전까지는 오기가 그리 어렵더냐고."]),
 (f"the wooden doorway of a modest ancient Roman house at night with a {LAMP} resting on the stone doorstep, moonlight on the street" + NOP, "r", [
  "참 고집이 센 스승이었습니다.",
  "그러나 나는 그에게서, 자유로운 마음과 흔들리지 않는 결심을 배웠습니다. [1.8]",
  "잠깐이라도 이성 말고는 다른 것을 바라보지 않는 법도 배웠습니다. [1.8]"]),
 (f"{EMP} sitting on the edge of a bed in a dim quiet Roman bedroom at night, hands clasped, a grieving but steady face, a {LAMP} beside him", "e", [
  "그리고 무엇보다, 이 말을 배웠습니다.",
  "극심한 고통 속에서도, 자식을 잃었을 때도, 오랜 병중에도, 늘 한결같을 것. [1.8]",
  "나는 훗날, 여러 자식을 먼저 떠나보냈습니다.",
  "그 밤들에, 이 줄을 몇 번이고 다시 읽었습니다."]),
 ("a calm moonlit sea with a long silver path of light on the water, a warm glow at the horizon" + NOP, "n", [
  "한결같다는 것은, 슬퍼하지 않는다는 뜻이 아니었습니다.",
  "슬퍼하면서도, 무너지지 않는다는 뜻이었습니다.",
  "울면서도, 다음 날 아침 해야 할 일을 하는 것.",
  "그것이 내가 본 아폴로니우스였습니다."]),
 (f"a woven basket of fresh figs and a folded linen cloth left as a gift on a wooden table in an ancient Roman kitchen at night, a {LAMP}" + NOP, "r", [
  "그에게서 배운 것이 또 있습니다.",
  "친구가 베푸는 호의를 받을 때, 비굴해지지도 않고 무심히 넘기지도 않는 법. [1.8]",
  "받는 일에도, 품위가 있다는 것이었습니다."]),
 ("a quiet modern Korean apartment hallway at night, a cloth bundle of homemade side dish containers hanging on a front door handle, warm ceiling light" + NOP, "m", [
  "예를 들어, 이웃이 반찬을 나눠 주고 간 날이 있습니다.",
  "너무 미안해하며 몇 번이고 사양하는 것도, 아무 말 없이 받는 것도 아닙니다.",
  "고맙게 받고, 다음에 무엇으로 갚을지 마음에 적어 두는 것.",
  "그 정도면, 충분히 아름답습니다."]),
 ("a quiet orchard of fig trees at night under a warm moon, soft grass between the trunks" + NOP, "n", [
  "받는 것을, 부끄러워하지 않아도 됩니다.",
  "사람은 서로 주고받으며, 겨우 한 계절을 건넙니다.",
  "오늘 당신이 받은 친절이 있다면, 그것을 가만히 손에 쥐어 보십시오.",
  "그리고 내일, 그 따뜻함을 누군가에게 조금 건네면 됩니다."]),

 # ── 섹스투스 [1.9] — 필로스트라토스 『소피스트 전기』 2.1
 ("a Greek style stone portico with benches for students at dusk, warm golden light between the columns, scrolls left on a bench" + NOP, "r", [
  "섹스투스는, 그리스 카이로네이아 출신의 철학자였습니다.",
  "그는 플루타르코스의 조카였다고 전해집니다.",
  "그에게서, 너그러운 마음과 아버지처럼 다스려지는 집안의 본보기를 보았습니다. [1.9]"]),
 (f"{EMP}, older, walking along a quiet Roman street at golden dusk carrying a bundle of wooden writing tablets under his arm like a student, a humble cheerful face", "e", [
  "황제가 된 뒤에도, 나는 섹스투스의 강의를 들으러 다녔습니다.",
  "그리스 소피스트들의 전기에, 그 무렵의 이야기가 남아 있습니다.",
  "한 철학자가 어디 가느냐고 묻자, 나는 이렇게 대답했다고 합니다.",
  "나이 든 사람도 배우는 것은 좋은 일이니, 아직 모르는 것을 배우러 섹스투스에게 간다고."]),
 ("an empty ancient Roman street at dusk with plain stone houses and an open wooden doorway of a small school room, warm light inside, wooden benches visible" + NOP, "r", [
  "그 철학자는 하늘을 향해 손을 들고, 탄식했다고 합니다.",
  "로마의 황제가 서판을 들고 학교에 가는구나, 하고요.",
  "나는 그 말이, 부끄럽지 않았습니다.",
  "배울 사람이 있다는 것은, 늙어서도 고마운 일이었습니다."]),
 (f"{EMP} seated on a stone bench in a portico at evening, listening with a gentle patient face, one hand resting on his knee", "e", [
  "섹스투스는, 무지한 사람이나 생각 없이 의견을 내는 사람도 참아 주었습니다. [1.9]",
  "누구에게나 잘 맞춰 주어서, 그와 함께 있는 것이 어떤 아첨보다 즐거웠습니다. [1.9]",
  "그러면서도 사람들은, 그를 깊이 존경했습니다."]),
 ("a warm hillside olive grove at dusk, long golden light through the silver leaves, a soft path between the trees" + NOP, "n", [
  "그는 화나 격정을 드러낸 적이 없었고, 그러면서도 아주 다정했습니다. [1.9]",
  "칭찬할 때는 요란하지 않았고, 아는 것이 많아도 뽐내지 않았습니다. [1.9]",
  "조용한 사람 곁에 있으면, 나도 조용해집니다."]),
 ("an elderly Korean grandmother's hands peeling a tangerine at a low table in a warm living room at night, other family members' hands and teacups around the table, faces not shown", "m", [
  "예를 들어, 명절마다 온 가족이 모이는 집이 있습니다.",
  "누가 말실수를 해도, 한 사람이 조용히 웃으며 넘겨 줍니다.",
  "그 사람 덕분에, 그 집은 해마다 다시 모입니다.",
  "그런 사람을, 우리는 어른이라고 부릅니다."]),
 ("a quiet night sky full of soft stars above a dark line of hills, a faint warm glow along the horizon" + NOP, "n", [
  "당신 곁에도, 그런 어른이 있었는지 떠올려 보십시오.",
  "말이 많지 않았지만, 있으면 마음이 놓이던 사람.",
  "그 사람을 생각하면, 숨이 조금 느려집니다.",
  "그 느린 숨으로, 잠시 머물러 보십시오."]),

 # ── 문법학자 알렉산드로스 [1.10]
 (f"an empty ancient Roman schoolroom at evening with simple wooden benches, wax writing tablets and a teacher's chair, a {LAMP} on a stool" + NOP, "r", [
  "문법을 가르치던 알렉산드로스라는 선생님도 있었습니다.",
  "그에게서, 남의 흠을 잡지 않는 법을 배웠습니다. [1.10]",
  "누가 틀린 말이나 어색한 말을 써도, 나무라지 않는 것. [1.10]"]),
 (f"{EMP} seated on a terrace at evening, gesturing gently with an open palm as if kindly explaining something, a warm patient smile", "e", [
  "대신 그는, 대답을 하거나 맞장구를 치면서, 원래 써야 했던 바른 말을 슬쩍 넣어 주었습니다. [1.10]",
  "말 자체가 아니라, 이야기하는 내용에 함께 관심을 두면서요.",
  "틀린 사람은, 자기가 틀렸다는 것을 알면서도 부끄럽지 않았습니다."]),
 ("an elderly Korean man's hand pointing at a colorful picture book page next to a small child's hand on a sofa in a warm living room at night, faces not shown, no readable words", "m", [
  "예를 들어, 손주가 단어를 틀리게 말할 때가 있습니다.",
  "그거 아니야, 하고 고쳐 주는 대신.",
  "아, 그래서 비행기가 하늘을 날았구나, 하고 바른 말로 받아 주는 할아버지.",
  "아이는, 고침을 받은 줄도 모르고 배웁니다."]),
 ("a quiet field of tall soft grass under the moon, a gentle breeze, warm silver light" + NOP, "n", [
  "오늘 당신이 누군가의 실수를 바로잡았다면, 그것도 괜찮습니다.",
  "내일은, 조금 더 부드럽게 해 보면 됩니다.",
  "바로잡는 것과 부끄럽게 하는 것은, 다른 일입니다."]),

 # ── 프론토 [1.11]
 (f"a bundle of rolled letters tied with cord on a wooden table in an ancient Roman study at night, a {LAMP} beside them" + NOP, "r", [
  "프론토는, 그 시대 로마에서 가장 이름난 웅변가였습니다.",
  "그는 나에게 말하는 법과 쓰는 법을 가르쳤습니다.",
  "우리가 주고받은 편지 가운데 일부는, 지금까지 남아 있습니다."]),
 (f"{EMP} reading a small letter scroll by a {LAMP} at night with a tender affectionate smile, in a warm stone room", "e", [
  "편지 속에서 나는, 그를 자주 다정한 이름으로 불렀습니다.",
  "나의 스승님, 부디 잘 지내십시오.",
  "그 짧은 인사에, 하고 싶은 말을 다 담았습니다."]),
 (f"a grand empty ancient Roman palace hall at night with tall shadows, a single {LAMP} on a marble floor" + NOP, "r", [
  "그러나 프론토가 가르쳐 준 가장 중요한 것은, 말재주가 아니었습니다.",
  "폭군에게 시기와 이중성과 위선이 어떤 모습으로 나타나는지 살피는 것. [1.11]",
  "그리고 귀족이라 불리는 사람들이, 대체로 부모다운 정이 부족하다는 것. [1.11]"]),
 ("a small stone fountain in a quiet garden at night, water softly spilling, moonlight on wet stones" + NOP, "n", [
  "황제가 될 사람에게, 이보다 필요한 경고는 없었습니다.",
  "권력은, 사람을 아주 조용히 바꿉니다.",
  "그래서 곁에서 미리 말해 주는 사람이 있어야 합니다."]),
 ("two coffee cups on a small table in an almost empty modern Korean cafe at night, warm pendant lights, two empty chairs facing each other" + NOP, "m", [
  "예를 들어, 승진하고 나서 오랜 친구에게 이런 말을 듣는 사람이 있습니다.",
  "너 요즘, 말투가 좀 달라졌다.",
  "그 말이 서운해도, 그 친구는 귀한 사람입니다.",
  "아무도 말해 주지 않을 때, 사람은 가장 크게 변하니까요."]),
 ("a still mountain lake at night reflecting the moon and stars, a warm glow behind the ridge" + NOP, "n", [
  "당신에게 바른 말을 해 준 사람을, 한 명만 떠올려 보십시오.",
  "그 사람은, 당신을 아꼈기 때문에 말했을 겁니다.",
  "그 마음에, 오늘 밤 고맙다고 말해 두십시오."]),

 # ── 카툴루스 [1.13]
 (f"two simple clay cups on a stone table beside a garden bench in an ancient Roman garden at evening, a {LAMP} between them" + NOP, "r", [
  "카툴루스라는 스승은, 친구에 대해 가르쳐 주었습니다.",
  "친구가 나를 탓할 때, 그것이 이유 없는 탓이라 해도 무심하게 넘기지 말 것. [1.13]",
  "그를 예전의 다정한 마음으로 되돌리려고 애쓸 것. [1.13]"]),
 (f"{EMP} seated thoughtfully beside a still garden pool at dusk, looking at the water, a patient and understanding face", "e", [
  "이유 없는 탓을 들으면, 나도 억울합니다.",
  "그래서 그냥 멀어지는 것이, 가장 쉬운 길입니다.",
  "그러나 카툴루스는, 억울함보다 친구를 먼저 보라고 했습니다.",
  "어쩌면 그 친구에게는, 내가 모르는 힘든 날이 있었을지도 모르니까요."]),
 ("two old trees leaning toward each other on a hill under the moon, their branches touching, warm starlight" + NOP, "n", [
  "그는 또, 스승들을 기꺼이 좋게 말하라고 했습니다. [1.13]",
  "도미티우스와 아테노도토스가 그랬다고 전해지는 것처럼. [1.13]",
  "그리고 자식들을, 진심으로 사랑하라고 했습니다. [1.13]"]),
 ("a father's hand resting gently on the shoulder of his grown-up son from behind in a modern Korean kitchen at night, both seen from the back, warm light" , "m", [
  "예를 들어, 다 큰 자식이 괜히 퉁명스럽게 구는 날이 있습니다.",
  "이유를 물어도, 아무것도 아니라고만 합니다.",
  "그런 날에, 같이 퉁명스러워지지 않는 부모가 있습니다.",
  "밥은 먹었느냐고, 한 번 더 물어봐 주는 부모."]),
 (f"a simple ancient Roman family dining table at night with a round loaf of bread, a clay jug and bowls, a {LAMP}, wooden stools" + NOP, "r", [
  "진심으로 사랑한다는 것은, 그렇게 한 번 더 묻는 일입니다.",
  "오늘 서운했던 사람이 있다면, 내일 한 번 더 물어보십시오.",
  "오늘 밤은, 그 사람의 좋은 얼굴을 하나만 떠올리십시오."]),
 ("a small wooden footbridge over a gentle brook at night, warm moonlight on the water and stones" + NOP, "n", [
  "멀어진 사람이 있다면, 오늘 밤 그 사람을 미워하지 않아도 됩니다.",
  "다시 가까워질 날이 올지, 지금은 알 수 없습니다.",
  "그래도 다리를 끊어 버리지만 않으면, 언젠가 건널 수 있습니다.",
  "그 다리 하나만, 마음속에 남겨 두십시오."]),

 # ── 형제 세베루스 [1.14]
 ("the empty stone steps and bronze doors of the ancient Roman senate house at evening, warm golden light, a quiet forum" + NOP, "r", [
  "세베루스에게서는, 가족을 사랑하고 진실을 사랑하고 정의를 사랑하는 법을 배웠습니다. [1.14]",
  "그를 통해 트라세아, 헬비디우스, 카토, 디온, 브루투스 같은 사람들을 알게 되었습니다. [1.14]",
  "모두, 바른 말을 하다가 큰 대가를 치른 사람들이었습니다."]),
 (f"{EMP} standing on a palace terrace at dusk looking out over the rooftops of ancient Rome, a serious hopeful face, warm rose sky", "e", [
  "그에게서, 모두에게 같은 법이 적용되는 나라를 생각하게 되었습니다. [1.14]",
  "다스림을 받는 사람들의 자유를, 무엇보다 존중하는 다스림. [1.14]",
  "황제가 될 사람에게, 이것은 쉬운 생각이 아니었습니다."]),
 ("a quiet mountain range under a sky full of stars, warm moonlight on the snowless peaks" + NOP, "n", [
  "그는 선한 일을 하고, 아낌없이 나누고, 좋은 희망을 품었습니다. [1.14]",
  "그리고 친구들이 자기를 사랑한다고 믿었습니다. [1.14]",
  "사랑받고 있다고 믿는 것도, 배워야 하는 일이었습니다."]),
 (f"an empty ancient Roman dining room after a dinner at night, three cushioned couches around a low table with leftover grapes, a {LAMP}" + NOP, "r", [
  "그는 마음에 들지 않는 사람에게도, 자기 생각을 숨기지 않았습니다. [1.14]",
  "그래서 친구들은, 그가 무엇을 원하고 원하지 않는지 짐작할 필요가 없었습니다. [1.14]",
  "그와 함께 있으면, 속을 헤아리느라 지칠 일이 없었습니다."]),
 ("two elderly Korean men seen from behind sitting side by side on a riverside bench at dusk, a warm sunset over the river and city bridge, faces not shown", "m", [
  "예를 들어, 오래된 친구 사이에는 이런 편안함이 있습니다.",
  "싫으면 싫다, 좋으면 좋다, 그냥 말해 주는 사이.",
  "그래서 눈치 볼 일 없이, 그냥 옆에 앉아 있을 수 있는 사이.",
  "그런 친구 한 명이면, 나이 든 날들이 조금 덜 춥습니다."]),
 ("a calm sea at twilight with a soft rose and gold sky, small gentle waves on a sandy shore" + NOP, "n", [
  "당신은 사랑받고 있다고, 믿어도 됩니다.",
  "오늘 아무도 말해 주지 않았어도, 그렇습니다.",
  "그 믿음을 베개 삼아, 조금 더 깊이 누워 보십시오."]),

 # ── 막시무스 [1.15] — 아풀레이우스 『변론』
 ("the empty stone forum of an ancient Roman town in North Africa at dusk, honey colored columns, palm trees, a warm rose sky" + NOP, "r", [
  "막시무스는, 아프리카 속주의 총독을 지낸 사람입니다.",
  "그가 총독일 때, 아풀레이우스라는 작가가 그의 앞에서 재판을 받았습니다.",
  "그 법정에서 한 변론이, 지금까지 남아 있습니다.",
  "그 변론 속에서 막시무스는, 학식 있고 차분한 재판관으로 그려집니다."]),
 (f"{EMP} walking calmly through a colonnade at golden dusk, unhurried, a composed and kind face", "e", [
  "그에게서, 나 자신을 다스리고 어떤 일에도 휩쓸리지 않는 법을 배웠습니다. [1.15]",
  "어떤 형편에서도, 병중에도 쾌활할 것. [1.15]",
  "다정함과 위엄이 알맞게 섞인 성품, 그리고 맡은 일을 불평 없이 해내는 것. [1.15]"]),
 ("an ancient Roman courtyard with a stone sundial at golden dusk, long soft shadows, potted laurel" + NOP, "r", [
  "사람들은 모두, 그가 생각하는 그대로 말한다고 믿었습니다. [1.15]",
  "그는 놀라거나 당황하는 법이 없었고, 서두르지도, 일을 미루지도 않았습니다. [1.15]",
  "서두르지 않으면서, 미루지도 않는 것.",
  "나는 평생, 그 둘 사이의 길을 걷고 싶었습니다."]),
 ("a slow wide river under the moon, smooth water, soft reflections, warm light on the far bank" + NOP, "n", [
  "그는 언짢음을 감추려고 웃는 일이 없었습니다. [1.15]",
  "그렇다고 쉽게 화를 내거나, 사람을 의심하지도 않았습니다. [1.15]",
  "억지웃음도, 터지는 화도 없는 얼굴.",
  "그런 얼굴은, 보는 사람의 마음까지 가라앉힙니다."]),
 ("an older Korean woman's hands holding a warm mug of tea by a kitchen window at night, rain softly outside, a warm lamp, face not shown", "m", [
  "예를 들어, 집안에 큰일이 생겼을 때 유난히 차분한 사람이 있습니다.",
  "모두가 허둥댈 때, 일단 따뜻한 차 한 잔을 내어 주는 사람.",
  "그 사람이 특별한 해결책을 가진 것은 아닙니다.",
  "다만 서두르지 않을 뿐인데, 다들 그 곁에서 숨을 고릅니다."]),
 (f"{EMP} sitting by a {LAMP} at night with a warm, gently humorous smile, relaxed shoulders, in a cozy stone room", "e", [
  "막시무스는 선을 베풀고, 쉽게 용서하고, 거짓이 없었습니다. [1.15]",
  "누구도 그에게 무시당했다고 느끼지 않았고, 그보다 자기가 낫다고 생각하지도 못했습니다. [1.15]",
  "게다가 그는, 기분 좋게 농담할 줄도 알았습니다. [1.15]"]),
 ("a summer meadow at night with soft glowing fireflies over the grass, a warm moon" + NOP, "n", [
  "무시당했다고 느끼는 사람이 하나도 없는 자리.",
  "그런 자리를 만드는 사람은, 많지 않습니다.",
  "당신이 오늘 누군가에게 그런 사람이었다면, 그걸로 충분한 하루였습니다."]),
 ("a calm bay at dusk with still water and distant soft hills, a warm amber and lavender sky" + NOP, "n", [
  "서두르지도, 미루지도 않는 하루.",
  "내일 당신의 하루가, 그런 하루였으면 좋겠습니다.",
  "할 일을 하나씩, 제때에, 숨을 고르며.",
  "그러나 지금은, 그 내일도 잠시 내려놓으십시오."]),

 # ── 왜 전쟁터에서 고마움을 적었나
 (f"{EMP} sitting inside a leather army tent at night with a scroll resting on his lap, eyes closed in quiet gratitude, a {LAMP} glowing", "e", [
  "이렇게 나는, 한 사람씩 이름을 불렀습니다.",
  "아버지, 증조할아버지, 가정교사, 디오그네투스, 루스티쿠스.",
  "아폴로니우스, 섹스투스, 알렉산드로스, 프론토, 카툴루스, 세베루스, 막시무스.",
  "이름을 부를 때마다, 막사 안이 조금씩 따뜻해졌습니다."]),
 ("a misty northern river at night with dark forest on both banks, a bright moon glowing through thin clouds" + NOP, "n", [
  "전쟁터에서 왜 하필 이런 글을 썼느냐고, 물을 수도 있겠습니다.",
  "내일 무슨 일이 일어날지, 아무도 모르는 곳이었기 때문입니다.",
  "그런 곳에서는, 내가 이미 받은 것을 세어 보는 일이 가장 든든했습니다."]),
 ("an ancient Roman army camp at night seen from a low hill: many cream canvas tents lit by scattered campfires on the ground, a bright moon, no lanterns, no lamps on poles" + NOP, "r", [
  "앞날은 내 손에 없었지만, 지나간 고마움은 아무도 빼앗을 수 없었습니다.",
  "그것은 이미 내 안에 들어와, 내가 된 것들이었습니다.",
  "오늘 밤 당신도, 그렇게 이미 받은 것들을 세어 보십시오."]),
 ("a quiet ancient Roman army camp at night, a small sentry campfire glowing beside an empty wooden watch post and a leather tent, a bright moon, no lanterns" + NOP, "r", [
  "나도, 이름을 다 적지 못한 사람들이 있습니다.",
  "밤새 막사를 지키던 병사들, 꺼져 가는 불씨를 살펴 주던 사람들.",
  "그들의 이름은 첫 권에 없지만, 그들 덕분에 나는 밤마다 글을 쓸 수 있었습니다.",
  "당신의 목록에도, 그런 이름 없는 얼굴을 함께 넣어 두십시오."]),

 # ── 당신의 이름들
 ("an elderly Korean couple asleep side by side in a modern bedroom at night holding hands on top of a quilt, a warm low bedside lamp, peaceful faces", "m", [
  "먼저, 당신을 키워 준 사람의 얼굴을 떠올려 보십시오.",
  "부모님이어도 좋고, 할머니나 이모, 옆집 어른이어도 좋습니다.",
  "그 사람에게서 배운 한 가지를, 마음속으로 이름 붙여 보십시오.",
  "참을성이든, 웃음이든, 밥을 남기지 않는 습관이든, 괜찮습니다."]),
 ("a wide field under a sky full of soft stars, a single path leading toward a warm glow on the horizon" + NOP, "n", [
  "그리고 그 사람에게, 소리 내지 않고 말해 보십시오.",
  "그것을 당신에게서 배웠습니다, 고맙습니다.",
  "그 말이 닿지 않아도, 괜찮습니다.",
  "말하는 동안, 당신의 마음이 먼저 따뜻해집니다."]),
 ("a small forest clearing at night bathed in warm moonlight, soft moss and ferns" + NOP, "n", [
  "다음은, 당신을 가르쳐 준 사람입니다.",
  "학교의 선생님일 수도, 첫 직장의 선배일 수도 있습니다.",
  "일을 대충 하지 말라고, 한 번 따끔하게 말해 준 사람.",
  "그 사람의 목소리를, 잠시 떠올려 보십시오."]),
 ("an empty modern office desk at night with a single warm desk lamp, an old ceramic mug and a neat stack of folders, chair pushed in" + NOP, "m", [
  "그때 그 말이 없었다면, 지금의 당신은 조금 달랐을지 모릅니다.",
  "그 사람에게도, 마음속으로 고맙다고 전해 주십시오.",
  "직접 전하지 못해도, 괜찮습니다."]),
 ("a quiet seashore at night, soft waves on dark sand, moonlight scattered on the water" + NOP, "n", [
  "이번에는, 지금 당신 곁에 있는 사람입니다.",
  "오늘 함께 밥을 먹은 사람, 오늘 안부를 물어 준 사람.",
  "너무 가까워서, 고마운 줄 잊고 지내는 얼굴.",
  "그 얼굴을, 지금 천천히 떠올려 보십시오."]),
 ("two cups of barley tea on a wooden table by a window in a modern Korean living room at night, one cup half finished, a warm floor lamp" + NOP, "m", [
  "그 사람이 오늘 해 준 작은 일 하나를, 떠올려 보십시오.",
  "불을 꺼 준 일, 물을 떠다 준 일, 먼저 자라고 말해 준 일.",
  "그 작은 일에도, 고마움은 충분히 깃들어 있습니다."]),
 ("an empty bus stop on a quiet Korean neighborhood street at night, a warm street lamp over a wooden bench, a light drizzle just ended, wet pavement glowing" + NOP, "m", [
  "이번에는, 이름도 모르는 사람을 떠올려 보십시오.",
  "길을 물었을 때 끝까지 알려 준 사람, 무거운 문을 잡아 준 사람.",
  "다시는 만나지 못하겠지만, 그날 하루를 조금 가볍게 해 준 사람.",
  "그런 낯선 친절도, 당신이 받은 것들 가운데 하나입니다."]),
 ("a narrow sandy path through dune grass toward a calm sea at night, warm moonlight on the sand" + NOP, "n", [
  "고마움은, 꼭 큰일에서만 오지 않습니다.",
  "따뜻한 밥 한 끼, 제때 온 버스, 비 그친 저녁 하늘.",
  "그런 것들에도, 오늘 밤은 하나씩 고개를 숙여 보십시오.",
  "작은 것을 셀 줄 아는 사람은, 가진 것이 적어도 넉넉합니다."]),
 ("a still lake reflecting a sky full of stars, a thin warm line of light on the far shore" + NOP, "n", [
  "마지막으로, 당신 자신입니다.",
  "오늘 하루를, 여기까지 데려온 사람.",
  "그 사람에게도, 고맙다고 말해 주십시오.",
  "무엇을 견뎠는지, 아무도 몰라도 당신은 압니다."]),

 # ── 몸에게 고맙다고
 (f"a quiet ancient Roman bedroom at night, a low bed with thick wool blankets and a soft pillow, a {LAMP} burning low on a wooden stool" + NOP, "r", [
  "이제 몸을 한 곳씩, 쉬게 해 보겠습니다.",
  "먼저 발끝입니다, 오늘 당신을 여기저기 데려다준 발.",
  "발가락에 들어간 힘을, 천천히 풀어 주십시오.",
  "그리고 발에게도, 오늘 수고했다고 말해 주십시오."]),
 ("a soft meadow of wildflowers at night under a warm moon, gentle haze" + NOP, "n", [
  "이번에는, 두 다리를 쉬게 해 보겠습니다.",
  "서 있고, 걷고, 계단을 오르던 다리.",
  "그 무게가 이불 속으로, 천천히 가라앉습니다."]),
 ("tall quiet pine trees against a starry sky, warm moonlight on the bark" + NOP, "n", [
  "이번에는, 두 손을 쉬게 해 보겠습니다.",
  "오늘 무언가를 쥐고, 들고, 건네던 손.",
  "손바닥을 펴고, 손가락 사이로 힘이 빠져나가게 두십시오.",
  "그 손으로 누군가를 도왔다면, 그 손에도 고맙다고 말해 주십시오."]),
 (f"a {LAMP} glowing on the sill of an open stone window niche at night, the moon visible beyond, warm stone textures" + NOP, "r", [
  "이번에는 어깨와 목입니다.",
  "하루 종일 머리를 받치고, 짐을 지던 곳.",
  "어깨가 귀에서 멀어지듯, 아래로 내려앉게 두십시오."]),
 ("a calm sea under a soft moon, a long gentle swell, warm light on the horizon" + NOP, "n", [
  "이번에는, 얼굴을 쉬게 해 보겠습니다.",
  "이마를 펴고, 눈썹 사이를 풀고, 입가를 살짝 놓아 주십시오.",
  "오늘 여러 사람 앞에서 지었던 표정들을, 이제 다 내려놓으셔도 됩니다."]),
 ("thin silver clouds drifting slowly past a full moon over quiet dark hills" + NOP, "n", [
  "마지막으로, 숨을 바라보겠습니다.",
  "한 번도 쉬지 않고, 오늘 하루를 함께해 준 숨.",
  "들이쉬고, 길게 내쉬고.",
  "그 숨에게도, 조용히 고맙다고 말해 주십시오."]),

 # ── 다시 이름을 세며 잠으로
 (f"{EMP} lying on a simple camp bed under a thick wool blanket inside a leather tent at night, eyes closed, a deeply peaceful face, a {LAMP} burning low on a stool", "e", [
  "나는 막사의 등불을 낮추고, 다시 한 번 이름들을 세어 봅니다.",
  "아버지의 겸손, 증조할아버지의 선택, 가정교사의 단정함.",
  "디오그네투스의 담백함, 루스티쿠스의 곧은 말."]),
 ("a slow river under starlight, soft mist on the water, warm moon glow" + NOP, "n", [
  "아폴로니우스의 한결같음, 섹스투스의 너그러움.",
  "알렉산드로스의 부드러운 고침, 프론토의 정직한 경고.",
  "이름 하나에, 숨을 한 번씩 내쉬어 봅니다."]),
 ("a sky full of soft stars above a quiet valley, a faint warm glow at the horizon" + NOP, "n", [
  "카툴루스의 친구를 되찾는 마음, 세베루스의 솔직함.",
  "그리고 막시무스의, 서두르지도 미루지도 않는 걸음.",
  "하나씩 세다 보면, 어느새 숨이 느려집니다."]),
 ("an ancient Roman villa bedroom at night with two wooden shutters swung wide open to a starry sky, an open window hole with no pane, thick wool blankets, a " + LAMP + NOP, "r", [
  "당신의 이름들도, 그렇게 세어 보십시오.",
  "한 사람, 그리고 그 사람이 준 한 가지.",
  "다 세지 못하고 잠이 들어도, 괜찮습니다.",
  "남은 이름들은, 내일 밤에도 그 자리에 있습니다."]),
 ("a still lake at night with the moon reflected perfectly, soft reeds, warm silver light" + NOP, "n", [
  "고마운 사람을 떠올리는 밤에는, 이상하게 마음이 덜 외롭습니다.",
  "나 혼자 여기까지 온 것이 아니라는 것을, 알게 되기 때문입니다.",
  "수많은 손이, 지금의 당신을 만들었습니다."]),
 ("gentle hills at night under a wide starry sky, a single old tree, warm moonlight" + NOP, "n", [
  "그 손들 가운데 몇몇은, 이미 멀리 떠났을지도 모릅니다.",
  "그래도 그들이 남긴 것은, 오늘 밤에도 당신과 함께 누워 있습니다.",
  "그러니 오늘 밤, 당신은 혼자 잠드는 것이 아닙니다."]),
 (f"a small ancient Roman garden at night with a quiet stone fountain, laurel bushes and a {LAMP} on the fountain rim" + NOP, "r", [
  "이제 내 목소리는, 점점 더 작아질 겁니다.",
  "듣다가 잠이 들어도, 아무것도 놓치지 않습니다.",
  "고마운 얼굴 하나를 품고, 그대로 잠기면 됩니다."]),
 ("soft clouds glowing faintly under the moon over a sleeping valley, a warm quiet light" + NOP, "n", [
  "고마운 사람이 하나 떠오르면, 숨을 한 번 내쉬고.",
  "또 한 사람이 떠오르면, 또 한 번 내쉬고.",
  "그렇게 숨과 얼굴을 하나씩 겹쳐 가면 됩니다.",
  "아무도 서두르게 하지 않는 밤입니다."]),
 ("a starry night sky over a calm sea, a soft warm glow along the horizon, gentle moonlight on the water" + NOP, "n", [
  "숨을 들이쉬고, 길게 내쉬고.",
  "다시 한 번, 들이쉬고, 내쉬고.",
  "고마운 얼굴들 사이에서, 편히 주무십시오."]),
]

# 썸네일 전용 새 장면 3장 (황제 얼굴 0장) — 구도·빛을 서로 다르게: 클로즈업·밤 / 넓은 풍경·노을 / 가운데·새벽
THUMBS = {
 "lf7t_1": (f"extreme close-up of an unrolled old papyrus scroll with faint unreadable brown ink marks, lying on a dark wooden table at night, a {LAMP} at the right edge "
            "throwing a deep golden glow across the papyrus, the scroll and flame on the right half of the frame, the left half soft dark wood in shadow. "
            "Photorealistic cinematic film still, rich amber and gold, very shallow depth of field, 35mm film grain, horizontal 16:9. "
            "Ancient Roman setting only: stone, wood, clay, bronze. No glass, no candles, no modern objects, no people, no text, no letters, no logos."),
 "lf7t_2": ("a wide view of an ancient Roman villa garden at sunset: a long stone path between tall dark cypress trees leading to a small round temple and a fountain, "
            "a vast glowing sky of rose, coral and gold filling the upper two thirds, warm sunset light on the stones, the garden small along the bottom. "
            "Photorealistic cinematic landscape film still, 35mm film look, horizontal 16:9. Ancient Roman setting only. No people, no modern objects, no text, no logos."),
 "lf7t_4": ("an elderly Korean husband and wife in their seventies asleep peacefully side by side in a modern bedroom at early dawn, seen from above at a slight angle, centered in the frame, "
            "the wife on the left with short permed grey hair and a soft round face, the husband on the right with short grey hair, holding hands on top of a white quilt, "
            "soft cool blue dawn light from a window with a faint pink glow, calm gentle faces. "
            "Photorealistic cinematic film still, soft and bright, 35mm film look, horizontal 16:9. Present-day Korea. No text, no logos, no ancient clothing."),
 "lf7t_3": ("an elderly Korean couple in their seventies asleep peacefully side by side in a modern bedroom at early dawn, seen from above at a slight angle, centered in the frame, "
            "holding hands on top of a white quilt, soft cool blue dawn light from a window with a faint pink glow, calm gentle faces, grey hair. "
            "Photorealistic cinematic film still, soft and bright, 35mm film look, horizontal 16:9. Present-day Korea. No text, no logos, no ancient clothing."),
}

# 12/7 재생성에서도 유리 랜턴·가로등·벽등이 다시 나온 4장: 그 부분을 잘라 낸 사본(lf7c_, 16:9 유지)을 쓴다 — 그림 생성은 jobs() 의 lf7r_ 그대로
CROP = {"lf7r_072": "lf7c_072", "lf7r_058": "lf7c_058", "lf7r_070": "lf7c_070", "lf7r_079": "lf7c_079"}
SRC_RE = re.compile(r"\s*\[([^\]]+)\]\s*$")
# 12/7 격자 점검: 유리 랜턴·가로등·유리 벽등·유리창·현대 소파 → 다시 만든다(lf7r_). 썸네일 t3 는 두 사람이 모두 남자처럼 보여 t4 로 새로.
NOLAMP = " No lanterns, no lamp posts, no wall lamps, no glass anywhere"
REDO = {
 "lf7e_004": f"{EMP} seated at a rough wooden camp table inside a leather army tent at night, holding a closed rolled scroll in both hands, a thoughtful grateful face, a {LAMP} on the table. No lanterns.",
 "lf7e_039": f"{EMP} sitting on the edge of a low wooden bed in a quiet plastered Roman bedroom at night, hands clasped, a grieving but steady face, a {LAMP} on a wooden stool beside him. No lanterns.",
 "lf7e_052": f"{EMP} seated on a stone bench on a Roman terrace at dusk with potted laurel, gesturing gently with an open palm as if kindly explaining something, a warm patient smile, a rose sky. No lanterns.",
 "lf7s_058": "a small round stone fountain in a quiet garden at night, water softly spilling, moonlight on wet stones, laurel bushes, only stone, water and plants" + NOLAMP + NOP,
 "lf7s_065": f"two simple clay cups on a stone table beside a garden bench in an ancient Roman garden at evening, a {LAMP} between them, dark cypress trees behind" + NOLAMP + NOP,
 "lf7s_070": "a small rough wooden footbridge over a gentle brook in a wild meadow at night, warm moonlight on the water and stones, only nature" + NOLAMP + NOP,
 "lf7s_071": "the empty stone steps and tall bronze doors of an ancient Roman temple-like senate house at evening, plain stone walls without windows, warm golden light on the steps" + NOLAMP + NOP,
 "lf7e_072": f"{EMP} standing on a stone palace terrace at dusk looking out over the terracotta rooftops of ancient Rome, a serious hopeful face, a warm rose sky. No lanterns.",
 "lf7s_074": f"an empty ancient Roman dining room at night: three wooden reclining couches with plain wool covers around a low wooden table with leftover grapes, painted plaster walls, a {LAMP} on the table" + NOLAMP + NOP,
 "lf7s_079": "an open ancient Roman courtyard with a stone sundial on a pedestal at golden dusk, long soft shadows, potted laurel, plain stone columns" + NOLAMP + NOP,
 "lf7e_085": f"{EMP} sitting inside a leather army tent at night with a scroll resting on his lap, eyes closed in quiet gratitude, a {LAMP} glowing on the ground beside him. No lanterns.",
 "lf7s_107": f"a small ancient Roman garden at night with a round stone fountain basin, laurel bushes and a {LAMP} on the fountain rim, open sky with stars, no buildings" + NOLAMP + NOP,
}


def prompt_of(scene, kind):
    if kind == "e": return EMP_ID + " " + scene + ". " + ROMAN
    return scene + ". " + {"r": ROMAN, "n": NATURE, "m": MODERN}[kind]


def _orig():
    """12/7 첫 요청 뒤 1.12(쇼츠 ep21 이 이미 씀 — ed_verse_use 장부) 장을 빼고 장면을 더해 순서가 바뀌었다.
    녹음 줄 이름(s###)과 그림 이름은 첫 요청 그대로 쓰고, 새 줄은 n###·새 장면은 lf7x_### 로 붙인다."""
    keys = json.load(open(os.path.join(HERE, "lf07_keys.json"), encoding="utf-8"))
    imgs = {}
    for f in ("EDL261207-lf07e.json", "EDL261207-lf07s.json"):
        p = os.path.join(ROOT, "scripts/side/gen", f)
        if os.path.exists(p):
            for j in json.load(open(p, encoding="utf-8")): imgs[j["body"]["prompt"]] = j["id"]
    return keys, imgs


def rows():
    keys, imgs = _orig(); out = []; n = 0; nn = 0
    for g, (scene, kind, lines) in enumerate(G, 1):
        img = imgs.get(prompt_of(scene, kind)) or f"lf7x_{g:03d}"
        if img in REDO: img, scene = "lf7r_" + img.split("_", 1)[1], REDO[img]
        img = CROP.get(img, img)
        for t in lines:
            n += 1
            m = SRC_RE.search(t); src = m.group(1) if m else None; text = SRC_RE.sub("", t).strip()
            k = keys.get(text)
            if not k: nn += 1; k = f"n{nn:03d}"
            out.append({"k": k, "n": n, "g": g, "img": img, "scene": scene, "kind": kind, "emp": True, "text": text, "src": src})
    return out


def jobs():
    E_, S_ = [], []; seen = set()
    INV = {v: k for k, v in CROP.items()}
    for r in rows():
        r["img"] = INV.get(r["img"], r["img"])
        if r["img"] in seen: continue
        seen.add(r["img"])
        if r["kind"] == "e":
            p = prompt_of(r["scene"], "e"); assert len(p) <= 1100, (r["img"], len(p))
            E_.append({"id": r["img"], "kind": "image", "endpoint": "xai/grok-imagine-image-2.0", "ref": [EMP_REF], "body": {"aspect_ratio": "16:9", "prompt": p}})
        else:
            p = prompt_of(r["scene"], r["kind"]); assert len(p) <= 1000, (r["img"], len(p))
            S_.append({"id": r["img"], "kind": "image", "endpoint": "z-image/turbo", "raw_prompt": True, "body": {"prompt": p, "aspect_ratio": "16:9"}})
    T_ = [{"id": k, "kind": "image", "endpoint": "z-image/turbo", "raw_prompt": True, "body": {"prompt": v, "aspect_ratio": "16:9"}} for k, v in THUMBS.items()]
    return E_, S_, T_


def gen():
    E_, S_, T_ = jobs(); R_ = rows(); gd = os.path.join(ROOT, "scripts/side/gen")
    if len(sys.argv) > 2 and sys.argv[2] == "redo":
        pre = sys.argv[3] if len(sys.argv) > 3 else "lf7r_"
        J = [j for j in E_ + S_ + T_ if j["id"].startswith(pre)]
        json.dump(J, open(os.path.join(gd, f"EDL261207-lf07{sys.argv[4] if len(sys.argv) > 4 else 'r'}.json"), "w"), ensure_ascii=False, indent=1)
        print(f"다시 만들 그림 {len(J)}장"); return
    if len(sys.argv) <= 2 or sys.argv[2] == "img":
        json.dump(E_, open(os.path.join(gd, "EDL261207-lf07e.json"), "w"), ensure_ascii=False, indent=1)
        json.dump(S_ + T_, open(os.path.join(gd, "EDL261207-lf07s.json"), "w"), ensure_ascii=False, indent=1)
    if len(sys.argv) <= 2 or sys.argv[2] == "voice":
        V = []
        for r in R_:
            rt = r["k"] in RETAKE
            V.append({"name": r["k"], "id": EMPV, "line": r["text"], "emotion": "tonedown",
                      "tempo": 0.9 if rt else TEMPO, **({"take": RETAKE[r["k"]]} if rt else {})})
        json.dump({"requested": "2026-12-07T18:30", "note": "lf07 잠들기 전 — 고마운 사람들 1시간 · 황제 명일 0.82", "tag": TAG, "keep": True,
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
    if not src[0].isdigit(): return src.replace("에픽테토스 엥케이리디온", "에픽테토스 『엥케이리디온』")
    return f"명상록 {src.replace('.', '권 ', 1)}절"


def spec():
    R_ = rows()
    vf = {r["k"]: f"voice_{TAG}_{r['n']:02d}_{r['k']}.mp3" for r in R_}
    # 12/7: 녹음을 voice-fast 두 번(앞·뒤 절반)으로 나눠 받아 파일 번호가 절반마다 1부터 다시 시작 → 실제 파일 이름을 찾아 쓴다
    import glob
    for k in vf:
        hit = sorted(glob.glob(os.path.join(ROOT, "social/side/voice_samples", TAG, f"voice_{TAG}_*_{k}.mp3")))
        if hit:   # 다시 녹음(RETAKE)한 줄은 그 요청에서 번호가 가장 작게(01·02…) 붙는다 → 번호가 가장 작은 파일
            num = lambda f: int(os.path.basename(f).split("_")[2])
            vf[k] = os.path.basename(min(hit, key=num) if k in RETAKE and len(hit) > 1 else max(hit, key=num))
    subs = {r["k"]: subs_of(r["text"]) for r in R_}
    shots = [{"type": "black", "dur": 0.5, "fixed": True}]
    groups = {}
    for r in R_: groups.setdefault(r["g"], []).append(r)
    j = 0
    for g, rs in sorted(groups.items()):
        # 잠들기 전 형식: 장면마다 검은 화면에서 천천히 밝아지고(2.5초) 천천히 어두워진다(2.5초) — 렌더 조각 경계로도 쓰인다
        s = {"type": "still", "src": rs[0]["img"], "voice": [r["k"] for r in rs], "pre": 1.0 if j == 0 else 2.5, "gap": GAP, "post": 4.0,
             "move": {"zoom": [1.0, 1.05] if j % 2 == 0 else [1.05, 1.0]}, "tin": "black", "fin": 2.5, "tout": "black", "fout": 2.5}
        srcs = [r["src"] for r in rs if r["src"]]
        if srcs:
            s["overlays"] = [{"kind": "caption", "text": " · ".join(dict.fromkeys(label(x) for x in srcs)), "at": 1.0, "pos": "top", "left": 150}]
        shots.append(s); j += 1
    shots.append({"type": "black", "dur": 6.0, "fixed": True})
    n = len(shots)
    tracks = ["cinematic_4.mp3", "sad_3.mp3", "cinematic_5.mp3", "sad_1.mp3", "sad_5.mp3", "cinematic_4.mp3", "sad_3.mp3"]
    step = max(1, (n - 1) // len(tracks) + 1); mus = []
    for i, f in enumerate(tracks):
        a = 1 + i * step
        if a >= n - 1: break
        b = min(n, a + step)
        mus.append({"file": f, "at_shot": a, "offset": 0.0, "start": 0, "until_shot": b, "vol": 0.05, "fin": 6, "fout": 6})
    S = {"root": "../../..", "gen_dir": "social/side/gen", "sfx_dir": "social/side/ed_long/sfx", "music_dir": "social/side/ed_long/music", "out_dir": "_long",
         "intro": {"logo": "docs/emperor/profile_final.png"}, "monologue_fx": "highpass=f=70,", "narr_fx": "", "voice_gain": {"mono": 3.8, "narr": 1.2, "cast": 1.2},
         "cap_scale": 1.25, "grain": 2.0, "crf": 21,
         "corner_logo": "scripts/side/ed_long/corner_logo.png",
         "id": "edl_lf07", "voice_dir": f"social/side/voice_samples/{TAG}", "voice_files": vf, "subs": subs,
         "monologue_voices": [r["k"] for r in R_], "music": mus, "shots": shots, "cast_voices": []}
    json.dump(S, open(os.path.join(HERE, "spec_lf07.json"), "w"), ensure_ascii=False, indent=1)
    print(f"장면 {n}개")


if __name__ == "__main__":
    {"gen": gen, "spec": spec}[sys.argv[1]]()
