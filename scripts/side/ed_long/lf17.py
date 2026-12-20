"""롱폼 E 수면 lf17 (12/20 17:30) 「불 끄고 누워서 듣는 명상록 — 지나간 하루를 내려놓는 1시간 | 명상록」
계획 ed_longform_plan 12/20 행: E 수면 · 11권 · '잠들기 전 듣는 명상록 — 지나간 하루를 내려놓는 1시간'.
계획 제목은 '잠들'이 '불안·잠' 묶음(60일) 검사에 걸리고 lf07 과 60% 비슷 → '불 끄고 누워서 듣는' 으로 바꿔 통과.
lf06·lf07 과 다르게: 하루를 거꾸로(밤 → 저녁 → 오후 → 점심 → 아침) 한 장면씩 되짚고 내려놓는 구성.
인용 절은 전부 장부에서 안 쓴 절. 주인공 권 11권(앞 편 lf16 은 8권).
lf06 방식(속도 0.82, 줄 사이 쉼 2초, 장면마다 검은 화면 2.5초 페이드, 음악 0.05, grain 2.0·crf 21). 소개 없이 0초부터 본문.
12/13 점검: 첫 8줄은 속도 0.95 + 쉼 0.6초(생활 장면 → 얻는 것), 그 뒤 0.82 + 2초.
실제 사례(출처 확실한 것만):
 세네카 『화에 대하여』 3.36 — 섹스티우스가 밤마다 물은 세 질문, 세네카 자신이 불을 끄고 아내가 잠잠해지면 하루를 되짚음, '다시는 그러지 마라, 이번에는 용서한다'
 피타고라스 학파 『황금 시』 — 하루의 일을 세 번 되짚기 전에는 잠들지 마라(어디서 잘못했나, 무엇을 했나, 해야 할 일 중 무엇을 빠뜨렸나). 에픽테토스 『강의』 3.10 이 인용
 마르쿠스가 젊은 시절 스승 프론토에게 보낸 편지(프론토 서한집 『마르쿠스 카이사르에게』 4.6) — 포도 수확, 압착실에서 저녁, 어머니 침상에 앉아 나눈 이야기, '돌아누워 코를 골기 전에 스승님께 오늘 하루를 보고합니다'
황제(e)와 현대 장면(m)은 한 화면에 섞지 않는다. 현대 장면은 이름 없는 보편 장면.

저장소 루트에서:
  python3 scripts/side/ed_long/lf17.py gen    → scripts/side/gen/EDL261220-lf17{e,s}.json(그림·썸네일) + voices_req.json(tag lf17)
  python3 scripts/side/ed_long/lf17.py spec   → spec_lf17.json
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
TAG = "lf17"
PFX = "lf17"
DAY = "261220"
EMPV = "tc_62d66c2d1523be99355fda02"   # 명일(황제)
TEMPO = 0.82
GAP = 2.0
OPEN_N, OPEN_TEMPO, OPEN_GAP = 8, 0.95, 0.6   # 12/13 점검: 첫 30초에 절반이 나감 → 첫 8줄은 빠르고 촘촘하게
RETAKE = {"z422": 2}   # 12/20 조각 검사: z422 받아쓰기 0.57('편히 주무십시오'가 뭉개짐) → take 2 · 0.9
TITLE = "불 끄고 누워서 듣는 명상록 — 지나간 하루를 내려놓는 1시간 | 명상록"
THESIS = "하루는 내가 마음에 적은 판단이 붙잡고 있으니, 거꾸로 한 장면씩 되짚어 나를 나무라지 말고 지우고, 지금 이 숨 하나만 남겨라"

NIGHT = ("Photorealistic cinematic film still of a peaceful evening or night scene that is still softly bright and warm: glowing amber lamplight "
         "and gentle silver-blue moonlight, details clearly visible, honey, cream and soft blue tones, calm and cozy, not dark, not gloomy, low contrast, "
         "shallow depth of field, 35mm film look with subtle grain, horizontal 16:9.")
DAYL = ("Photorealistic cinematic film still, warm soft natural daylight, gentle amber and cream tones, bright, calm, not gloomy, "
        "shallow depth of field, 35mm film look with subtle grain, horizontal 16:9.")
ROMAN_T = " Ancient Roman setting only: stone, wood, clay, bronze, wool. No modern objects, no modern furniture, no glass, no text, no letters, no readable writing, no logos."
MODERN_T = " Present-day Korea, ordinary real life. No ancient or Roman elements, no text, no readable writing, no readable screens, no logos."
NATURE_T = " Timeless natural landscape. No buildings, no modern objects, no people, no text, no logos."
LAMP = "small flat open terracotta oil lamp shaped like a shallow saucer with one tiny flame at its spout, no chimney, no lantern, no glass"
EMP_REF = "social/side/gen/ref_emp_face.jpeg"
EMP_ID = ("The man is exactly the person in the reference image: the same face, the same curly grey hair and grey curly beard, "
          "brown tunic and red cloak with a round bronze brooch. Keep his face identical to the reference.")
EMP = "the same man as the reference image (Roman emperor Marcus Aurelius)"
NOP = " Empty scene with no people at all."
NOL = " No lanterns, no lamp posts, no wall lamps, no glass anywhere."

M = "a Korean man about 64 with short grey hair"
W = "a Korean woman about 62 with a short grey bob"

# (장면, 종류, [줄...]) 종류: e=황제(grok+ref, 로마 밤) / ed=황제 낮 / r=로마 밤 / rd=로마 낮 / n=자연 밤 / m=현대 밤 / md=현대 낮
# 줄 끝 [권.절] = 화면 위 출처 표기. 한 줄 = 녹음 한 줄.
G = [
 # ── 0초: 생활 장면 한 컷 → 얻는 것 (첫 8줄 빠르게)
 (f"{W} lying awake in bed in a dim modern Korean bedroom at night, eyes open, looking up at the ceiling with a tired, troubled face, soft silver moonlight from a curtained window, a quilt pulled up to her chest", "m", [
  "불을 끄고 누웠는데, 낮에 들은 말 한마디가 천장 위로 다시 떠오르는 밤이 있습니다.",
  "예순이 넘으면, 몸은 먼저 눕는데 하루는 좀처럼 따라 눕지 않습니다.",
  "오늘 밤 한 시간, 지나간 하루를 한 장면씩 되짚고, 한 장면씩 내려놓겠습니다.",
  "듣다가 스르르 잠이 드시면, 그것이 가장 좋은 끝입니다."]),
 (f"{EMP} sitting on a low camp bed inside a leather army tent at night, slowly rolling up a scroll and setting it down beside him, a tired but gentle face, a {LAMP} on a wooden stool", "e", [
  "나도 북쪽 전쟁터의 막사에서, 불을 낮추고 오늘을 되짚던 밤이 많았습니다.",
  "누가 무슨 말을 했는지, 내가 무엇을 잘못 말했는지, 내일은 또 무엇이 올지.",
  "그런 밤에 나는, 하루를 내려놓는 몇 가지 방법을 나 자신에게 적어 두었습니다.",
  "오늘 밤은 그것을, 당신과 함께 천천히 해 보겠습니다."]),

 # ── 몸 눕히기
 ("a calm lake at dusk under a soft lavender and silver-blue afterglow, the first stars appearing, gentle reeds at the shore" + NOP, "n", [
  "먼저, 몸을 편하게 눕혀 주십시오.",
  "베개 위에, 머리의 무게를 그대로 맡겨 보십시오.",
  "두 팔은 몸 옆에, 손바닥은 편한 쪽으로 두시면 됩니다.",
  "숨을 천천히 들이쉬고, 들이쉰 것보다 조금 더 길게 내쉬어 보십시오."]),
 ("a soft meadow of silver grass under a full moon, a gentle breeze bending the grass, a faint warm glow along the horizon" + NOP, "n", [
  "오늘 하루, 당신은 여러 곳을 다녀왔습니다.",
  "여러 사람을 만났고, 여러 말을 듣고, 여러 말을 했습니다.",
  "그 하루가 아직, 몸 여기저기에 조금씩 남아 있을지 모릅니다.",
  "괜찮습니다, 지금부터 하나씩 꺼내어 내려놓으면 됩니다."]),

 # ── 일이 나를 찾아오는가 [11.11]
 (f"a quiet ancient Roman villa bedroom at night with a closed heavy wooden door, a low bed with thick cream wool blankets, a {LAMP} glowing in a stone wall niche" + NOP, "r", [
  "오늘 있었던 일들은, 지금 이 방 안에 없습니다.",
  "그 사람도, 그 자리도, 그 말도, 다 방문 밖에 있습니다.",
  "그런데도 그 일들이, 자꾸 이불 속까지 찾아오는 것 같습니다.",
  "나는 그런 밤을 두고, 이렇게 적었습니다."]),
 (f"{EMP} lying on his side on a simple camp bed under a wool blanket in a leather tent at night, eyes open and thoughtful, one hand under his cheek, a {LAMP} burning low", "e", [
  "그 일들이 너를 찾아오는 것이 아니다. 어떤 면에서는, 네가 그것들에게 가는 것이다. [11.11]",
  "그것들에 대한 네 판단을 쉬게 하라. 그러면 그것들도 조용히 머물 것이다. [11.11]",
  "낮의 일은 낮의 자리에 가만히 있는데, 내 마음이 밤마다 그리로 걸어가는 것이었습니다."]),
 ("a narrow moonlit path through a quiet olive grove, leading away into soft darkness, warm silver light on the stones" + NOP, "n", [
  "오늘 밤 마음이 또 그 자리로 걸어간다면, 탓하지 마십시오.",
  "그저 알아차리고, 다시 이 베개 위로 데려오면 됩니다.",
  "아, 내가 또 그 사무실에 가 있구나. 아, 내가 또 그 식탁에 가 있구나.",
  "그렇게 알아차릴 때마다, 숨을 한 번 길게 내쉬어 보십시오."]),

 # ── 세네카의 저녁 [세네카 『화에 대하여』 3.36]
 ("an ancient Roman study at night with wooden shelves of rolled scrolls, a simple reading couch with a wool blanket, a " + LAMP + " on a small table" + NOP, "r", [
  "하루를 되짚는 일을, 나보다 먼저 한 사람들이 있습니다.",
  "로마의 철학자 세네카는, 섹스티우스라는 스승의 습관을 글로 남겼습니다.",
  "섹스티우스는 하루가 끝나 잠자리에 들면, 자기 마음에 세 가지를 물었다고 합니다."]),
 ("a quiet ancient Roman bedroom at night, a low wooden bed with a rumpled wool blanket, an empty stool, moonlight falling through an open window hole, a " + LAMP + " burning low" + NOP, "r", [
  "오늘 너는 어떤 나쁜 버릇을 고쳤느냐.",
  "어떤 잘못에 맞섰느냐.",
  "어떤 점에서 어제보다 나아졌느냐.",
  "세네카는 이 세 질문을, 자기도 따라 했다고 적었습니다."]),
 ("an ancient Roman townhouse bedroom at night, a wide bed with two pillows and a thick blanket, a " + LAMP + " just put out with a thin wisp of smoke rising, soft moonlight on the plastered wall" + NOP, "r", [
  "등불이 꺼지고, 그의 습관을 아는 아내가 잠잠해지면.",
  "세네카는 그날 하루를 처음부터 끝까지 되짚었다고 합니다.",
  "내가 한 일과 한 말을 하나씩 재 보고, 아무것도 숨기지 않고, 아무것도 건너뛰지 않았다고요."]),
 ("an old wooden desk by a dark window in a modern Korean apartment at night with a closed notebook, reading glasses folded on top and a cup of barley tea, a warm small desk lamp" + NOP, "m", [
  "그런데 세네카의 되짚기에는, 우리가 자주 잊는 한 줄이 붙어 있습니다.",
  "자기 잘못을 찾아내고 나서, 그는 자기 자신에게 이렇게 말했다고 합니다.",
  "다음에는 그러지 마라. 이번에는, 내가 너를 용서한다.",
  "되짚는 것은 벌을 주려는 것이 아니라, 하루를 깨끗이 닫으려는 것이었습니다."]),
 ("a still pond at night reflecting the moon and a few stars, lily pads, soft mist at the water's edge" + NOP, "n", [
  "오늘 밤 우리도, 그렇게 해 보겠습니다.",
  "다만 하루를 처음부터가 아니라, 거꾸로 되짚어 보겠습니다.",
  "지금 이 밤에서 저녁으로, 저녁에서 오후로, 점심으로, 그리고 아침으로.",
  "한 장면을 떠올리고, 그 장면을 내려놓고, 그다음 장면으로 갑니다."]),

 # ── 나를 나무라는 넷째 잘못 [11.19]
 (f"{EMP} sitting on the edge of a bed in a quiet stone bedroom at night, elbows on his knees, looking down at his open hands with a calm, searching face, a {LAMP} on the floor", "e", [
  "되짚기 전에, 한 가지만 약속해 주십시오.",
  "나는 마음이 빠지기 쉬운 네 가지 잘못을 적어 두었습니다.",
  "그 넷째는, 네가 무엇 때문이든 너 자신을 꾸짖을 때다. [11.19]",
  "그것은 내 안의 더 나은 부분이, 잠시 지고 있다는 표시라고 적었습니다."]),
 ("a grassy hillside at night under a sky of soft stars, a single old tree, warm silver moonlight on the grass" + NOP, "n", [
  "그러니 오늘 밤에는, 나를 나무라는 말이 들려오면.",
  "그 말에 대꾸하지 말고, 그냥 지나가게 두십시오.",
  "되짚는 동안 우리가 할 일은, 잘잘못을 따지는 것이 아니라 보고 내려놓는 것입니다.",
  "판결은, 오늘 밤 우리 일이 아닙니다."]),
 (f"{EMP} lying back on a camp bed with his eyes half closed, a softened, forgiving face, one hand resting on his chest, inside a leather tent at night, a {LAMP}", "e", [
  "나는 같은 대목에서, 이런 말도 적었습니다.",
  "이 생각은 꼭 필요한 생각이 아니다. [11.19]",
  "밤에 떠오르는 생각의 대부분은, 이 한 줄로 내려놓을 수 있었습니다.",
  "오늘 밤 당신도, 그 말을 베개 맡에 두고 쓰십시오."]),

 # ── 1. 지금, 이 밤
 (f"a modern Korean bedroom at night seen from the doorway, a neatly made bed with a soft quilt, a small bedside lamp turned low, slippers on the floor, moonlight on the curtain" + NOP, "m", [
  "먼저, 지금 이 밤입니다.",
  "불을 끄기 직전, 당신은 무엇을 하고 있었습니까.",
  "휴대전화를 들여다보고 있었을 수도, 내일 일정을 한 번 더 떠올렸을 수도 있습니다.",
  "그 마지막 장면을, 가만히 떠올려 보십시오."]),
 ("close-up of a smartphone lying face down on a wooden bedside table at night next to folded reading glasses and a glass of water, a warm low lamp, the screen dark and hidden" + NOP, "m", [
  "그 화면 속 소식들은, 오늘 밤 당신이 해결할 일이 아닙니다.",
  "누가 무엇을 올렸는지, 누가 답을 안 했는지도, 내일 아침까지 그대로 있습니다.",
  "전화기를 뒤집어 놓듯, 그 장면도 뒤집어 내려놓으십시오.",
  "이제, 이 밤에는 당신과 숨만 남았습니다."]),
 ("a quiet seashore at night, soft small waves on dark sand, moonlight scattered on the water" + NOP, "n", [
  "숨을 들이쉴 때, 가슴이 조금 올라옵니다.",
  "숨을 내쉴 때, 어깨가 조금 내려갑니다.",
  "그 오르내림을, 파도처럼 그냥 지켜보십시오.",
  "아무것도 고치지 않아도 되는 시간입니다."]),

 # ── 2. 저녁 — 들은 말 [11.16] [6.52]
 (f"{W} and {M} sitting at a small dining table in a modern Korean kitchen in the evening, she is looking down at her rice bowl with a hurt, quiet face while he looks away, warm pendant light", "m", [
  "이번에는, 저녁 무렵으로 가 보겠습니다.",
  "저녁 식탁에서, 혹은 전화로, 마음에 걸리는 말을 들었을지 모릅니다.",
  "당신은 왜 맨날 그래, 하는 말이었을 수도 있고.",
  "아무 뜻 없이 던진, 짧은 한마디였을 수도 있습니다."]),
 ("a single cracked clay bowl on a rough wooden table in an ancient Roman kitchen at night, a few olives beside it, a " + LAMP + NOP, "r", [
  "그 말은 그 자리에서, 몇 초 만에 끝났습니다.",
  "그런데 그 말은 지금까지, 몇 시간째 마음속에서 다시 재생되고 있습니다.",
  "같은 말이, 들을 때마다 조금씩 더 아프게 들립니다.",
  "나는 그 이유를, 이렇게 적었습니다."]),
 (f"{EMP} reading an unrolled papyrus scroll by a {LAMP} in a quiet stone room at night, a calm, attentive face", "e", [
  "그 일들은 움직이지 않고, 제자리에 그대로 있을 뿐이다. [11.16]",
  "그것에 대한 판단을 만들어, 우리 마음에 적어 넣는 것은 우리 자신이다. [11.16]",
  "그 말을 적지 않는 것도 우리 힘에 달려 있고, 어느새 적혔다면 지워 버리는 것도 우리 힘에 달려 있다. [11.16]"]),
 ("a smooth wax writing tablet with a wooden frame lying on a stone table at night, the wax surface wiped smooth and blank, a bronze stylus beside it, a " + LAMP + NOP, "r", [
  "옛날 우리는, 밀랍을 바른 판에 글을 썼습니다.",
  "잘못 쓴 글자는, 뭉툭한 쪽으로 문질러 지우면 됩니다.",
  "판은 다시 매끈해지고, 아무 일도 없었던 것처럼 됩니다.",
  "오늘 저녁에 들은 그 말도, 그렇게 문질러 지워 보십시오."]),
 ("a calm wide river at night under a full moon, smooth dark water flowing slowly, silver light on the surface" + NOP, "n", [
  "그 말을 한 사람의 얼굴을, 잠깐 떠올려 보십시오.",
  "그리고 그 얼굴에 붙어 있던 말을, 강물 위에 살며시 내려놓으십시오.",
  "말은 물에 떠서, 천천히 멀어집니다.",
  "당신이 붙잡지 않으면, 말은 저 혼자 흘러갑니다."]),
 (f"{EMP} standing at the open flap of a leather tent at night, looking out at the moonlit camp with a settled, quiet face, his cloak around his shoulders", "e", [
  "나는 또 이렇게 적었습니다.",
  "어떤 일에 대해 아무 의견도 갖지 않고, 그래서 마음이 흔들리지 않는 것은 우리 힘에 달려 있다. [6.52]",
  "일 자체에는, 우리의 판단을 만들어 낼 힘이 없다. [6.52]",
  "그 말에는, 나를 밤새 깨워 둘 힘이 없습니다. 그 힘은, 내가 빌려줄 때만 생깁니다."]),
 ("an elderly Korean woman's hands slowly smoothing out a wrinkled cloth napkin on a wooden table at night, a warm table lamp, face not shown", "md", [
  "예를 들어, 자식에게서 서운한 말을 들은 어머니가 있습니다.",
  "그날 밤, 어머니는 그 말을 몇 번이고 다시 꺼내 봅니다.",
  "그러다 문득, 그 아이가 요즘 얼마나 지쳐 있는지가 떠오릅니다.",
  "말은 그대로인데, 마음에 적힌 글씨가 조금 흐려집니다."]),
 ("a quiet pine forest under a full moon, soft silver light between the trunks, a carpet of needles" + NOP, "n", [
  "오늘 밤 그 말을, 다 이해하지 않아도 됩니다.",
  "용서하지 않아도, 오늘 밤은 괜찮습니다.",
  "다만 그 말을, 베개 위에 올려 두지만 마십시오.",
  "그 말은 저녁에 두고, 당신은 이 밤으로 돌아오십시오."]),

 # ── 3. 저녁 — 내가 한 말
 ("an empty modern Korean living room in the evening, a sofa with a folded blanket, a television switched off, two teacups on a low table, warm floor lamp" + NOP, "md", [
  "이번에는, 같은 저녁에 내가 한 말입니다.",
  "괜히 날카롭게 대답한 말, 하지 않아도 됐던 말이 있었을지 모릅니다.",
  "그 말이 떠오르면, 얼굴이 조금 뜨거워집니다.",
  "그 뜨거움도, 그냥 그대로 느껴 보십시오."]),
 (f"{EMP} sitting alone on a stone bench in a moonlit Roman garden at night, his head slightly bowed, a sincere, regretful but calm face", "e", [
  "나도 회의에서, 원로원에서, 하지 말았어야 할 말을 한 날이 있었습니다.",
  "그런 밤에는, 그 말을 몇 번이고 다시 고쳐 말해 보았습니다.",
  "그러나 밤에 고쳐 말한 문장은, 아무에게도 닿지 않았습니다.",
  "닿는 것은, 내일 아침 건네는 한마디뿐이었습니다."]),
 ("a small bronze bowl of water on a stone ledge in an ancient Roman courtyard at night, moonlight reflected in the still water, laurel leaves" + NOP, "r", [
  "그러니 그 말은, 내일 해야 할 일 하나로만 남겨 두십시오.",
  "아까는 내가 좀 날카로웠지, 하는 한마디.",
  "그 한마디를 내일 아침 첫 번째 할 일로 정해 두십시오.",
  "그리고 오늘 밤은, 그 말을 거기까지만 들고 계셔도 됩니다."]),
 ("gentle rolling hills under a wide starry sky, a faint warm glow on the horizon, soft mist in the valleys" + NOP, "n", [
  "세네카가 자기에게 했던 그 말을, 당신도 해 보십시오.",
  "다음에는 그러지 마라. 이번에는, 내가 너를 용서한다.",
  "다른 사람에게는 쉽게 해 주던 말을, 오늘 밤은 나에게 해 줍니다.",
  "그리고, 숨을 한 번 길게 내쉽니다."]),

 # ── 4. 퇴근길·돌아오는 길 [6.12]
 ("a quiet Korean apartment complex entrance at dusk, warm light from windows, an empty bench and a few trees, the sky deep blue and violet" + NOP, "md", [
  "이번에는, 집으로 돌아오던 길입니다.",
  "시장에서 돌아오던 길이었을 수도, 병원이나 일터에서 돌아오던 길이었을 수도 있습니다.",
  "현관문을 열고, 신발을 벗던 그 순간을 떠올려 보십시오.",
  "그때 당신은, 아마 작게 한숨을 쉬었을 겁니다."]),
 (f"{EMP} walking alone through a quiet colonnade of his palace at dusk, removing his heavy red cloak from his shoulders, a relieved, weary face, violet sky beyond the columns", "e", [
  "나에게도 하루를 마치고 돌아가는 곳이 있었습니다.",
  "궁정의 일이 끝나면, 나는 철학의 글로 돌아갔습니다.",
  "그리고 그 마음을, 이렇게 적었습니다."]),
 ("a peaceful ancient Roman villa atrium at dusk with a shallow rain pool reflecting a violet sky, a wooden bench, potted laurel, a " + LAMP + " on the pool's edge" + NOP, "r", [
  "계모와 친어머니가 함께 있다면, 계모에게도 도리를 다하겠지만, 늘 친어머니에게로 돌아갈 것이다. [6.12]",
  "궁정과 철학을 그렇게 여겨라. 자주 철학으로 돌아가, 그 품에서 쉬어라. [6.12]",
  "그러면 궁정의 일도 견딜 만해지고, 궁정에서 너도 견딜 만한 사람이 된다. [6.12]"]),
 ("a pair of worn house slippers neatly placed on the wooden floor of a modern Korean apartment entrance at night, a soft hallway light, a coat on a hook" + NOP, "m", [
  "당신에게도, 돌아가 쉬는 친어머니 같은 자리가 있을 겁니다.",
  "오래 앉은 의자일 수도, 따뜻한 물 한 잔일 수도, 이 이불 속일 수도 있습니다.",
  "오늘 하루가 계모였다면, 지금 이 자리는 친어머니입니다.",
  "이제, 그 품에 몸을 맡기셔도 됩니다."]),
 ("a quiet country road at night lined with old trees, warm moonlight on the path, a faint glow of a village far away" + NOP, "n", [
  "돌아오는 길에 보았던 것 하나를, 떠올려 보십시오.",
  "버스 창밖의 불빛이어도 좋고, 담장 위의 고양이여도 좋습니다.",
  "그 장면 하나만 마음에 남기고,",
  "길 위의 나머지는, 길 위에 두고 오십시오."]),

 # ── 5. 오후 — 사람들 [11.14] [11.36]
 ("an empty modern Korean bank or community office waiting area in the late afternoon, rows of plastic chairs, warm sunlight slanting through blinds, a number ticket machine" + NOP, "md", [
  "이번에는, 오후로 가 보겠습니다.",
  "오후에는 아마, 여러 사람과 부딪혔을 겁니다.",
  "줄을 서다 새치기를 당했을 수도, 창구에서 퉁명스러운 대답을 들었을 수도 있습니다.",
  "그때 꾹 눌렀던 마음을, 지금 살며시 펴 보십시오."]),
 (f"{EMP} standing on the steps of a Roman basilica in warm late afternoon light, watching a busy crowd below with a patient, slightly amused face", "ed", [
  "나는 사람들 사이에서 하루를 보내며, 이런 것을 보았습니다.",
  "사람들은 서로를 업신여기면서 서로에게 아첨하고, [11.14]",
  "서로 위에 서려고 하면서, 서로 앞에서 몸을 굽힌다. [11.14]",
  "황제의 궁정이든 시장의 골목이든, 사람의 하루는 비슷했습니다."]),
 ("an empty ancient Roman marketplace in the late afternoon, wooden stalls with cloth awnings, scattered straw, long golden shadows on the paving stones" + NOP, "rd", [
  "그러니 오늘 누군가 당신을 깔보았다면,",
  "그것은 당신의 크기가 아니라, 그 사람의 하루가 보여 준 모습입니다.",
  "그 사람도 오늘 어디선가, 다른 누구 앞에서 몸을 굽혔을지 모릅니다.",
  "그렇게 생각하면, 미움이 조금 가벼워집니다."]),
 (f"{EMP} reading a scroll on a stone bench under a portico in the evening, a firm, peaceful face", "e", [
  "에픽테토스의 말 가운데, 내가 옮겨 적은 짧은 한 줄이 있습니다.",
  "누구도, 우리의 자유로운 의지를 빼앗을 수 없다. [11.36]",
  "오늘 그 사람은, 내 차례를 빼앗았을 수는 있습니다.",
  "그러나 오늘 밤 무엇을 품고 잘지는, 아무도 빼앗을 수 없습니다."]),
 ("a calm sea at twilight with a soft violet and silver sky, small gentle waves on a sandy shore" + NOP, "n", [
  "오늘 오후의 그 얼굴들을, 하나씩 떠올려 보십시오.",
  "그리고 한 사람씩, 이렇게 말하고 보내 주십시오.",
  "당신도 고단한 하루였겠지요. 이제 가세요.",
  "모두 보내고 나면, 이 방에는 다시 당신 혼자입니다."]),

 # ── 6. 오후 — 한 좋은 일 [11.4] [7.74] [11.24]
 (f"{M} helping an elderly stranger carry a bag of groceries up a few stone steps of a Korean apartment entrance in warm late afternoon light, both smiling politely", "md", [
  "이번에는, 오늘 오후에 당신이 한 좋은 일을 찾아보겠습니다.",
  "큰일이 아니어도 됩니다.",
  "무거운 문을 잡아 준 일, 길을 알려 준 일, 손주의 숙제를 봐 준 일.",
  "기억나는 것이 있다면, 그 장면을 잠시 붙잡아 보십시오."]),
 (f"{EMP} handing a round loaf of bread to an old Roman man at a stone doorway in golden late afternoon light, a kind, modest face", "ed", [
  "나는 그런 일을 두고, 이렇게 적었습니다.",
  "모두에게 이로운 일을 했는가? 그렇다면 나는 이미 보상을 받았다. [11.4]",
  "이것을 늘 마음에 두고, 그런 선한 일을 결코 멈추지 마라. [11.4]",
  "고맙다는 말이 돌아오지 않았어도, 보상은 이미 끝났다는 뜻입니다."]),
 ("a stone amphitheater of an ancient Greek city at golden afternoon, sunlit seats on one side and cool shaded seats on the other, empty and quiet" + NOP, "rd", [
  "옛 스파르타 사람들의 이야기도, 나는 적어 두었습니다.",
  "스파르타 사람들은 축제 때, 손님들에게는 그늘진 자리를 내주고, 자기들은 아무 데나 앉았다. [11.24]",
  "그늘을 내주고 볕에 앉은 사람들은, 그날 저녁 무엇을 떠올렸을까요.",
  "아마 그늘 아래 편히 앉은 손님들의 얼굴이었을 겁니다."]),
 ("a quiet orchard at night under a warm moon, ripe fruit hanging in the trees, soft grass between the trunks" + NOP, "n", [
  "쓸모 있는 것을 받는 일에, 지치는 사람은 없다. [7.74]",
  "그러니 남에게 그것을 해 주며, 쓸모 있는 것을 받는 일에도 지치지 마라. [7.74]",
  "남을 돕는 일은, 사실 내가 받는 일이기도 합니다.",
  "오늘 당신이 건넨 작은 친절은, 지금 이 밤 당신 안에 따뜻하게 남아 있습니다."]),
 ("an older Korean woman's hands placing a few tangerines into a small paper bag on the counter of an apartment security booth in the late afternoon, warm light, only hands visible, no faces", "md", [
  "예를 들어, 경비 아저씨께 귤 몇 개를 건넨 오후가 있습니다.",
  "아저씨는 쑥스럽게 웃고, 그 일은 금세 잊혔습니다.",
  "그런데 그 웃음은, 오늘 하루 가운데 가장 맑은 장면이었습니다.",
  "그 장면을 오늘 밤, 베개 맡에 두고 주무십시오."]),
 ("a field of tall soft grass under the moon, fireflies glowing gently, warm silver light" + NOP, "n", [
  "오늘 좋은 일을 하나도 못 한 것 같다면, 그것도 괜찮습니다.",
  "오늘 하루를 무사히 건너온 것도, 누군가에게는 좋은 일입니다.",
  "당신이 무사해서, 마음이 놓이는 사람이 있습니다.",
  "그것만으로도, 오늘 몫은 충분합니다."]),

 # ── 7. 피타고라스 학파의 세 번 되짚기 [『황금 시』, 에픽테토스 『강의』 3.10]
 ("a Greek stone courtyard at night with a simple columned portico, a stone bench, the moon rising above dark cypress trees, a " + LAMP + " on the bench" + NOP, "r", [
  "나보다 훨씬 오래전, 피타고라스를 따르던 사람들에게도 저녁의 약속이 있었습니다.",
  "그들이 외우던 오래된 시, 『황금 시』에는 이런 말이 전해집니다.",
  "하루 동안 한 일을 세 번 되짚어 보기 전에는, 눈에 잠이 내려앉게 하지 마라."]),
 (f"{EMP} reading a small scroll in bed under a wool blanket in a quiet stone bedroom at night, a gentle, reflective face, a {LAMP} on a stool", "e", [
  "그리고 그 세 가지 물음은 이렇습니다.",
  "어디에서 내가 잘못했는가. 무엇을 했는가. 해야 할 일 가운데 무엇을 빠뜨렸는가.",
  "에픽테토스도 이 시를, 제자들에게 늘 일러 주었다고 합니다.",
  "날마다 그날의 일에 쓰라고요."]),
 ("a calm bay at dusk with still water and distant soft hills, a lavender and silver-blue sky, the first stars" + NOP, "n", [
  "그런데 잘 들어 보면, 세 물음 가운데 하나는 무엇을 했는가입니다.",
  "잘못만 묻는 것이 아니라, 오늘 해낸 것도 묻습니다.",
  "오늘 밤 당신도, 해낸 것 하나를 먼저 세어 보십시오.",
  "밥을 지었고, 약을 챙겼고, 전화를 받았고, 여기까지 왔습니다."]),
 ("a small bundle of firewood and a clay water jug by the door of a simple ancient Roman farmhouse at night, moonlight on the threshold" + NOP, "r", [
  "빠뜨린 일이 떠오르면, 그것도 세어 두십시오.",
  "다만 지금 하지는 마십시오. 이름만 붙여 두면 됩니다.",
  "약국에 들르는 일, 친구에게 답장하는 일.",
  "이름을 붙인 일은, 밤새 당신을 쫓아다니지 않습니다."]),

 # ── 8. 점심 [11.22]
 (f"{W} and two friends of the same age eating lunch together at a small Korean restaurant at noon, one friend talking animatedly about something, the woman smiling politely but with a slightly uneasy face, bright window light", "md", [
  "이번에는, 점심 무렵입니다.",
  "점심을 누구와 먹었는지, 무엇을 먹었는지 떠올려 보십시오.",
  "친구가 자식 자랑, 집 자랑을 했을 수도 있습니다.",
  "듣는 동안, 마음 한쪽이 조금 쪼그라들었을지도 모릅니다."]),
 ("a simple ancient Roman country farmhouse courtyard at golden noon, a wooden table with bread, olives and a clay cup, chickens pecking, an olive tree" + NOP, "rd", [
  "나는 그런 마음이 들 때 떠올리라고, 옛이야기 하나를 적어 두었습니다.",
  "시골 쥐와 도시 쥐를 생각하라. 도시 쥐가 얼마나 놀라고 떨었는지를. [11.22]",
  "도시 쥐의 식탁은 화려했지만, 개 짖는 소리 한 번에 숨을 곳부터 찾아야 했습니다.",
  "시골 쥐는 소박한 밥을 먹고, 편히 잠들었습니다."]),
 ("a small field mouse curled up asleep in a soft nest of dry grass and straw under the roots of an old tree at night, gentle moonlight" + NOP, "n", [
  "오늘 점심에 들은 자랑은, 도시 쥐의 식탁 같은 것입니다.",
  "그 식탁 뒤에도, 놀라고 떠는 밤이 있을지 모릅니다.",
  "당신의 소박한 밥상은, 적어도 오늘 밤 당신을 편히 재워 줍니다.",
  "그것이면, 시골 쥐의 하루로 충분합니다."]),
 ("a warm bowl of simple Korean soup with rice and a few side dishes on a wooden table at noon, soft sunlight, steam rising, empty chair" + NOP, "md", [
  "오늘 점심에 먹은 것의 맛을, 한 번 떠올려 보십시오.",
  "따뜻한 국물이었는지, 김치 한 조각이었는지.",
  "그 따뜻함이 몸 안으로 들어가, 오후를 버티게 해 주었습니다.",
  "몸은 오늘도, 말없이 당신을 먹이고 움직였습니다."]),

 # ── 9. 마르쿠스의 하루 보고 [프론토 서한]
 (f"{EMP}, much younger with a short dark curly beard, walking through a sunlit vineyard at harvest carrying a small basket of grapes, a cheerful face, rows of vines", "ed", [
  "젊은 시절, 나는 스승 프론토에게 편지를 자주 썼습니다.",
  "그 가운데, 하루를 통째로 적어 보낸 편지가 지금도 남아 있습니다.",
  "그날은 별장에서 포도를 거두는 날이었습니다.",
  "책을 조금 읽고, 포도밭에 나가고, 농부들이 서로 놀리는 소리를 들었습니다."]),
 ("the inside of an ancient Roman wine press room at evening, a large wooden press beam, stone vats, a simple dining table set with bread and grapes, a " + LAMP + NOP, "r", [
  "저녁은, 포도를 짜는 압착실에서 먹었습니다.",
  "그리고 집에 돌아와, 어머니 침상 곁에 앉아 이야기를 나누었습니다.",
  "지금쯤 프론토는 무엇을 하고 있을까, 하고 내가 물으면,",
  "어머니는 지금쯤 그분의 부인은 무엇을 하고 있을까, 하고 되물었습니다."]),
 (f"{EMP}, much younger with a short dark curly beard, writing a short letter on a wax tablet while sitting on the edge of a bed at night, smiling sleepily, a {LAMP}", "e", [
  "그리고 그 편지는, 이런 뜻의 말로 끝납니다.",
  "이제 돌아누워 코를 골기 전에, 사랑하는 스승님께 오늘 하루를 보고합니다.",
  "되짚는 하루가, 반드시 무거울 필요는 없었습니다.",
  "포도와 농담과 어머니의 목소리로도, 하루는 충분히 이야기가 되었습니다."]),
 ("an elderly Korean man's hands holding a smartphone in bed at night, typing a short message, a warm bedside lamp, face not shown, the screen text too blurry to read", "m", [
  "예를 들어, 멀리 사는 자식에게 오늘 하루를 짧게 적어 보내는 아버지가 있습니다.",
  "오늘은 공원을 두 바퀴 돌았다. 점심은 칼국수 먹었다.",
  "별 내용 없는 그 두 줄이, 받는 사람에게는 오늘 가장 반가운 소식입니다.",
  "하루를 말로 옮기고 나면, 그 하루는 조금 가벼워집니다."]),
 ("a quiet moonlit vineyard at night, rows of vines on a gentle hill, soft silver light on the leaves" + NOP, "n", [
  "오늘 밤 당신도, 누군가에게 하루를 보고한다고 생각해 보십시오.",
  "오늘은 이런 날이었습니다. 이런 일이 있었고, 이런 걸 먹었습니다.",
  "평가하지 말고, 그냥 보고만 합니다.",
  "보고를 마치면, 돌아누워도 됩니다."]),

 # ── 10. 오전 — 일의 조각들 [3.2]
 ("a modern Korean kitchen in the morning with sunlight on the counter, a half-finished pot of soup on the stove, a sink with a few dishes, an apron on a hook" + NOP, "md", [
  "이번에는, 오전으로 가 보겠습니다.",
  "오전에는 무엇을 하셨습니까.",
  "청소를 하다 말았을 수도, 장을 보다 빠뜨린 것이 있었을 수도 있습니다.",
  "오늘 하루는, 생각만큼 반듯하게 흘러가지 않았을지 모릅니다."]),
 ("a rustic round loaf of freshly baked bread with deep natural cracks across its golden crust, on a wooden board in an ancient Roman bakery in warm morning light, a few figs split open beside it" + NOP, "rd", [
  "나는 이런 장면을 적어 둔 적이 있습니다.",
  "빵을 구우면, 겉이 군데군데 갈라진다. [3.2]",
  "빵 굽는 사람이 바란 것은 아니지만, 그 갈라진 자리에도 나름의 아름다움이 있고, 오히려 입맛을 돋운다. [3.2]",
  "아주 잘 익은 무화과도, 그렇게 껍질이 터진다고 적었습니다. [3.2]"]),
 (f"{EMP} breaking a cracked round loaf of bread in his hands at a simple wooden table in warm morning light, a small contented smile", "ed", [
  "오늘 하루에도, 그렇게 갈라진 자리가 있었을 겁니다.",
  "계획대로 안 된 일, 반쯤 하다 만 일.",
  "그 갈라진 자리 덕분에, 오늘은 다른 날과 다른 오늘이 되었습니다.",
  "반듯하지 않은 하루도, 다 구워진 하루입니다."]),
 ("an older Korean couple's hands sharing a piece of toast and two cups of coffee at a sunny kitchen table in the morning, faces not shown, a newspaper folded beside them", "md", [
  "나는 같은 글에, 이런 말도 남겼습니다.",
  "나이 든 남자와 나이 든 여자에게서도, 무르익은 아름다움을 볼 수 있다. [3.2]",
  "오늘 아침 거울 속에서 본 얼굴도, 그런 얼굴이었을지 모릅니다.",
  "갈라지고 주름진 자리까지, 다 익어 가는 중입니다."]),
 ("a quiet stream flowing over smooth round stones in a forest at night, moonlight sparkling on the water" + NOP, "n", [
  "오늘 반쯤 하다 만 일들을, 하나씩 떠올려 보십시오.",
  "그리고 그 일들 위에, 오늘 날짜의 도장을 찍어 덮는다고 생각해 보십시오.",
  "오늘은 여기까지 했습니다.",
  "나머지는, 내일의 빵 굽는 시간에 맡기면 됩니다."]),

 # ── 11. 아침 — 일어나기 싫던 몸 [8.12]
 (f"{M} sitting on the edge of his bed at early morning, rubbing his stiff knee with both hands, a weary but determined face, pale blue dawn light through a curtain", "md", [
  "이제, 오늘 아침입니다.",
  "눈을 떴을 때, 몸이 어땠는지 떠올려 보십시오.",
  "무릎이 뻣뻣했을 수도, 이불 밖이 유난히 춥게 느껴졌을 수도 있습니다.",
  "그래도 당신은 일어났습니다."]),
 (f"{EMP} pushing aside a wool blanket and sitting up on a camp bed in a leather tent at grey dawn, rubbing his face, a reluctant, sleepy face", "e", [
  "나도 일어나기 싫은 아침이 많았습니다.",
  "그래서 이렇게 적었습니다.",
  "잠자리에서 일어나기 싫을 때는 기억하라. 사람과 함께 일하는 것은 사람의 본성에 맞는 일이고, [8.12]",
  "잠은, 말 못 하는 짐승들도 함께 하는 것이다. [8.12]"]),
 ("an ancient Roman army camp at pale blue dawn, rows of cream canvas tents, thin smoke from cold campfires, a few birds over a misty river" + NOP, "r", [
  "그 아침의 나는, 그 말로 겨우 몸을 일으켰습니다.",
  "그런데 오늘 밤의 나에게는, 그 말이 거꾸로 들립니다.",
  "사람의 일은 낮에 다 했으니, 이제는 짐승들처럼 그냥 자도 된다는 뜻으로요.",
  "오늘 할 몫은, 이미 끝났습니다."]),
 ("a soft early morning view of a quiet Korean neighborhood street with a bus stop, pale pink and blue dawn sky, a single street sweeper's broom leaning on a wall" + NOP, "md", [
  "오늘 아침 일어나, 당신이 처음 한 일을 떠올려 보십시오.",
  "물 한 잔을 마셨을 수도, 창문을 열었을 수도, 약을 챙겼을 수도 있습니다.",
  "그 작은 시작이, 오늘 하루를 끝까지 끌고 왔습니다.",
  "아침의 나에게, 수고했다고 말해 주십시오."]),
 ("a calm sea at dawn under a soft pink and silver sky, gentle waves, a single seabird gliding" + NOP, "n", [
  "이렇게, 하루를 끝까지 거슬러 올라왔습니다.",
  "밤에서 저녁으로, 오후로, 점심으로, 아침으로.",
  "한 장면씩 꺼내서, 한 장면씩 내려놓았습니다.",
  "이제 오늘 하루는, 시작한 자리로 돌아가 조용히 닫혔습니다."]),

 # ── 12. 하루는 하루살이 [4.35]
 (f"{EMP} standing on a stone terrace at night under a vast starry sky, his cloak loose, looking up with a calm, humbled face", "e", [
  "하루가 닫힐 때, 나는 이 짧은 줄을 떠올리곤 했습니다.",
  "모든 것은 하루살이다. 기억하는 사람도, 기억되는 것도. [4.35]",
  "오늘 나를 아프게 한 말도, 그 말을 기억하는 나도, 다 하루살이입니다.",
  "그러니 그 말이, 내 평생을 차지할 수는 없습니다."]),
 ("a quiet valley at night with a slow river reflecting the stars, thin mist on the water, soft moonlight" + NOP, "n", [
  "오늘이 아무리 길었어도, 오늘은 하루였습니다.",
  "오늘의 일은, 오늘의 크기만큼만 무겁습니다.",
  "밤이 되면, 그 크기는 더 작아집니다.",
  "그 작아진 하루를, 이제 손바닥 위에 올려놓아 보십시오."]),
 ("a single autumn leaf floating on the dark still surface of a moonlit pond, gentle ripples, silver light" + NOP, "n", [
  "그리고, 손바닥을 천천히 뒤집어 보십시오.",
  "하루가, 물 위의 잎사귀처럼 내려앉습니다.",
  "잎사귀는 물결을 따라, 저 멀리 갑니다.",
  "당신은 그 잎사귀를, 끝까지 지켜보지 않아도 됩니다."]),

 # ── 13. 내일 걱정 [6.31]
 (f"{W} lying in bed at night with her eyes open looking toward a calendar on the wall, a slightly anxious face, a small warm bedside lamp, a quilt", "m", [
  "그런데 하루를 다 내려놓았는데도, 내일이 슬그머니 찾아올 때가 있습니다.",
  "내일 병원에서 무슨 말을 들을지, 내일 그 사람을 어떻게 볼지.",
  "아직 오지 않은 장면들이, 하나둘 천장에 그려집니다.",
  "그 장면들을, 잠시 그대로 바라보십시오."]),
 (f"{EMP} waking up on a camp bed in a leather tent at night, propped on one elbow, taking a slow breath with a relieved face as if a bad dream has just ended, a {LAMP}", "e", [
  "나는 그런 밤을 두고, 이렇게 적었습니다.",
  "정신을 차리고, 너 자신을 다시 불러라. [6.31]",
  "잠에서 깨어 너를 괴롭힌 것이 꿈이었음을 알았을 때처럼, [6.31]",
  "깨어 있는 지금도, 주변의 일들을 그 꿈을 보듯 바라보라. [6.31]"]),
 ("soft clouds drifting slowly across a full moon over quiet dark hills, silver edges on the clouds" + NOP, "n", [
  "천장에 그려진 내일의 장면들은, 아직 꿈과 같습니다.",
  "꿈은 무섭게 보여도, 눈을 뜨면 흩어집니다.",
  "내일 일은, 내일의 내가 깨어서 보면 됩니다.",
  "오늘 밤의 나는, 그 꿈 앞에서 그냥 숨만 쉬면 됩니다."]),
 ("an ancient Roman bedroom at night with two wooden shutters open to a starry sky, an open window hole with no pane, a low bed with thick wool blankets, a " + LAMP + NOP, "r", [
  "내일이 다시 찾아오면, 이렇게 말해 주십시오.",
  "내일은 내일 아침에 만나자.",
  "오늘 밤 이 방에는, 내일이 들어올 자리가 없습니다.",
  "이 방에는 지금, 이불과 베개와 당신의 숨만 있습니다."]),

 # ── 14. 판단을 쉬게 [11.11] 다시 · 몸 풀기
 ("a soft meadow of wildflowers at night under a warm moon, gentle haze" + NOP, "n", [
  "이제, 몸을 한 곳씩 쉬게 해 보겠습니다.",
  "먼저 발끝입니다. 오늘 당신을 집에서 시장으로, 병원으로, 다시 집으로 데려다준 발.",
  "발가락에 남아 있는 힘을, 천천히 풀어 주십시오.",
  "발이 이불 속으로, 조금 무거워집니다."]),
 ("tall quiet pine trees against a starry sky, soft moonlight on the bark" + NOP, "n", [
  "다음은, 종아리와 무릎입니다.",
  "계단을 오르내리고, 줄을 서고, 버스를 기다리던 다리.",
  "무릎 뒤에 걸려 있던 긴장을, 살며시 놓아 주십시오.",
  "다리 전체가, 바닥 쪽으로 가라앉습니다."]),
 (f"a {LAMP} glowing on the sill of an open stone window niche at night, the moon visible beyond, warm stone textures" + NOP, "r", [
  "다음은, 허리와 등입니다.",
  "오늘 하루, 무언가를 들고 굽히고 버티던 곳.",
  "등이 요 위에 넓게 퍼진다고, 생각해 보십시오.",
  "요가, 당신의 무게를 다 받아 줍니다."]),
 ("a calm sea under a soft moon, a long gentle swell, faint warm light on the horizon" + NOP, "n", [
  "다음은, 두 손입니다.",
  "오늘 무언가를 쥐고, 썰고, 닦고, 건네던 손.",
  "손바닥을 펴고, 손가락 사이로 힘이 빠져나가게 두십시오.",
  "손이 할 일은, 오늘 다 끝났습니다."]),
 ("thin silver clouds drifting slowly past a full moon over a quiet sleeping valley" + NOP, "n", [
  "다음은, 어깨와 목입니다.",
  "하루 종일 머리를 받치고, 남의 말에 고개를 끄덕이던 곳.",
  "어깨가 귀에서 멀어지듯, 아래로 내려앉게 두십시오.",
  "목이 베개에, 조금 더 깊이 기댑니다."]),
 ("a still mountain lake at night reflecting the moon and stars, a soft glow behind the ridge" + NOP, "n", [
  "마지막으로, 얼굴입니다.",
  "이마를 펴고, 눈썹 사이를 풀고, 다문 입술을 살짝 놓아 주십시오.",
  "오늘 여러 사람 앞에서 지었던 표정들을, 이제 하나도 짓지 않아도 됩니다.",
  "얼굴이, 아무 표정도 없이 편안해집니다."]),

 # ── 15. 세 가지로 된 나 [12.3]
 (f"{EMP} lying on his back on a simple bed under a wool blanket in a stone bedroom at night, eyes closed, hands folded on his chest, a peaceful face, a {LAMP} on a stool", "e", [
  "나는 마지막 권에, 사람이 무엇으로 되어 있는지 적었습니다.",
  "너는 세 가지로 되어 있다. 작은 몸, 작은 숨, 그리고 생각하는 마음. [12.3]",
  "몸과 숨은 네가 돌볼 몫이고, 마음만이 온전히 너의 것이다. [12.3]"]),
 ("a wide field under a sky full of soft stars, a single path leading toward a faint warm glow on the horizon" + NOP, "n", [
  "작은 몸은, 지금 이불 속에서 쉬고 있습니다.",
  "작은 숨은, 지금 저 혼자 오가고 있습니다.",
  "이제 남은 것은, 마음 하나입니다.",
  "그 마음에서도, 마지막으로 떼어 낼 것들이 있습니다."]),
 (f"{EMP} sitting by an open window at night with a scroll resting closed on his lap, looking out at the stars with a serene, unburdened face", "e", [
  "남이 하거나 말한 것, 네가 하거나 말한 것, [12.3]",
  "그리고 앞으로 일어날까 봐 마음을 어지럽히는 것들을, 마음에서 떼어 내라. [12.3]",
  "지나간 시간과 다가올 시간에 붙은 것들을, 다 떼어 내라. [12.3]",
  "그리고 오직 너의 삶인 것, 곧 지금만을 살아라. [12.3]"]),
 ("a smooth round white stone resting on soft moss in a quiet forest clearing at night, moonlight on its surface, tiny dew drops" + NOP, "n", [
  "그렇게 떼어 내고 나면, 마음은 어떤 모양이 될까요.",
  "나는 옛 철학자 엠페도클레스의 시를 빌려, 이렇게 적었습니다.",
  "사방이 둥글고, 기쁜 쉼 속에 머무는 공처럼. [12.3]",
  "모난 데 없이, 아무 데도 기대지 않고, 그저 쉬고 있는 둥근 마음입니다."]),
 ("a full moon glowing softly above a calm sea, a long silver path of light on the water" + NOP, "n", [
  "오늘 밤 당신의 마음도, 그렇게 둥글어지고 있습니다.",
  "낮에 생긴 모서리들이, 하나씩 닳아 없어집니다.",
  "들은 말의 모서리, 한 말의 모서리, 내일의 모서리.",
  "남은 것은, 둥글고 조용한 쉼뿐입니다."]),

 # ── 16. 별 [11.27]
 (f"{EMP} standing outside his tent at night looking up at a sky full of bright stars with a quiet, wondering face, the camp sleeping behind him", "e", [
  "피타고라스를 따르던 사람들은, 아침마다 하늘을 올려다보라고 했습니다.",
  "늘 같은 일을, 같은 방식으로 해내는 별들을 떠올리기 위해서. [11.27]",
  "그리고 별들의 맑음과, 꾸밈없음을 떠올리기 위해서. [11.27]",
  "별에는, 아무 가림막도 없다. [11.27]"]),
 ("a vast night sky full of soft stars over a dark line of hills, the milky way faint and gentle, a calm warm glow at the horizon" + NOP, "n", [
  "그들은 아침에 별을 보았지만, 우리는 오늘 밤 별을 떠올려 보겠습니다.",
  "오늘 당신이 무엇을 했든, 별은 오늘도 제자리에서 빛났습니다.",
  "당신이 실수한 시각에도, 당신이 웃은 시각에도.",
  "별은 서두르지도, 미루지도 않고, 그저 자기 일을 했습니다."]),
 ("a still lake reflecting a sky full of stars, a thin warm line of light on the far shore, reeds in silhouette" + NOP, "n", [
  "별에는 가림막이 없습니다.",
  "꾸민 얼굴도, 숨긴 마음도 없이, 그냥 있는 그대로 빛납니다.",
  "오늘 밤 당신도, 아무것도 가리지 않아도 됩니다.",
  "이 어둠 속에서는, 누구에게도 보일 필요가 없으니까요."]),
 ("a modern Korean apartment balcony at night with a few potted plants, a small folding chair, the night sky with a few stars above the city glow, warm light from the room behind" + NOP, "m", [
  "예를 들어, 잠이 안 와 베란다에 나가 본 밤이 있습니다.",
  "도시 불빛 사이로, 별 두어 개가 겨우 보입니다.",
  "그런데 그 작은 별 하나가, 이상하게 마음을 가라앉혀 줍니다.",
  "저 별은 오늘 하루, 나에게 아무것도 바라지 않았구나, 하고요."]),

 # ── 17. 포도 [11.35] — 에픽테토스
 ("a cluster of ripe purple grapes on the vine in a moonlit vineyard, dew on the grapes, soft silver light" + NOP, "n", [
  "에픽테토스의 말 가운데, 내가 좋아해 옮겨 적은 줄이 하나 더 있습니다.",
  "덜 익은 포도, 잘 익은 송이, 말린 포도. 모두 변화다. [11.35]",
  "없어지는 것이 아니라, 아직 없는 무언가가 되는 것이다. [11.35]"]),
 ("a small clay bowl of dried raisins and a few fresh grapes on a wooden table in an ancient Roman pantry at night, a " + LAMP + NOP, "r", [
  "오늘이라는 하루도, 그렇게 변하는 중입니다.",
  "오늘은 지금 이 밤을 지나, 어제가 될 것입니다.",
  "없어지는 것이 아니라, 당신 안의 무언가가 되는 것입니다.",
  "오늘 배운 것, 오늘 참은 것이, 내일의 당신이 됩니다."]),
 ("a quiet night landscape of terraced vineyards on gentle hills under a warm moon, soft mist in the low places" + NOP, "n", [
  "그러니 오늘을 꽉 붙잡고 있지 않아도 됩니다.",
  "덜 익은 포도가 송이가 되듯, 송이가 단 열매로 마르듯.",
  "잠은, 오늘을 어제로 익혀 주는 시간입니다.",
  "당신은 그저 누워서, 익어 가면 됩니다."]),

 # ── 18. 속으로 웃은 마음 [11.31]
 (f"{EMP} lying under a wool blanket in a leather tent at night with his eyes closed and a small, private smile on his lips, a {LAMP} burning very low", "e", [
  "나는 어느 날, 옛 시의 한 줄만 달랑 적어 둔 적이 있습니다.",
  "그리고 내 마음은, 속으로 웃었다. [11.31]",
  "무엇 때문에 웃었는지는, 적지 않았습니다.",
  "그냥 그 한 줄을, 오래 간직하고 싶었습니다."]),
 ("a warm modern Korean living room at night seen from the hallway, a grandchild's small drawing taped to the refrigerator, a soft lamp, toys put away in a basket" + NOP, "m", [
  "오늘 하루에도, 속으로 웃은 순간이 하나쯤 있었을 겁니다.",
  "손주가 한 엉뚱한 말, 텔레비전 속 작은 장면, 오랜만에 맛있던 한 숟갈.",
  "누구에게 말하기엔 너무 작은, 그런 웃음.",
  "그 순간을, 지금 한 번 다시 떠올려 보십시오."]),
 ("a summer meadow at night with soft glowing fireflies over the grass, a warm moon" + NOP, "n", [
  "입가가, 아주 조금 풀어지셨을지 모릅니다.",
  "그 작은 웃음을, 오늘 하루의 마지막 장면으로 정하겠습니다.",
  "들은 말도, 한 말도, 내일의 일도 아니라,",
  "속으로 웃은 그 순간 하나를 안고, 하루를 닫습니다."]),

 # ── 19. 다시 판단을 쉬게 [11.11] 복습 · 숨
 ("a slow wide river under the moon, smooth water, soft reflections, faint light on the far bank" + NOP, "n", [
  "이제 처음의 그 말을, 한 번 더 떠올려 보겠습니다.",
  "그 일들이 너를 찾아오는 것이 아니라, 네가 그것들에게 가는 것이다.",
  "오늘 밤 당신은, 하루의 장면들 사이를 다 걸어 보았습니다.",
  "그리고 이제, 어디에도 가지 않고 이 자리에 누워 있습니다."]),
 (f"a quiet ancient Roman bedroom at night, a low bed with thick wool blankets and a soft pillow, a {LAMP} burning very low on a wooden stool, moonlight on the floor" + NOP, "r", [
  "판단을 쉬게 하면, 일들도 조용히 머문다고 했습니다.",
  "오늘의 일들은, 지금 문밖에서 조용히 머물고 있습니다.",
  "아무도 문을 두드리지 않습니다.",
  "이 밤은, 온전히 당신의 것입니다."]),
 ("a starry night sky over a calm sea, a soft glow along the horizon, gentle moonlight on the water" + NOP, "n", [
  "숨을 들이쉬면서, 마음속으로 지금, 하고 말해 보십시오.",
  "숨을 내쉬면서, 마음속으로 쉼, 하고 말해 보십시오.",
  "지금, 그리고 쉼. 그 두 마디를 숨에 실어, 몇 번 되풀이해 보십시오.",
  "숨이 짧아도 길어도, 그대로 괜찮습니다."]),
 ("a quiet night landscape: soft rolling hills under the moon, a lone old tree, a thin mist in the valley" + NOP, "n", [
  "생각이 끼어들면, 그 생각에게도 인사만 하고 보내십시오.",
  "이 생각은 꼭 필요한 생각이 아니다.",
  "그리고 다시 숨으로 돌아옵니다. 지금, 그리고 쉼.",
  "몇 번을 놓쳐도 괜찮습니다. 돌아올 때마다, 조금 더 깊어집니다."]),

 # ── 20. 맺음 — 다시 짚고 잠으로
 (f"{EMP} lying on a simple camp bed under a thick wool blanket inside a leather tent at night, eyes closed, a deeply peaceful face, a {LAMP} burning very low on a stool", "e", [
  "나는 막사의 등불을 더 낮추고, 오늘 밤 내려놓은 것들을 한 번 더 짚어 봅니다.",
  "저녁에 들은 말은, 밀랍판처럼 문질러 지웠습니다.",
  "내가 한 말은, 내일 아침의 한마디로 남겨 두었습니다."]),
 ("a slow river under starlight, soft mist on the water, a gentle moon glow" + NOP, "n", [
  "오후의 얼굴들은, 고단했겠다는 인사와 함께 보냈습니다.",
  "오늘 한 작은 친절은, 이미 받은 보상으로 품었습니다.",
  "점심의 자랑은, 도시 쥐의 식탁으로 두었습니다."]),
 ("a sky full of soft stars above a quiet valley, a faint warm glow at the horizon" + NOP, "n", [
  "하다 만 일들은, 갈라진 빵처럼 오늘 날짜로 덮었습니다.",
  "아침의 무거운 몸에게는, 수고했다고 말해 주었습니다.",
  "그리고 내일은, 내일 아침에 만나기로 했습니다."]),
 ("an ancient Roman villa bedroom at night with two wooden shutters swung wide open to a starry sky, an open window hole with no pane, thick wool blankets, a " + LAMP + NOP, "r", [
  "이제 남은 것은, 작은 몸과 작은 숨과 둥근 마음입니다.",
  "몸은 이불 속에, 숨은 저 혼자, 마음은 둥글게.",
  "다 하지 못하고 잠이 들어도, 괜찮습니다.",
  "남은 장면들은, 내일 밤에도 그 자리에 있습니다."]),
 ("a still lake at night with the moon reflected perfectly, soft reeds, gentle silver light" + NOP, "n", [
  "오늘 하루를, 여기까지 데려온 사람이 있습니다.",
  "바로, 이 이불 속에 누워 있는 당신입니다.",
  "그 사람에게, 오늘 정말 수고했다고 말해 주십시오.",
  "그리고 이제, 그 사람을 쉬게 해 주십시오."]),
 (f"a small ancient Roman garden at night with a quiet round stone fountain basin, laurel bushes and a {LAMP} on the fountain rim, open sky with stars, no buildings" + NOL + NOP, "r", [
  "이제 내 목소리는, 점점 더 작아질 겁니다.",
  "듣다가 잠이 들어도, 아무것도 놓치지 않습니다.",
  "속으로 웃은 장면 하나를 품고, 그대로 잠기면 됩니다."]),
 ("soft clouds glowing faintly under the moon over a sleeping valley, a quiet silver light" + NOP, "n", [
  "숨을 천천히 들이쉬면서, 마음속으로 지금.",
  "숨을 길게 내쉬면서, 마음속으로 쉼.",
  "그렇게 숨과 쉼을 하나씩 겹쳐 가면 됩니다.",
  "아무도 당신을 서두르게 하지 않는 밤입니다."]),
 ("a starry night sky over a calm sea, a soft glow along the horizon, gentle moonlight on the water, everything still" + NOP, "n", [
  "오늘 하루는, 잘 닫혔습니다.",
  "별은 오늘 밤에도, 가림막 없이 제자리에 있습니다.",
  "그 별 아래에서, 편히 주무십시오."]),
]

# 썸네일 3장 — 모두 황제(그 편 상황 속). 머리말·꼬리말은 scripts/side/gen/EDL261213-thv.json 과 같고 가운데 상황 문장만 바꾼다.
# 12/18 교훈: 어두운 주황(불·등잔)은 lf14_t1·lf15_t1 과 thumbs 검사에서 걸림 → 은청 달빛·푸른 황혼·라벤더·흰빛으로 처음부터 갈라 만든다.
THV_TAIL = (" Ancient Roman setting only: stone, wood, clay, bronze, wool. No modern objects, no modern furniture, no glass. Photorealistic cinematic film still, shallow depth of field. "
            "Composition for a horizontal 16:9 frame: the man is on the right side, his head and shoulders large, his face filling the right 40 percent of the frame with eyes in the upper third; "
            "the left 55 percent of the frame is a soft out-of-focus darker background with no objects and no people. Rich warm colours, crisp sharp detail on the skin and eyes, strong readable emotion on his face. No text, no letters, no logos.")
THV_TAIL_BRIGHT = THV_TAIL.replace("soft out-of-focus darker background", "soft out-of-focus bright sunlit background")
THUMBS = {
 f"{PFX}te_1": ("He lies on his side on a bed under a cream wool blanket at night, his head on a pillow, eyes open and staring into the dark, his face tired and heavy with thoughts of the day, "
                "cold silver-blue moonlight from an open window falling across his face, deep blue night." + THV_TAIL),
 f"{PFX}te_2": ("He stands at an open stone window at deep blue twilight and looks up at the first stars with a slow exhale, his eyes soft and relieved, the burden of the day leaving his face, "
                "cool violet and lavender evening light on his face." + THV_TAIL),
 f"{PFX}te_3": ("He sits on the edge of a bed and gently closes a scroll in his hands, his eyes half closed and a faint peaceful smile, at the very end of a long day, "
                "soft pale moonlight and silver-white light on his face, calm and airy." + THV_TAIL),
 f"{PFX}te_4": ("He leans his head back against a stone wall beside a dark doorway at night, eyes closed, letting out a long breath, a weary but releasing face, "
                "soft teal-blue moonlight and gentle mist." + THV_TAIL),
 # 12/20 thumbs 검사: 푸른·은청 밤(te_1·te_3·te_4)은 지난 썸네일(lf14~16)과 색감이 겹쳐 실패, 보라 황혼(te_2)만 통과 → 장밋빛·민트 새벽·흰빛 더 만든다
 f"{PFX}te_6": ("He stands on a terrace at dusk under a vast rose-pink and coral sky, his eyes closed and a long slow exhale, the weight of the day leaving his face, "
                "soft pink and peach light on his face, airy and luminous." + THV_TAIL_BRIGHT),
 f"{PFX}te_7": ("He sits on a bed at pale dawn-like moonrise in a room of white plaster, holding a closed scroll on his lap, eyes gently lowered with a calm, relieved face, "
                "soft mint-green and pale turquoise light on his face, very bright and airy." + THV_TAIL_BRIGHT),
 f"{PFX}te_8": ("He lies on a pillow with white linen, half turned toward the camera, eyes open but drowsy and peaceful, a faint smile, "
                "bright creamy white and soft gold morning-like light flooding the frame, high-key, almost no shadows." + THV_TAIL_BRIGHT),
 f"{PFX}te_9": ("He stands in a field of tall grass under a huge golden full moon at night, looking up with a softened, tear-bright, relieved face, "
                "deep indigo sky with stars, strong golden moonlight rim on his face and hair." + THV_TAIL),
 f"{PFX}te_5": ("He lies on his back in a bed under a white linen sheet in a pale moonlit room, eyes gently closed, a deeply peaceful, unburdened face, "
                "soft white and silver moonlight washing over his face, high-key, bright and airy." + THV_TAIL_BRIGHT),
}
REDO = {   # 12/20 격자: 유리 갓 등잔 · 유리창 · 현대식 부엌 · 벽등
 "lf17e_066": f"{EMP} pushing aside a wool blanket and sitting up on a camp bed in a leather tent at grey dawn, rubbing his face, a reluctant sleepy face. No lanterns, no lamps",
 "lf17s_009": f"a quiet ancient Roman bedroom at night, a low wooden bed with a rumpled wool blanket, an empty wooden stool, a plain plastered wall with a small square opening showing the moon, no window pane, a {LAMP} on the stool, no lanterns, no wall lamps" + NOP,
 "lf17s_020": f"a single cracked clay bowl on a rough wooden table in a simple ancient Roman stone kitchen at night, a few olives beside it, clay jars and a stone hearth, a {LAMP}, no lanterns, no wall lamps" + NOP,
 "lf17s_033": f"a peaceful ancient Roman villa atrium at dusk with a shallow square rain pool reflecting a violet sky, plain plastered walls and stone columns, a wooden bench, potted laurel, a {LAMP} on the pool's edge, no lanterns, no wall lamps" + NOP,
 "lf17s_076": f"an ancient Roman bedroom at night with a low bed and thick wool blankets, two wooden shutters swung wide open on a bare stone wall opening showing a starry sky, no window pane, a {LAMP}, no lanterns, no wall lamps" + NOP,
 "lf17s_105": f"an ancient Roman villa bedroom at night seen from the foot of the bed, thick wool blankets, two wooden shutters open on a bare opening to a starry sky, no window pane, a {LAMP} on a stool, no lanterns, no wall lamps" + NOP,
}
CROP = {"lf17r_009": "lf17c_009", "lf17r_020": "lf17c_020", "lf17r_033": "lf17c_033", "lf17r_105": "lf17c_105"}   # 12/20 다시 만든 장면에도 작은 랜턴이 남아 그 부분을 잘라 낸 사본(16:9 유지)
SRC_RE = re.compile(r"\s*\[([^\]]+)\]\s*$")
NIGHT_S = ("Photorealistic cinematic film still, peaceful night that is still softly bright and warm: amber lamplight and gentle silver-blue moonlight, "
           "details visible, calm and cozy, not dark, low contrast, shallow depth of field, 35mm film grain, horizontal 16:9.")
DAYL_S = "Photorealistic cinematic film still, warm soft daylight, amber and cream tones, bright and calm, shallow depth of field, 35mm film grain, horizontal 16:9."
ROMAN_S = " Ancient Roman setting only: stone, wood, clay, bronze, wool. No modern objects, no glass, no text, no logos."
MODERN_S = " Present-day Korea, ordinary real life. No Roman elements, no text, no readable screens, no logos."
NATURE_S = " Timeless nature. No buildings, no people, no text, no logos."
# 황제(grok) 는 긴 꼬리, 사람 없는 장면(z-image) 은 780자 상한(gen.py ZIMG_MAX) 때문에 짧은 꼬리
LIGHTS = {"e": NIGHT + ROMAN_T, "ed": DAYL + ROMAN_T, "r": NIGHT_S + ROMAN_S, "rd": DAYL_S + ROMAN_S,
          "n": NIGHT_S + NATURE_S, "m": NIGHT_S + MODERN_S, "md": DAYL_S + MODERN_S}


def prompt_of(scene, kind):
    p = scene + ". " + LIGHTS[kind]
    return (EMP_ID + " " + p) if kind in ("e", "ed") else p


def rows():
    out = []; n = 0
    for g, (scene, kind, lines) in enumerate(G, 1):
        img = f"{PFX}{'e' if kind in ('e', 'ed') else 's'}_{g:03d}"
        if img in REDO: img, scene = PFX + "r_" + img.split("_", 1)[1], REDO[img]
        img = CROP.get(img, img)
        for t in lines:
            n += 1
            m = SRC_RE.search(t); src = m.group(1) if m else None
            out.append({"k": f"z{n:03d}", "n": n, "g": g, "img": img, "scene": scene, "kind": kind, "emp": True,
                        "text": SRC_RE.sub("", t).strip(), "src": src})
    return out


def jobs():
    E_, S_ = [], []; seen = set(); INV = {v: k for k, v in CROP.items()}
    for r in rows():
        r["img"] = INV.get(r["img"], r["img"])
        if r["img"] in seen: continue
        seen.add(r["img"])
        p = prompt_of(r["scene"], r["kind"])
        if r["kind"] in ("e", "ed"):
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
        json.dump(E_ + T_, open(os.path.join(gd, f"EDL{DAY}-{PFX}e.json"), "w"), ensure_ascii=False, indent=1)
        json.dump(S_, open(os.path.join(gd, f"EDL{DAY}-{PFX}s.json"), "w"), ensure_ascii=False, indent=1)
    if len(sys.argv) <= 2 or sys.argv[2] == "voice":
        V = []
        for r in R_:
            rt = r["k"] in RETAKE
            V.append({"name": r["k"], "id": EMPV, "line": r["text"], "emotion": "tonedown",
                      "tempo": 0.9 if rt else (OPEN_TEMPO if r["n"] <= OPEN_N else TEMPO), **({"take": RETAKE[r["k"]]} if rt else {})})
        json.dump({"requested": "2026-12-20T09:30", "note": "lf17 불 끄고 누워서 듣는 명상록 — 지나간 하루 1시간 · 황제 명일 첫 8줄 0.95 뒤 0.82", "tag": TAG, "keep": True,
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
    j = 0
    for g, rs in sorted(groups.items()):
        opening = all(r["n"] <= OPEN_N for r in rs)
        if opening:   # 첫 8줄: 검은 화면 페이드 없이 바로 장면(첫 30초)
            s = {"type": "still", "src": rs[0]["img"], "voice": [r["k"] for r in rs], "pre": 0.3 if j == 0 else 0.6, "gap": OPEN_GAP, "post": 0.8,
                 "move": {"zoom": [1.0, 1.05] if j % 2 == 0 else [1.05, 1.0]}}
            if j > 0: s.update({"tin": "dissolve", "fin": 0.8})
        else:         # 잠들기 전 형식: 장면마다 검은 화면에서 천천히 밝아지고(2.5초) 천천히 어두워진다(2.5초)
            s = {"type": "still", "src": rs[0]["img"], "voice": [r["k"] for r in rs], "pre": 2.5, "gap": GAP, "post": 4.0,
                 "move": {"zoom": [1.0, 1.05] if j % 2 == 0 else [1.05, 1.0]}, "tin": "black", "fin": 2.5, "tout": "black", "fout": 2.5}
        srcs = [r["src"] for r in rs if r["src"]]
        if srcs:
            s["overlays"] = [{"kind": "caption", "text": " · ".join(dict.fromkeys(label(x) for x in srcs)), "at": 1.0, "pos": "top", "left": 150}]
        shots.append(s); j += 1
    shots.append({"type": "black", "dur": 6.0, "fixed": True})
    n = len(shots)
    tracks = ["sad_1.mp3", "cinematic_5.mp3", "sad_5.mp3", "cinematic_4.mp3", "sad_3.mp3", "sad_1.mp3", "cinematic_5.mp3"]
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
         "id": "edl_lf17", "voice_dir": f"social/side/voice_samples/{TAG}", "voice_files": vf, "subs": subs,
         "monologue_voices": [r["k"] for r in R_], "music": mus, "shots": shots, "cast_voices": []}
    json.dump(S, open(os.path.join(HERE, "spec_lf17.json"), "w"), ensure_ascii=False, indent=1)
    print(f"장면 {n}개")


if __name__ == "__main__":
    {"gen": gen, "spec": spec}[sys.argv[1]]()
