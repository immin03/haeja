"""롱폼 E 수면 lf24 (1/2 토 21:00) 「쉬어도 쉬어지지 않는 머리, 생각을 하나씩 끄는 명상록 1시간 | 명상록」
계획 ed_longform_plan 1/2 행: E 수면 · 12권 · '누워서 듣는 명상록 — 쉬어도 쉬어지지 않는 머리를 끄는 1시간'(쇼츠 쉬어지지 않음 1,224회 근거).
계획 제목은 lf17 과 57% 비슷해 title 검사 실패 → '쉬어도 쉬어지지 않는 머리, 생각을 하나씩 끄는' 으로 바꿔 통과.
lf06(내려놓기)·lf07(고마운 사람)·lf17(하루 거꾸로 되짚기)와 다르게: 머릿속을 불 켜진 집으로 보고, 방(할 일·남의 말·걱정·쉬면 안 될 것 같은 마음·
 지난 일·화면·계산·기대·몸·나를 탓함·내일) 열한 개의 불을 하나씩 끄는 구성. 끝에 남는 것은 모든 방을 고루 비추는 하나의 빛 [12.30].
인용 절은 전부 장부에서 안 쓴 절. 주인공 권 12권(앞 편 lf23 은 10권).
lf06 방식(속도 0.82, 줄 사이 쉼 2초, 장면마다 검은 화면 2.5초 페이드, 음악 0.05, grain 2.0·crf 21). 소개 없이 0초부터 본문.
12/13 점검: 첫 8줄은 속도 0.95 + 쉼 0.6초. 12/28 결정: 첫 20초 그림 4장(첫 4줄 한 줄 한 장), 검은 띠 없음(bar 0), 자막 1.55.
실제 사례(출처 확실한 것만, 앞 편들에 안 쓴 것):
 세네카 『도덕 서한』 56 — 공중목욕탕 위층에 살며 들리는 소리(역기 드는 사람의 끙끙거림, 안마사의 손바닥, 공 세는 소리, 욕탕에서 노래하는 사람, 첨벙, 과자·소시지 장수),
  바깥이 소란해도 안에 소란이 없으면 된다·마음이 들끓으면 동네가 조용한들 무슨 소용, 그리고 끝에 '그래도 곧 이사하겠다'
 세네카 『마음의 평정에 대하여』 17 — 소크라테스는 아이들과 노는 것을 부끄러워하지 않았고, 카토는 나랏일에 지친 마음을 포도주로 풀고, 스키피오는 춤을 추었다,
  마음에 쉼을 주어야 한다, 쉬고 나면 더 낫고 날카롭게 일어선다, 기름진 밭도 쉬지 않고 거두면 곧 지친다
 소 플리니우스 『서한집』 3.1 — 일흔일곱을 넘긴 스푸린나의 하루(침상에서 조금 더 머묾, 삼 마일 걷기, 벗과 이야기·책 읽어 주기, 목욕·햇볕·공놀이, 깔끔하고 소박한 저녁,
  눈과 귀가 밝고 몸이 가벼움), 플리니우스 '나도 나이 들면 그렇게 살고 싶다'
황제(e)와 현대 장면(m)은 한 화면에 섞지 않는다. 현대 장면은 이름 없는 보편 장면.

저장소 루트에서:
  python3 scripts/side/ed_long/lf24.py gen    → scripts/side/gen/EDL270102-lf24{e,s,q,p,o}.json(그림·썸네일) + voices_req.json(tag lf24)
  python3 scripts/side/ed_long/lf24.py spec   → spec_lf24.json
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
TAG = "lf24"
PFX = "lf24"
DAY = "270102"
EMPV = "tc_62d66c2d1523be99355fda02"   # 명일(황제)
TEMPO = 0.82
GAP = 2.0
OPEN_N, OPEN_TEMPO, OPEN_GAP = 8, 0.95, 0.6   # 12/13 점검: 첫 30초에 절반이 나감 → 첫 8줄은 빠르고 촘촘하게
RETAKE = {"z201": 2, "z203": 2, "z288": 3}   # 1/2 음성 관문: z201·z288 이 같은 문장·같은 take 라 파형이 똑같아 관문이 자리를 혼동 → z288 문장 바꿔 take 3. 조각 검사: 말 속도 4.00·4.04·4.14자/초(기준 4.2) → take 2 · 0.9
TITLE = "쉬어도 쉬어지지 않는 머리, 생각을 하나씩 끄는 명상록 1시간 | 명상록"
THESIS = "몸은 누워도 마음이 방마다 켜 둔 판단의 불이 머리를 깨워 두니, 방의 이름을 불러 주고 하나씩 끄면 모든 방을 고루 비추는 하나의 고요한 빛만 남는다"

NIGHT = ("Photorealistic cinematic film still of a peaceful evening or night scene that is still softly bright and warm: glowing amber lamplight "
         "and gentle silver-blue moonlight, details clearly visible, honey, cream and soft blue tones, calm and cozy, not dark, not gloomy, low contrast, "
         "shallow depth of field, 35mm film look with subtle grain, horizontal 16:9.")
DAYL = ("Photorealistic cinematic film still, warm soft natural daylight, gentle amber and cream tones, bright, calm, not gloomy, "
        "shallow depth of field, 35mm film look with subtle grain, horizontal 16:9.")
ROMAN_T = " Ancient Roman setting only: stone, wood, clay, bronze, wool. No modern objects, no modern furniture, no glass, no text, no letters, no readable writing, no logos."
LAMP = "small flat open terracotta oil lamp shaped like a shallow saucer with one tiny flame at its spout, no chimney, no lantern, no glass"
EMP_REF = "social/side/gen/ref_emp_face.jpeg"
EMP_ID = ("The man is exactly the person in the reference image: the same face, the same curly grey hair and grey curly beard, "
          "brown tunic and red cloak with a round bronze brooch. Keep his face identical to the reference.")
EMP = "the same man as the reference image (Roman emperor Marcus Aurelius)"
NOP = " Empty scene with no people at all."
NOL = " No lanterns, no lamp posts, no wall lamps, no glass anywhere."

M = "a Korean man about 64 with short grey hair"
W = "a Korean woman about 62 with a short grey bob"
HALL = ("a long quiet ancient Roman villa corridor at night with plastered walls and a row of wooden doorways, {}, moonlight on the stone floor. No lanterns, no glass." + NOP)

# (장면, 종류, [줄...]) 종류: e=황제(grok+ref, 로마 밤) / ed=황제 낮 / r=로마 밤 / rd=로마 낮 / n=자연 밤 / nd=자연 낮 / m=현대 밤 / md=현대 낮
# 줄 끝 [권.절] = 화면 위 출처 표기. 한 줄 = 녹음 한 줄.
G = [
 # ── 0초: 생활 장면 한 컷 → 얻는 것 (첫 8줄 빠르게 · 첫 4줄은 한 줄에 그림 한 장)
 (f"{M} lying on his back in bed in a dim modern Korean bedroom at night, eyes wide open, staring at the ceiling with a tired, restless face, a quilt pulled up to his chest, soft silver moonlight from a curtained window", "m", [
  "예순넷, 일찍 불을 끄고 누웠는데, 새벽 두 시까지 천장만 보고 있던 밤이 있으셨을 겁니다."]),
 (f"{W} sitting on a sofa in a modern Korean living room in the evening with her hands in her lap, the TV screen dark, her eyes far away and troubled, a warm small lamp", "m", [
  "몸은 하루 종일 쉬었는데, 머리는 한 번도 쉬지 않은 날이었습니다."]),
 ("an ancient Roman villa at night seen from a dark garden, several small square window openings on the wall still glowing warm amber from lamps inside, cypress trees, a starry sky" + NOL + NOP, "r", [
  "오늘 밤 한 시간, 머릿속에 켜진 불을 하나씩 끄겠습니다."]),
 (f"the same ancient Roman villa at night seen from the garden, only one small window opening still glowing warm amber and the others now dark, soft moonlight on the walls, cypress trees" + NOL + NOP, "r", [
  "할 일의 불, 남의 말의 불, 걱정의 불, 지난 일의 불을, 차례로 하나씩입니다.",
  "다 끄기 전에 잠이 드시면, 그것이 가장 좋은 끝입니다."]),
 (f"{EMP} sitting upright on a low camp bed inside a leather army tent at night, elbows on his knees, eyes open and restless, a furrowed brow, a {LAMP} on a wooden stool", "e", [
  "나도 북쪽 전쟁터의 막사에서, 몸은 누웠는데 머리는 밤새 일하던 날이 많았습니다.",
  "누구를 보낼지, 무엇이 모자랄지, 누가 무슨 말을 했는지.",
  "그런 밤에 나는, 머리의 불을 끄는 말들을 나 자신에게 적어 두었습니다."]),

 # ── 몸 눕히기 · 숨 [8.54]
 ("a calm lake at dusk under a soft rose and lavender afterglow, the first stars appearing, gentle reeds at the shore" + NOP, "n", [
  "오늘 밤은 그 말들을, 당신과 함께 하나씩 꺼내 보겠습니다.",
  "먼저 베개를 한 번 고쳐 베고, 편한 쪽으로 몸을 눕혀 주십시오.",
  "이불의 무게가, 어깨와 가슴 위에 가만히 얹히는 것을 느껴 보십시오.",
  "오늘은 애써 잠들려고 하지 않으셔도 됩니다."]),
 ("a soft meadow of silver grass under a full moon, a gentle breeze bending the grass, a faint warm glow along the horizon" + NOP, "n", [
  "잠은 쫓아가면 달아나고, 가만히 있으면 찾아옵니다.",
  "숨을 들이쉴 때, 배가 조금 부풀어 오르는 것을 느껴 보십시오.",
  "내쉴 때는, 들이쉰 것보다 조금 더 길게, 천천히.",
  "코끝을 지나는 공기가, 들어올 때는 조금 서늘하고 나갈 때는 조금 따뜻합니다."]),
 (f"{EMP} lying on his back on a camp bed in a leather tent at night, eyes closed, one hand on his chest rising with a slow breath, a {LAMP} burning low", "e", [
  "나는 숨에 대해, 이런 말을 적은 적이 있습니다.",
  "이제는 네 숨만 너를 둘러싼 공기와 어울리게 하지 말고, 네 생각도 모든 것을 품은 지성과 어울리게 하라. [8.54]",
  "숨이 공기를 따라 들고 나듯이, 생각도 억지 없이 흐르게 두라는 뜻이었습니다.",
  "오늘 밤 우리는, 생각을 붙잡지도 쫓아내지도 않을 겁니다."]),
 ("a slow wide river under starlight, a few leaves floating on the dark water, soft mist, a gentle moon glow" + NOP, "n", [
  "생각이 떠오르면, 아 떠오르는구나, 하고 그냥 보기만 하면 됩니다.",
  "강물 위로 나뭇잎이 흘러가는 것을, 강둑에서 바라보듯이 말입니다.",
  "잎을 건져 올리지 않아도, 강은 제 갈 길을 갑니다.",
  "숨을 한 번 더, 길게 내쉬어 보십시오."]),

 # ── 머릿속 집 [12.19]
 ("a large ancient Roman villa interior at night seen from the atrium, several doorways around the courtyard each still glowing warm amber from a lamp inside, a shallow rain pool reflecting the moon" + NOL + NOP, "r", [
  "이제 머릿속을, 불이 켜진 큰 집이라고 생각해 보십시오.",
  "방이 여러 개 있고, 방마다 아직 불이 켜져 있습니다.",
  "어떤 방에서는 내일 할 일이, 어떤 방에서는 낮에 들은 말이 아직 웅성거립니다.",
  "몸은 침실에 누웠는데, 마음은 이 방 저 방을 돌아다니고 있습니다."]),
 (f"{EMP} walking slowly down a dim villa corridor at night holding a {LAMP} in his hand, pausing at an open doorway and looking in with a searching, thoughtful face", "e", [
  "나는 그런 밤이면, 내 마음에 이렇게 물었습니다.",
  "지금 내 마음에 무엇이 있는가. 두려움인가, 의심인가, 바라는 마음인가, 그런 것 가운데 무엇인가. [12.19]",
  "이름을 붙이면, 그 방이 어느 방인지 알게 됩니다.",
  "알게 되면, 그 방의 불을 끌 수 있습니다."]),
 (f"{EMP} sitting on the edge of a bed at night looking down at a small wooden string puppet lying limp on a low table, its strings slack, a gentle knowing face, a {LAMP}", "e", [
  "같은 곳에 나는, 이런 말도 적었습니다.",
  "너를 흔드는 것들보다 더 낫고 더 신성한 무언가가 네 안에 있다는 것을, 이제는 깨달아라. [12.19]",
  "그것들은 꼭두각시의 줄처럼, 너를 이리 당기고 저리 당긴다고 적었습니다.",
  "오늘 밤 우리는, 그 줄을 하나씩 내려놓겠습니다."]),
 ("a grassy hillside at night under a sky of soft stars, a single old olive tree, warm silver moonlight on the grass" + NOP, "n", [
  "한 가지만 약속해 주십시오.",
  "불을 끄다가 다시 켜지는 방이 있어도, 괜찮습니다.",
  "다시 켜지면, 다시 끄면 됩니다.",
  "집 안의 불은, 몇 번이든 다시 끌 수 있습니다."]),

 # ── 가장 밝은 방 찾기
 ("a dark ancient Roman villa seen from a moonlit garden, one window opening glowing much brighter than the others, cypress trees, stars" + NOL + NOP, "r", [
  "불을 끄러 가기 전에, 먼저 집을 한 번 둘러보겠습니다.",
  "지금 이 순간, 불이 가장 밝게 켜진 방은 어느 방입니까.",
  "할 일입니까, 누군가의 말입니까, 아니면 아직 오지 않은 일입니까.",
  "답을 찾지 않아도 됩니다. 그냥 어느 창이 밝은지, 멀리서 보기만 하십시오."]),
 ("a quiet garden of an ancient Roman villa at night with a stone bench under a laurel tree, moonlight on the gravel path, the house dim in the background" + NOL + NOP, "r", [
  "그 방을 멀리서 보고 있는 사람은, 그 방 안에 있는 사람이 아닙니다.",
  "당신은 지금, 정원의 돌 의자에 앉아 집을 바라보고 있습니다.",
  "방 안의 소란은, 여기까지 들리지 않습니다.",
  "창에 비치는 불빛만, 조용히 흔들립니다."]),
 ("a calm night garden pool reflecting the stars, a few floating petals, a soft silver mist" + NOP, "n", [
  "생각 속에 들어가 있는 것과, 생각을 바라보는 것은 다릅니다.",
  "들어가 있으면 휩쓸리고, 바라보면 조금 떨어져 쉴 수 있습니다.",
  "오늘 밤 우리는, 정원에서 창을 바라보는 사람이 되겠습니다.",
  "그리고 한 방씩 천천히 걸어 들어가, 불만 끄고 나오겠습니다."]),

 # ── 세네카의 목욕탕 위 방 [세네카 『도덕 서한』 56]
 ("an ancient Roman street at dusk beside a public bathhouse with steam rising from a vent in the stone wall, a narrow stone stair leading up to small rented rooms above, soft violet sky" + NOL + NOP, "r", [
  "머릿속 소리에 대해, 나보다 먼저 고민한 사람이 있습니다.",
  "로마의 철학자 세네카는, 한때 공중목욕탕 바로 위층에 살았습니다.",
  "그는 친구에게 보낸 편지에, 아래층의 소리를 하나하나 적었습니다."]),
 ("inside an ancient Roman bathhouse in the evening, a warm pool under stone arches with rising steam, bronze oil flasks and folded towels on a bench, a leather ball on the floor" + NOL + NOP, "r", [
  "무거운 납덩이를 들며 끙끙대는 사람, 안마사가 어깨를 손바닥으로 철썩철썩 치는 소리.",
  "공을 세며 숫자를 외치는 사람, 물속으로 첨벙 뛰어드는 사람.",
  "제 목소리가 듣기 좋아 욕탕에서 노래하는 사람, 과자와 소시지를 파는 장사꾼들의 외침까지."]),
 (f"a simple small upper room of an ancient Roman house at night with a wooden writing table, rolled scrolls and a wax tablet, a {LAMP} on the table, a plain plastered wall" + NOL + NOP, "r", [
  "그런데 세네카는, 그 소란 속에서도 책을 읽을 수 있다고 적었습니다.",
  "바깥이 아무리 시끄러워도, 안에서 소란이 일지 않으면 된다고요.",
  "그리고 이렇게 덧붙였습니다. 마음이 들끓고 있다면, 온 동네가 조용한들 무슨 소용이 있겠느냐."]),
 ("a silent modern Korean apartment living room at night, all lights off except one small warm lamp, a plain round wall clock, a folded blanket on the sofa, moonlight on the floor" + NOP, "m", [
  "우리 방은, 사실 세네카의 방보다 훨씬 조용합니다.",
  "들리는 것은 냉장고 도는 소리, 멀리 지나가는 차 소리 정도입니다.",
  "그런데도 잠이 안 오는 것은, 소리가 방 밖이 아니라 머릿속에서 나기 때문입니다."]),
 ("an ancient Roman mule cart loaded with wooden chests, rolled bedding and clay jars waiting in a quiet cobbled street at early morning, soft peach light" + NOP, "rd", [
  "재미있는 것은, 이 편지의 끝입니다.",
  "세네카는 그렇게 말해 놓고도, 솔직하게 이렇게 적었습니다.",
  "그래도 나는 곧, 이 집을 떠나 이사를 가겠다.",
  "마음을 다스리는 것도 좋지만, 견디기 힘든 소리는 굳이 참지 않아도 된다는 뜻입니다."]),
 ("a still pond at night reflecting the moon and a few stars, lily pads, soft mist at the water's edge" + NOP, "n", [
  "그러니 오늘 밤, 방 밖의 소리는 줄일 수 있는 만큼 줄이십시오.",
  "텔레비전은 끄고, 휴대전화는 뒤집어 멀리 두시면 좋습니다.",
  "그리고 남은 소리, 머릿속의 소리는, 지금부터 방 하나씩 끄러 가겠습니다."]),

 # ── 1. 할 일의 방 [12.18]
 ("a wooden kitchen table in a modern Korean apartment at night with a small blank paper notepad and a pen, folded reading glasses and a cup of barley tea, a warm small lamp" + NOP, "m", [
  "첫째 방은, 할 일의 방입니다.",
  "내일 은행에 가야 하고, 병원 예약을 바꿔야 하고, 아들에게 전화도 해야 합니다.",
  "누워 있으면 이 목록이, 한 줄씩 다시 읽혀 올라옵니다.",
  "잊을까 봐, 머리가 밤새 그 목록을 붙들고 있는 것입니다."]),
 (f"{EMP} sitting on the edge of a bed at night, setting a small wooden wax tablet down on a stool beside the bed with a relieved, unburdened face, a {LAMP} on the stool", "e", [
  "나는 일이 머리를 떠나지 않을 때, 그 일을 이렇게 나누어 보았습니다.",
  "무엇이 그렇게 보이게 하는지 살피고, 그것을 생김새와 재료와 목적과, 그것이 끝나야 할 때로 나누어 보라. [12.18]",
  "그 일은 무엇으로 되어 있고, 무엇을 위한 것이며, 언제 끝날 일인가.",
  "대개의 일은, 내일 아침에 시작해서 한 시간이면 끝날 일이었습니다."]),
 ("a small blank note paper lying on a wooden bedside table next to folded reading glasses, in a dim modern Korean bedroom at night, moonlight" + NOP, "m", [
  "그러니 지금, 그 목록을 머리 밖으로 꺼내 두십시오.",
  "머리맡에 종이가 있다면, 작은 불만 켜고 두세 줄 적어 두어도 좋습니다.",
  "종이가 없다면, 마음속으로 이렇게 말해 보십시오.",
  "은행은 내일 열 시, 병원은 내일 오전, 전화는 점심 먹고."]),
 ("a quiet field at night under soft stars, a narrow dirt path leading to a distant dark farmhouse, silver moonlight" + NOP, "n", [
  "때가 정해진 일은, 그때까지 얌전히 기다려 줍니다.",
  "그 일은 지금 이 방에서, 할 수 있는 일이 아닙니다.",
  "할 수 없는 시간에 붙들고 있으면, 일은 줄지 않고 잠만 줄어듭니다."]),
 (HALL.format("the first doorway now dark and the next doorways still softly glowing from small clay oil lamps inside"), "r", [
  "이제 할 일의 방, 그 불을 끕니다.",
  "등잔의 작은 불꽃을, 손바닥으로 가만히 덮듯이.",
  "방 안의 목록은, 내일 아침 그 자리에 그대로 있을 겁니다.",
  "숨을 한 번, 길게 내쉽니다."]),

 # ── 2. 남의 말의 방 [12.26]
 (f"{W} lying on her side in bed at night, eyes open, a faint frown as she remembers something said to her, soft silver moonlight across the quilt", "m", [
  "둘째 방은, 남의 말의 방입니다.",
  "낮에 며느리가 지나가듯 한 말, 모임에서 누가 던진 농담 한마디.",
  "그때는 웃어넘겼는데, 밤이 되니 그 말이 다시 또렷해집니다.",
  "그 말에 무슨 뜻이 있었을까, 머리가 밤새 풀어 봅니다."]),
 (f"{EMP} lying on his side on a bed in a stone villa bedroom at night, his face turned toward the camera, eyes open and pensive, one hand under his cheek, a {LAMP} burning low", "e", [
  "나는 마음이 어지러울 때 잊어버린 것들을, 줄줄이 적어 둔 적이 있습니다.",
  "무엇 때문에 괴로울 때, 너는 잊은 것이다. 남의 잘못은 너와 상관없다는 것을. [12.26]",
  "그리고 또 잊은 것이다. 모든 것은 생각이라는 것을. [12.26]",
  "그 말은 그 사람의 입에서 나와, 이미 낮에 끝난 말이었습니다."]),
 ("wind moving softly over a dark wheat field at night under a wide starry sky, a faint glow on the horizon" + NOP, "n", [
  "지금 그 말을 다시 듣고 있는 사람은, 나 하나뿐입니다.",
  "그 사람은 벌써, 자기 집에서 코를 골며 자고 있을지도 모릅니다.",
  "그 말이 무슨 뜻이었는지는, 오늘 밤 풀 문제가 아닙니다.",
  "정말 물어볼 일이면, 내일 밝을 때 물어보면 됩니다."]),
 (f"{EMP} lying back on cream wool pillows in a villa bedroom at night with a faint wry smile, eyes half closed, a relaxed face, a {LAMP} on a stool", "e", [
  "같은 대목에서 나는, 마지막으로 이것을 잊지 말라고 적었습니다.",
  "사람은 누구나 지금 이 순간만을 살고, 잃는 것도 이 순간뿐이라는 것을. [12.26]",
  "낮의 그 순간은, 이미 지나갔습니다.",
  "지금 이 순간에는 그 말이 없고, 이불과 숨만 있습니다."]),
 (HALL.format("the first two doorways now dark and the doorways further along still softly glowing from small clay oil lamps inside"), "r", [
  "이제 남의 말의 방, 그 불을 끕니다.",
  "그 말은 그 사람에게 돌려주고, 나는 이 방을 나옵니다.",
  "숨을 한 번, 길게 내쉽니다."]),

 # ── 3. 걱정의 방 [8.40] [7.16]
 ("a low table in a modern Korean living room at night with a plain sealed white envelope, a pair of reading glasses and a cup of cold tea, a small warm lamp" + NOP, "m", [
  "셋째 방은, 걱정의 방입니다.",
  "다음 주 건강검진 결과, 혼자 사는 딸의 늦은 귀가, 요즘 부쩍 기운이 없는 남편.",
  "이 방의 불은, 유난히 밝고 오래 켜져 있습니다.",
  "걱정은, 밤이 되면 실제보다 두세 배쯤 커지기 때문입니다."]),
 (f"{EMP} sitting up in bed at night with the fingertips of one hand pressed to his brow, a worried, heavy face, a {LAMP} on a stool casting warm light", "e", [
  "나도 이 방 앞에서, 가장 오래 서성였습니다.",
  "그리고 이렇게 적었습니다.",
  "괴로움을 주는 것처럼 보이는 일에 대해 네 생각을 거두어라. 그러면 너는 온전히 안전한 곳에 서 있다. [8.40]",
  "그 일이 사라진다는 말이 아니라, 그 일에 덧붙인 내 생각을 거두라는 말이었습니다."]),
 ("a calm sea at night under a high moon, a silver path of light on the water, gentle small waves" + NOP, "n", [
  "검사 결과는, 다음 주에 나옵니다.",
  "오늘 밤 내가 아무리 걱정해도, 그 종이에 적힐 글자는 한 자도 바뀌지 않습니다.",
  "걱정이 바꾸는 것은 결과가 아니라, 오늘 밤의 잠뿐입니다.",
  "그러니 결과는, 다음 주에게 맡겨 두십시오."]),
 (f"{EMP} standing at a bare stone window opening at night looking out at the stars with a steady, quiet face, his hands resting on the stone sill, soft moonlight on his face", "e", [
  "나는 또 이렇게도 적었습니다.",
  "다스리는 마음은 스스로를 어지럽히지 않는다. 스스로 겁먹지 않고, 스스로 괴로워하지 않는다. [7.16]",
  "몸이 아프면 아프다고 말하게 두되, 마음까지 그 판단을 따라갈 필요는 없다고요.",
  "겁은 대개, 내 마음이 나에게 거는 것이었습니다."]),
 ("an empty modern Korean bedroom at night, the door slightly open to a dark hallway, a soft quilt on the bed, silver moonlight on the floor" + NOP, "m", [
  "딸은 곧 들어올 것이고, 남편은 옆에서 고른 숨을 쉬고 있습니다.",
  "지금 이 시간, 실제로 일어나고 있는 나쁜 일은 없습니다.",
  "걱정의 방에 있는 것은, 아직 오지 않은 장면들뿐입니다."]),
 (HALL.format("three doorways on the left now dark and the doorways further along still softly glowing from small clay oil lamps inside"), "r", [
  "이제 걱정의 방, 그 불을 끕니다.",
  "끄기 전에, 방 안의 장면들에게 한마디만 하십시오. 내일 보자.",
  "그리고 등잔을 덮고, 문을 조용히 닫습니다.",
  "숨을 한 번, 길게 내쉽니다."]),

 # ── 4. 쉬면 안 될 것 같은 방 [세네카 『마음의 평정에 대하여』 17]
 (f"{M} sitting stiffly on a sofa at home in the afternoon with the TV off, rubbing his hands together, a restless face as if looking for something to do, warm daylight from a balcony window", "md", [
  "넷째 방은, 조금 이상한 방입니다.",
  "쉬면 안 될 것 같은 마음의 방입니다.",
  "평생 일만 하다가 일을 내려놓은 분들은, 가만히 있으면 죄를 짓는 것 같다고 하십니다.",
  "그래서 쉬는 날에도, 머리는 할 일을 찾아 헤맵니다."]),
 ("a sunny ancient Greek courtyard in the afternoon with a few small wooden toys, a hoop and knucklebones left on the worn stone steps, an olive tree, warm light" + NOP, "rd", [
  "세네카는 친구 세레누스에게 쓴 글에, 이런 이야기를 남겼습니다.",
  "아테네의 소크라테스는, 어린아이들과 어울려 노는 것을 부끄러워하지 않았다고요.",
  "카토는 나랏일에 지친 마음을 포도주 한 잔으로 풀었고, 스키피오는 장군의 몸으로 춤을 추었다고 적었습니다."]),
 ("a resting fallow field beside a freshly harvested field in golden evening light, an old olive tree at the edge, soft hills behind" + NOP, "nd", [
  "그리고 세네카는, 이렇게 덧붙였습니다.",
  "마음에는 쉼을 주어야 한다. 쉬고 난 마음은, 더 낫고 더 날카롭게 일어선다고요.",
  "기름진 밭도 쉬지 않고 거두기만 하면, 곧 지쳐 버린다고 적었습니다.",
  "쉬는 것은 게으름이 아니라, 밭을 묵혀 두는 농부의 지혜였습니다."]),
 (f"{EMP} reclining on a cushioned couch in a villa garden at dusk, eyes closed, a peaceful resting face, a clay cup of water on a small stone table beside him", "e", [
  "나도 황제의 일을 하면서, 쉬는 법을 배우는 데 오래 걸렸습니다.",
  "오늘 당신은 충분히 일했습니다. 지난 몇십 년 동안, 이미 넘치게 일했습니다.",
  "지금 이 시간은, 묵혀 두는 밭의 시간입니다.",
  "쉬는 것이, 지금 당신이 할 일입니다."]),
 (HALL.format("four doorways on the left now dark and the doorways further along still softly glowing from small clay oil lamps inside"), "r", [
  "이제 쉬면 안 될 것 같은 방, 그 불을 끕니다.",
  "오늘 밤은, 아무것도 하지 않아도 되는 밤입니다.",
  "숨을 한 번, 길게 내쉽니다."]),

 # ── 5. 지난 일의 방 [12.25]
 ("an old photo album lying open on a wooden table in a modern Korean living room at night, the faded photographs blurred and unreadable, a small warm lamp" + NOP, "m", [
  "다섯째 방은, 지난 일의 방입니다.",
  "삼십 년 전에 그 집을 팔지 말았어야 했는데, 그때 그 사람 말을 듣지 말았어야 했는데.",
  "이 방에는, 오래된 장면들이 벽마다 빼곡히 걸려 있습니다.",
  "불을 켜면, 그 장면들이 하나씩 다시 살아납니다."]),
 (f"{EMP} standing before a faded painted fresco on a villa wall at night, holding a {LAMP} close to it, looking at it with a wistful, remembering face", "e", [
  "나는 이 방 앞에서, 아주 짧은 말 하나를 적었습니다.",
  "생각을 버려라. 그러면 너는 구원받는다. 그것을 버리지 못하게 누가 너를 막느냐. [12.25]",
  "삼십 년 전의 그 일은, 이미 그때 끝났습니다.",
  "지금 나를 괴롭히는 것은 그 일이 아니라, 그 일에 대해 오늘 밤 내가 다시 내리는 판단입니다."]),
 ("a narrow moonlit path through a quiet pine forest at night, soft silver light between the trunks" + NOP, "n", [
  "그 판단을 내려놓지 못하게, 막는 사람은 아무도 없습니다.",
  "그때 그 사람도, 지금은 나를 붙잡고 있지 않습니다.",
  "붙잡고 있는 손은, 내 손 하나뿐입니다.",
  "그 손을, 이불 위에 가만히 펴 보십시오."]),
 ("close-up of an older person's open relaxed hand resting palm up on a soft cream quilt at night, gentle silver moonlight, nothing in the hand", "m", [
  "손바닥이 위를 보게, 손가락에 힘을 빼고.",
  "쥐고 있던 것을, 하나씩 놓아 준다고 생각해 보십시오.",
  "그 집도, 그 말도, 그때의 나도.",
  "그때의 나는, 그때 가진 것으로 할 수 있는 만큼 했습니다."]),
 (HALL.format("five doorways on the left now dark and only a few doorways further along still softly glowing from small clay oil lamps inside"), "r", [
  "이제 지난 일의 방, 그 불을 끕니다.",
  "벽에 걸려 있던 장면들이, 어둠 속에서 조용히 잠듭니다.",
  "숨을 한 번, 길게 내쉽니다."]),

 # ── 플리니우스가 적은 스푸린나의 하루 [『서한집』 3.1]
 ("an ancient Roman country villa garden in soft early morning light, a gravel walking path between tall cypress trees and low box hedges, dew on the grass" + NOP, "rd", [
  "여기서 잠시, 한 노인의 하루를 보겠습니다.",
  "로마의 작가 플리니우스는, 일흔일곱을 넘긴 스푸린나라는 어른의 하루를 편지에 적었습니다.",
  "그 어른을 보면서, 자기도 나이 들면 꼭 저렇게 살고 싶다고 했습니다."]),
 ("an ancient Roman bedroom in early morning light, a low bed with a rumpled cream wool blanket, leather sandals on the stone floor, an open wooden shutter" + NOP, "rd", [
  "스푸린나는 아침이면, 침상에서 조금 더 머물렀습니다.",
  "그리고 일어나 신을 신고, 삼 마일쯤 걸었습니다.",
  "걸으면서 벗과 이야기를 나누고, 벗이 없으면 누군가 책을 읽어 주게 했습니다."]),
 ("a sunny ancient Roman villa courtyard in warm afternoon light beside a small bathhouse, a stone bench, a leather ball resting on the ground, potted laurel" + NOP, "rd", [
  "오후에는 목욕을 하고, 햇볕 아래를 거닐고, 공놀이로 몸을 풀었습니다.",
  "저녁은 깔끔하지만 소박하게, 그리고 느긋하게 먹었습니다.",
  "플리니우스는, 그 나이에도 그의 눈과 귀가 밝고 몸이 가볍다고 적었습니다."]),
 (f"{M} walking slowly on a riverside path at golden dusk, hands clasped behind his back, a calm, content face", "md", [
  "스푸린나의 하루에는, 걷는 때와 쉬는 때와 먹는 때가 제자리에 있었습니다.",
  "그래서 밤이 되면, 머리가 따로 할 일을 찾지 않았을 겁니다.",
  "낮에 조금 걷고, 낮에 조금 이야기하고, 낮에 햇볕을 쬐면.",
  "밤에 머리가, 조금 더 쉽게 불을 끕니다."]),
 ("a path between tall trees at night under moonlight, soft earth and fallen needles, a gentle breeze" + NOP, "n", [
  "내일은 한 번, 낮에 삼십 분만 걸어 보십시오.",
  "오늘 밤은 그저, 그 길을 떠올리기만 하면 됩니다.",
  "나무 사이로 난 길, 발밑의 부드러운 흙, 얼굴에 닿는 바람.",
  "그 길을 천천히 걷는다고 생각하며, 숨을 내쉽니다."]),

 # ── 6. 화면의 방 [12.10]
 ("a modern Korean living room at night with a switched-off dark TV and a smartphone lying face down on a sofa cushion, a small warm lamp, a folded newspaper with no readable text" + NOP, "m", [
  "여섯째 방은, 화면의 방입니다.",
  "자기 전에 본 뉴스, 손바닥 위 작은 화면으로 넘겨 본 남의 소식들.",
  "불을 끄고 누워도, 그 빛이 눈 안쪽에 한참 남아 있습니다.",
  "세상 일이, 내 일처럼 머릿속에서 계속 돌아갑니다."]),
 (f"{EMP} sitting at a wooden table at night slowly lowering an unrolled scroll of dispatches, a tired but settling face, other sealed scrolls piled beside him, a {LAMP}", "e", [
  "나에게도 매일 밤, 온 나라의 소식이 두루마리로 올라왔습니다.",
  "나는 그 소식들 앞에서, 나에게 이렇게 일렀습니다.",
  "그것이 그 자체로 무엇인지 보라. 재료와 생김새와 목적으로 나누어서. [12.10]",
  "나누어 보면, 대개는 먼 곳의 일과, 그 일을 전하는 사람의 목소리였습니다."]),
 ("a starry night sky over far distant dark mountains, a faint glow on the horizon, a quiet valley below" + NOP, "n", [
  "그 소식은 먼 곳에서 일어난 일이고, 나는 지금 이 이불 속에 있습니다.",
  "오늘 밤 내가 그 일을 생각한다고, 그곳의 일이 달라지지는 않습니다.",
  "화면의 빛은, 꺼진 뒤에도 잠시 남았다가 곧 사라집니다.",
  "그 빛이 사라지는 것을, 눈을 감고 기다려 보십시오."]),
 (HALL.format("six doorways on the left now dark and only a few doorways further along still softly glowing from small clay oil lamps inside"), "r", [
  "이제 화면의 방, 그 불을 끕니다.",
  "세상은 내일 아침에도, 거기 그대로 있을 겁니다.",
  "숨을 한 번, 길게 내쉽니다."]),

 # ── 7. 계산의 방 [12.32]
 ("a wooden kitchen table at night with a closed plain household account notebook, a pencil and a simple calculator beside a cup of tea, a warm small lamp, no money" + NOP, "m", [
  "일곱째 방은, 계산의 방입니다.",
  "다음 달 관리비, 병원비, 손주 입학 선물, 아직 남은 대출.",
  "누워서 손가락으로 셈을 하다 보면, 숫자가 자꾸 어긋나 다시 처음부터입니다.",
  "밤의 셈은, 이상하게 늘 모자라게 나옵니다."]),
 (f"{EMP} standing on a dark hillside at night looking up at a vast sky full of stars, his red cloak moving in a soft wind, a humbled, quieted face, moonlight on his face", "e", [
  "나는 밤에 셈이 멈추지 않을 때, 하늘을 올려다보았습니다.",
  "끝없고 헤아릴 수 없는 시간 가운데, 사람 하나에게 주어진 몫은 얼마나 작은가. [12.32]",
  "온 땅 가운데, 네가 기어 다니는 흙덩이는 얼마나 작은가. [12.32]",
  "그러니 아무것도 크다고 여기지 말라. 네 본성이 이끄는 대로 하고, 온 자연이 가져오는 것을 견디는 일 말고는. [12.32]"]),
 ("a sky full of soft stars above a sleeping valley with a winding silver river, a faint warm glow at the horizon" + NOP, "n", [
  "이 말은, 돈이 중요하지 않다는 말이 아닙니다.",
  "다만 그 셈이, 지금 이 밤에 할 만큼 큰일은 아니라는 말입니다.",
  "셈은 내일 낮에, 종이와 연필을 놓고 한 번만 하면 됩니다.",
  "밤에 열 번 하는 셈보다, 낮에 한 번 하는 셈이 더 정확합니다."]),
 (HALL.format("seven doorways on the left now dark and only three doorways further along still softly glowing from small clay oil lamps inside"), "r", [
  "이제 계산의 방, 그 불을 끕니다.",
  "숫자들은, 내일 낮의 책상 위로 옮겨 둡니다.",
  "숨을 한 번, 길게 내쉽니다."]),

 # ── 8. 기대의 방 [12.13]
 ("a modern Korean living room at night, a phone lying silent and dark on a side table beside a small framed photo turned away, a cup of tea, a warm small lamp" + NOP, "m", [
  "여덟째 방은, 기대의 방입니다.",
  "주말에 온다던 아이들이 바쁘다고 못 온다 하고, 기다린 안부 전화는 오지 않았습니다.",
  "서운하다는 말은 못 하고, 괜찮다고만 했습니다.",
  "그 괜찮다는 말이, 밤이 되면 가슴 어딘가에서 욱신거립니다."]),
 (f"{EMP} sitting alone at a long wooden table after a feast at night, the other couches empty, looking at an untouched cup with a quiet, accepting half smile, a {LAMP}", "e", [
  "나는 이런 짧은 말을, 나에게 일러 둔 적이 있습니다.",
  "삶에서 일어나는 일에 놀라는 사람은, 얼마나 우스우며 얼마나 이 세상에 낯선 사람인가. [12.13]",
  "바쁜 자식이 오지 못하는 것은, 세상에서 가장 흔한 일 가운데 하나입니다.",
  "흔한 일에 놀라지 않으면, 서운함도 조금은 작아집니다."]),
 ("a quiet country road at night under a full moon, a single tree beside the road, soft silver fields" + NOP, "n", [
  "아이들이 오지 않은 것은, 나를 잊어서가 아니라 제 삶이 바빠서일 겁니다.",
  "나도 그 나이에, 그렇게 바빴습니다.",
  "기대는 내려놓고, 안부는 내가 먼저 한 줄 보내면 됩니다.",
  "내일 아침, 잘 지내니, 그 한 줄이면 충분합니다."]),
 (HALL.format("eight doorways on the left now dark and only two doorways further along still softly glowing from small clay oil lamps inside"), "r", [
  "이제 기대의 방, 그 불을 끕니다.",
  "서운함은 문 안에 두고, 고마운 얼굴들만 데리고 나옵니다.",
  "숨을 한 번, 길게 내쉽니다."]),

 # ── 9. 몸의 방 [5.4]
 ("a bed in a modern Korean bedroom at night seen from the foot, a soft quilt over the shape of the bed, a pillow, gentle silver moonlight, a folded cardigan on a chair" + NOP, "m", [
  "아홉째 방은, 몸의 방입니다.",
  "누우면 비로소, 무릎이 시큰하고 허리가 뻐근한 것이 느껴집니다.",
  "머리는 그 아픔을 하나씩 세며, 어디가 또 고장 났나 살핍니다.",
  "이 방에서는, 불을 끄기 전에 몸에게 먼저 인사를 합니다."]),
 ("a soft meadow at night with tall silver grass swaying gently under moonlight, a low mist near the ground" + NOP, "n", [
  "발끝부터 시작하겠습니다.",
  "발가락에 힘을 살짝 주었다가, 천천히 풀어 주십시오.",
  "종아리와 무릎과 허벅지의 힘도, 이불 속으로 스르르 빠져나갑니다.",
  "오늘 하루, 이 다리가 나를 데리고 다녔습니다."]),
 ("a calm lake at night with a thin veil of mist drifting over the water, the moon reflected softly" + NOP, "n", [
  "이제 배와 가슴입니다. 숨을 따라 오르내리는 것을 느껴 보십시오.",
  "어깨는 귀에서 멀어지도록, 아래로 툭 떨어뜨립니다.",
  "턱에 힘을 빼고, 입술이 살짝 떨어지게 둡니다.",
  "이마와 눈가의 힘도, 베개 쪽으로 흘러내립니다."]),
 (f"{EMP} lying on his back on a low bed under a thick wool blanket in a leather tent at night, arms resting loosely at his sides, eyes closed, a deeply relaxed face, a {LAMP}", "e", [
  "나는 이 몸에 대해, 이렇게 적은 적이 있습니다.",
  "나는 자연을 따라 일어나는 일들을 지나간다. 마침내 쓰러져 쉴 때까지. [5.4]",
  "날마다 숨을 들이쉬던 그 공기 속으로 숨을 내쉬고, 나를 먹이고 걷게 한 그 땅 위에 눕는다고. [5.4]",
  "그 땅은 내가 밟고 다니며 마구 부려도, 늘 나를 받쳐 주었다고 적었습니다."]),
 ("the soft dark earth of a quiet meadow at night seen close to the ground, small wildflowers and grass blades lit by moonlight" + NOP, "n", [
  "지금 당신을 받치고 있는 것은, 이 잠자리와 그 아래의 땅입니다.",
  "몸의 무게를, 전부 맡겨 보십시오.",
  "받쳐 주는 것이 있으니, 붙들고 있지 않아도 됩니다.",
  "아픈 곳은 아프다고 말하게 두고, 마음은 따라가지 않습니다."]),
 (HALL.format("nine doorways on the left now dark and only one doorway at the far end still softly glowing from small clay oil lamps inside"), "r", [
  "이제 몸의 방, 그 불을 끕니다.",
  "수고한 몸에게, 오늘도 고마웠다고 말해 주십시오.",
  "숨을 한 번, 길게 내쉽니다."]),

 # ── 10. 나를 탓하는 방 [12.12]
 (f"{M} lying in bed at night with one forearm resting over his eyes, a regretful, self-reproaching face, silver moonlight over the quilt", "m", [
  "열째 방은, 나를 탓하는 방입니다.",
  "오늘 왜 그렇게 말했을까, 왜 또 깜빡했을까, 나는 왜 이 모양일까.",
  "이 방의 목소리는, 남의 목소리보다 더 날카롭습니다.",
  "내가 나에게 하는 말이기 때문입니다."]),
 (f"{EMP} sitting on the edge of a bed at night with his head bowed, then lifting his face with a gentle, forgiving expression, his hands open on his knees, a {LAMP}", "e", [
  "나는 탓하는 마음에 대해, 이렇게 적었습니다.",
  "자연을 따라 일어나는 일로는, 신들을 탓하지 말라. 사람들도 탓하지 말라. 그들은 일부러 잘못하지 않는다. [12.12]",
  "그러니 아무도 탓하지 말아야 한다. [12.12]",
  "아무도, 라는 말 속에는 나 자신도 들어 있습니다."]),
 ("a still lake at night with the moon reflected perfectly, soft reeds, gentle silver light" + NOP, "n", [
  "오늘의 실수는, 알면서 일부러 한 것이 아니었습니다.",
  "내일 고칠 것이 있다면, 한 줄로만 남겨 두십시오. 다음에는 조금 천천히 말하자.",
  "나머지 꾸지람은, 오늘 밤 할 일이 아닙니다.",
  "꾸짖는 목소리가 또 들리면, 아무도 탓하지 않는다, 하고 속으로 말해 보십시오."]),
 (HALL.format("ten doorways on the left now dark and a single last doorway at the far end still softly glowing from small clay oil lamps inside"), "r", [
  "이제 나를 탓하는 방, 그 불을 끕니다.",
  "그 방에 웅크리고 앉아 있던 나를, 손잡고 데리고 나옵니다.",
  "숨을 한 번, 길게 내쉽니다."]),

 # ── 11. 내일의 방 [12.24]
 (f"{W} lying in bed at night with her eyes open looking toward a dark window, a slightly anxious, anticipating face, a plain wall calendar with no readable writing in soft shadow", "m", [
  "열한째 방은, 내일의 방입니다.",
  "내일 비가 오면 어떡하지, 내일 그 사람을 만나면 무슨 말을 하지.",
  "이 방은 아직 오지 않은 날을, 미리 살아 보는 방입니다.",
  "미리 사는 내일은, 늘 실제 내일보다 힘듭니다."]),
 (f"{EMP} standing on a high rocky hilltop at night looking down over a wide valley with a small sleeping town far below, a calm, wide-seeing face, moonlight on his face and cloak", "e", [
  "나는 마음을 가다듬는 세 가지 원칙 가운데, 이런 것을 적었습니다.",
  "네가 갑자기 땅 위로 들어 올려져, 사람의 일들을 내려다본다고 생각해 보라. [12.24]",
  "그 일들이 얼마나 가지가지인지, 둘레에 얼마나 많은 것들이 사는지 한눈에 보라고 적었습니다.",
  "그렇게 보면, 내일의 일들은 훨씬 작아 보입니다."]),
 ("a view from high above a valley at night, a small village far below with a few tiny warm window lights going out one by one, soft silver clouds drifting below" + NOP, "n", [
  "지금 천천히, 이 방에서 떠올라 본다고 생각해 보십시오.",
  "지붕 위로, 동네 위로, 구름 가까이까지.",
  "아래에는 수많은 집들이, 작은 불빛을 하나씩 끄며 잠들고 있습니다.",
  "그 가운데 하나가, 당신이 누운 집입니다."]),
 ("soft moonlit clouds seen from above, a deep calm night sky with stars, a faint glow at the edge of the world" + NOP, "n", [
  "그 높이에서 보면, 내일의 일은 저 작은 불빛 하나만 합니다.",
  "내일은 내일 아침에, 해와 함께 천천히 옵니다.",
  "오늘 밤은, 내일을 미리 살지 않아도 됩니다.",
  "이제 천천히, 다시 이 이불 속으로 내려옵니다."]),
 (HALL.format("every doorway now dark, the whole corridor quiet and lit only by soft moonlight"), "r", [
  "이제 내일의 방, 마지막 그 불을 끕니다.",
  "그 방의 문에는, 내일 아침에 열겠습니다, 하고 적어 둡니다.",
  "이제 숨을 한 번 더, 아주 길게 내쉽니다."]),

 # ── 잎 [10.34]
 ("autumn leaves drifting slowly down from a great old tree onto a quiet path under moonlight, a soft breeze" + NOP, "n", [
  "불을 거의 다 껐습니다.",
  "남은 시간에는, 짧은 말 몇 개만 곁에 두겠습니다.",
  "참된 원칙이 스며든 사람에게는, 아주 짧은 말 하나로도 슬픔과 두려움을 내려놓기에 충분하다. [10.34]",
  "나는 그렇게 적고, 옛 시인의 한 구절을 옮겨 적었습니다."]),
 ("fallen leaves floating on a dark still pond at night, the moon reflected among them, a soft mist" + NOP, "n", [
  "바람이 잎을 땅에 흩날린다. 사람의 무리도 그와 같다. [10.34]",
  "나를 칭찬하던 사람들도, 뒤에서 수군대던 사람들도, 다 잎이라고 적었습니다.",
  "잎은 봄에 돋고, 바람이 떨구고, 숲은 그 자리에 다른 잎을 냅니다.",
  "오늘 나를 흔들던 말들도, 한 철의 잎이었습니다."]),
 (f"{EMP} standing under a great old tree at night as a few leaves drift down around him, his eyes half closed, a calm, accepting face, soft moonlight through the branches", "e", [
  "잎이 떨어지는 것을, 나무는 붙잡지 않습니다.",
  "오늘 밤 당신도, 떨어지는 생각들을 붙잡지 마십시오.",
  "한 잎, 또 한 잎, 바람에 맡겨 두십시오.",
  "숨을 내쉴 때마다, 잎이 하나씩 내려앉습니다."]),

 # ── 하나의 빛 [12.30] [12.33]
 ("a large ancient Roman villa atrium at night with every doorway dark, moonlight pouring down through the square roof opening onto a still rain pool, soft silver light" + NOL + NOP, "r", [
  "이제 집 안의 방들이, 모두 어두워졌습니다.",
  "할 일의 방, 남의 말의 방, 걱정의 방, 쉬면 안 될 것 같은 방, 지난 일의 방.",
  "화면의 방, 계산의 방, 기대의 방, 몸의 방, 나를 탓하는 방, 내일의 방.",
  "열한 개의 방이, 조용히 잠들었습니다."]),
 (f"{EMP} standing in a dark villa atrium at night, looking up with a serene, wondering face as soft moonlight falls through the roof opening onto him", "e", [
  "그런데 불을 다 끄고 나면, 보이는 빛이 하나 있습니다.",
  "나는 이렇게 적었습니다.",
  "해의 빛은 하나다. 벽과 산과 수많은 것들에 가로막혀 나뉘어 보여도. [12.30]",
  "등잔을 다 끄고 나서야, 지붕 사이로 들어오는 달빛이 보였습니다."]),
 ("soft moonlight falling across a quiet stone floor and a wool blanket in a dark ancient Roman bedroom, everything still" + NOL + NOP, "r", [
  "방마다 따로 켜져 있던 불은, 꺼졌습니다.",
  "남은 것은, 모든 방을 고루 비추는 하나의 고요한 빛입니다.",
  "그 빛은, 켜려고 애쓰지 않아도 거기 있습니다.",
  "당신이 할 일은, 그 빛 아래 가만히 누워 있는 것뿐입니다."]),
 (f"{EMP} lying in bed at night bathed in soft silver moonlight from an open window, eyes closed, a deeply peaceful face, a thick wool blanket", "e", [
  "나는 또, 이렇게 물었습니다.",
  "다스리는 마음은, 자기 자신을 어떻게 쓰고 있는가. 모든 것이 거기 달려 있다. [12.33]",
  "그 밖의 모든 것은, 생명 없는 재와 연기일 뿐이라고 적었습니다.",
  "오늘 밤 마음이 할 일은, 다만 쉬는 것입니다."]),

 # ── 빛 아래 눕기
 ("a full moon rising slowly over a dark line of hills at night, a silver glow spreading across the sky, quiet fields below" + NOP, "n", [
  "달은 애써 빛나려 하지 않습니다.",
  "그저 떠 있고, 그 빛이 지붕과 들판과 창가에 고루 내려앉습니다.",
  "어느 지붕은 더 비추고, 어느 지붕은 덜 비추는 일이 없습니다.",
  "오늘 밤 당신의 지붕 위에도, 같은 빛이 내려앉아 있습니다."]),
 ("moonlight resting on the wool blanket of an empty low bed in a dark ancient Roman bedroom, an open window opening with no pane, a few stars outside" + NOL + NOP, "r", [
  "그 빛 아래에서, 생각은 더 이상 방을 찾아다니지 않아도 됩니다.",
  "모든 방이 같은 빛으로 고요해졌으니까요.",
  "이제 할 일은 하나, 이 빛 속에 가만히 있는 것입니다.",
  "숨을 들이쉬고, 빛 속으로 길게 내쉽니다."]),

 # ── 좋은 일을 잇기 [12.29]
 ("a calm river at night winding through soft meadows, a silver path of moonlight on the water" + NOP, "n", [
  "하나만 더, 곁에 두겠습니다.",
  "좋은 일 하나에 좋은 일 하나를 이어, 그 사이에 작은 틈도 남기지 않는 것 말고, 무엇이 남겠느냐. [12.29]",
  "오늘 하루에도, 좋은 일이 몇 개쯤 있었을 겁니다.",
  "따뜻한 밥 한 끼, 누군가의 안부 한마디, 창으로 들어온 오후의 햇볕."]),
 ("a sky full of soft stars over a quiet sea, tiny points of light like a string of beads, a faint glow at the horizon" + NOP, "n", [
  "그 좋은 일들을, 구슬처럼 하나씩 꿰어 보십시오.",
  "밥 한 끼, 안부 한마디, 햇볕 한 줌.",
  "그 사이에 걱정이 끼어들 틈이 없도록, 천천히.",
  "그리고 그 구슬 줄을, 가슴 위에 가만히 얹어 두십시오."]),

 # ── 숨 세기
 ("a still pond at night with a single water lily, the moon reflected, soft mist, everything quiet" + NOP, "n", [
  "이제 숨을 세어 보겠습니다.",
  "들이쉬고, 내쉬면서 하나.",
  "들이쉬고, 내쉬면서 둘.",
  "열까지 세고 나면, 다시 하나부터 시작합니다."]),
 ("a gentle hillside at night with a few sheep resting in silver grass under the moon, a low stone wall" + NOP, "n", [
  "세다가 숫자를 잊어도, 괜찮습니다.",
  "잊은 줄 알았을 때, 다시 하나부터 세면 됩니다.",
  "숫자를 잊었다는 것은, 잠이 가까이 왔다는 뜻일 수도 있습니다.",
  "들이쉬고, 내쉬면서 셋. 들이쉬고, 내쉬면서 넷."]),
 (f"a dark quiet ancient Roman villa corridor at night with all doorways dark, and one doorway where a {LAMP} has just been covered, a thin wisp of smoke rising, moonlight" + NOL + NOP, "r", [
  "혹시 어느 방에 불이 다시 켜졌다면, 그 방 앞으로 가 봅니다.",
  "아, 할 일의 방이구나. 아, 걱정의 방이구나.",
  "이름을 불러 주고, 등잔을 가만히 덮습니다.",
  "그리고 다시, 숨으로 돌아옵니다."]),

 # ── 몸 전체를 한 번 더 · 밤비
 ("soft rain falling at night on the clay roof tiles of a quiet ancient Roman house, water dripping from the eaves into a stone basin, moonlight through thin clouds" + NOL + NOP, "r", [
  "이제 몸 전체를, 한 번 더 천천히 살펴보겠습니다.",
  "머리끝에서부터, 따뜻한 물이 천천히 흘러내린다고 생각해 보십시오.",
  "이마를 지나, 눈꺼풀을 지나, 뺨과 턱을 지나 목으로.",
  "물이 지나간 자리마다, 힘이 조금씩 풀립니다."]),
 ("gentle night rain over a dark garden, raindrops on broad leaves, a small stone path shining wet under soft moonlight" + NOP, "n", [
  "어깨를 지나, 두 팔을 따라, 손끝까지.",
  "가슴과 배를 지나, 허리와 엉덩이를 지나.",
  "두 다리를 따라 흘러내려, 발끝에서 이불 밖으로 빠져나갑니다.",
  "몸 안에 남아 있던 낮의 힘이, 그 물과 함께 다 흘러갔습니다."]),
 ("rain softly falling on a calm lake at night, tiny rings spreading on the water, reeds, a faint moon glow behind clouds" + NOP, "n", [
  "빗소리를 떠올려 보셔도 좋습니다.",
  "지붕을 두드리는 작은 소리, 처마 끝에서 떨어지는 물방울.",
  "비는 서두르지 않고, 밤새 제 박자로 내립니다.",
  "당신의 숨도, 그 박자에 맞추어 천천히 갑니다."]),
 ("the rain stopping at night over a quiet valley, clouds parting to show a few stars, wet fields shining softly in moonlight" + NOP, "n", [
  "들이쉬고, 잠시 멈추고, 길게 내쉽니다.",
  "내쉰 뒤에 오는 작은 고요를, 가만히 느껴 보십시오.",
  "그 고요가, 숨마다 조금씩 길어집니다.",
  "그 고요 속에, 잠이 조용히 들어와 앉습니다."]),

 # ── 맺음 — 다시 짚고 잠으로
 (f"{EMP} reaching out to lower the flame of a {LAMP} on a stool beside his camp bed inside a leather tent at night, a sleepy, contented face", "e", [
  "나는 막사의 등불을, 더 낮춥니다.",
  "오늘 밤 꺼 둔 방들을, 한 번 더 천천히 지나가 봅니다.",
  "할 일은 종이 위에, 남의 말은 그 사람에게, 걱정은 다음 주에게 맡겼습니다."]),
 ("a slow river under starlight, soft mist on the water, a gentle moon glow" + NOP, "n", [
  "쉬는 것은, 묵혀 두는 밭의 일로 받아들였습니다.",
  "지난 일은, 펴 둔 손바닥 위에서 놓아 주었습니다.",
  "화면의 빛은, 눈꺼풀 안에서 사라졌습니다."]),
 ("a sky full of soft stars above a quiet valley, a faint warm glow at the horizon" + NOP, "n", [
  "셈은 내일 낮의 책상으로, 기대는 먼저 보낼 안부 한 줄로 바꾸었습니다.",
  "몸은 땅의 품에 맡겼고, 나를 탓하는 목소리에게는 아무도 탓하지 않는다고 말했습니다.",
  "그리고 내일은, 내일 아침에 열기로 했습니다."]),
 ("an ancient Roman villa atrium at night, all doorways dark, soft moonlight on a still rain pool and on the stone floor" + NOL + NOP, "r", [
  "이제 남은 것은, 달빛 하나와 숨 하나입니다.",
  "다 하지 못하고 잠이 들어도, 괜찮습니다.",
  "꺼 둔 방들은, 내일 아침까지 조용히 기다려 줍니다."]),
 ("a still lake at night with the moon reflected perfectly, soft reeds, gentle silver light" + NOP, "n", [
  "오늘 하루, 그 많은 방을 혼자 지키느라 애쓴 머리가 있습니다.",
  "그 머리에게, 이제 그만 쉬어도 된다고 말해 주십시오.",
  "오늘은 여기까지면, 충분합니다.",
  "이제 집 전체가, 잠들 시간입니다."]),
 ("soft clouds glowing faintly under the moon over a sleeping valley, a quiet silver light" + NOP, "n", [
  "내 목소리는, 이제 점점 작아질 겁니다.",
  "듣다가 잠이 들어도, 아무것도 놓치지 않습니다.",
  "들이쉬고, 내쉬면서 하나.",
  "들이쉬고, 내쉬면서 둘."]),
 ("a starry night sky over a calm sea, a soft glow along the horizon, gentle moonlight on the water, everything still" + NOP, "n", [
  "집 안의 불은, 다 꺼졌습니다.",
  "창밖의 빛은 하나, 고요하게 제자리에 있습니다.",
  "그 빛 아래에서, 편히 주무십시오."]),
]

# 썸네일 3장 — 모두 황제(그 편 상황 속). 머리말·꼬리말은 scripts/side/gen/EDL261213-thv.json 과 같고 가운데 상황 문장만 바꾼다.
# 12/18 교훈: 어두운 주황(불·등잔)은 lf14_t1·lf15_t1 과 thumbs 검사에서 걸림 → 은청 달빛·푸른 황혼·라벤더·흰빛으로 처음부터 갈라 만든다.
THV_TAIL = (" Ancient Roman setting only: stone, wood, clay, bronze, wool. No modern objects, no modern furniture, no glass. Photorealistic cinematic film still, shallow depth of field. "
            "Composition for a horizontal 16:9 frame: the man is on the right side, his head and shoulders large, his face filling the right 40 percent of the frame with eyes in the upper third; "
            "the left 55 percent of the frame is a soft out-of-focus darker background with no objects and no people. Rich warm colours, crisp sharp detail on the skin and eyes, strong readable emotion on his face. No text, no letters, no logos.")
THV_TAIL_BRIGHT = THV_TAIL.replace("soft out-of-focus darker background", "soft out-of-focus bright sunlit background")
TM_TAIL = (" Photorealistic cinematic portrait photo, present-day Korea. Composition for a horizontal 16:9 frame: the person is on the right side, head and shoulders large, "
           "the face filling the right 40 percent of the frame with eyes in the upper third; the left 55 percent of the frame is a soft out-of-focus dark background with no objects and no people. "
           "Crisp sharp detail on the skin and eyes, strong readable emotion. No text, no letters, no logos, no phone, no money.")
# t1 = 황제(상황 속) / t2 = 현대 인물(황제와 섞지 않음) / t3 = 문구만(thumb_brand plain). 12/28 대표 결정.
# 지난 썸네일(lf14·15 어두운 주황, lf17 보라 황혼)과 겹치지 않게 청록·장밋빛 새벽·흰 안뜰·민트 물가로 갈라 만든다.
THUMBS = {
 f"{PFX}te_1": ("He lies in bed at night under a cream wool blanket, eyes wide open, two fingertips pressed to his temple, his mind clearly still racing, a weary, sleepless face, "
                "deep teal night shadows with a soft warm rim of light on one side of his face." + THV_TAIL),
 f"{PFX}te_2": ("He reclines against a white marble column in the cool shade of a sunlit white courtyard, eyes closed, letting out a long releasing breath, the tension leaving his face, "
                "bright airy white and pale gold light." + THV_TAIL_BRIGHT),
 f"{PFX}te_3": ("He lies on a stone bench beside a calm mint-green garden pool at early evening, eyes gently closed, a deeply peaceful, unburdened face, "
                "soft mint, jade and pale turquoise light reflected from the water on his face." + THV_TAIL_BRIGHT),
 f"{PFX}te_4": ("He lies on a linen pillow at pale rose dawn, eyes closed, a faint relieved smile after a long restless night, "
                "soft rose-pink and peach morning light on his face, airy and luminous." + THV_TAIL_BRIGHT),
}
THUMBS_M = {   # t2 후보 — 현대 인물
 f"{PFX}tm_1": "A Korean man about 64 with short neatly combed grey hair, clean-shaven, lying in bed at night with his eyes wide open and one hand on his forehead, a weary, sleepless, restless face, deep blue-teal night light with a soft warm accent." + TM_TAIL,
 f"{PFX}tm_2": "A Korean woman about 62 with a short grey permed bob in a cream cardigan, sitting up in bed at night pressing her fingertips to her temples, eyes closed tight, a tired face of a mind that will not stop, soft warm bedside light." + TM_TAIL,
 f"{PFX}tm_3": "A Korean man about 64 with short grey hair in a beige knit sweater, lying back on a sofa with his eyes finally closed and a long exhale, a relieved, resting face, soft golden evening light." + TM_TAIL,
}
REDO = {   # 1/2 격자: 유리 랜턴(e_031·e_045) · 유리창·벽등·가로등(s_003·004·014·015) · 현대식 수영장(s_016)
 "lf24e_031": f"{EMP} standing at a bare stone window opening at night looking out at the stars with a steady, quiet face, his hands on the stone sill, soft moonlight on his face. No lanterns, no glass, no lamps on the walls",
 "lf24e_045": f"{EMP} standing before a faded painted fresco on a plastered villa wall at night, holding a {LAMP} close to it, a wistful, remembering face. No lanterns, no glass, no other lamps",
 "lf24s_003": "an ancient Roman stone villa at night seen from a dark garden, several WINDOWS glowing warm amber from oil lamps inside, cypress trees, a starry sky".replace("WINDOWS", "small square window openings with open wooden shutters and no glass panes, no wall lamps, no lamp posts, no electric lights, no lanterns , several of them") + NOP,
 "lf24s_004": "the same ancient Roman stone villa at night seen from the garden, only one small window opening glowing warm amber and the others dark, small square window openings with open wooden shutters and no glass panes, no wall lamps, no lamp posts, no electric lights, no lanterns, soft moonlight on the walls, cypress trees" + NOP,
 "lf24s_014": "a dark ancient Roman stone villa seen from a moonlit garden, one small window opening glowing much brighter than the others, small square window openings with open wooden shutters and no glass panes, no wall lamps, no lamp posts, no electric lights, no lanterns, cypress trees, stars" + NOP,
 "lf24s_015": "a quiet garden of an ancient Roman villa at night with a stone bench under a laurel tree, moonlight on the gravel path, the villa dark in the background, small square window openings with open wooden shutters and no glass panes, no wall lamps, no lamp posts, no electric lights, no lanterns" + NOP,
 "lf24s_016": "a small natural pond in a wild night garden with rough stones and reeds at the edge, reflecting the stars, a few floating petals, soft silver mist, no tiles, no pool edge" + NOP,
}

REDO.update({   # 1/2 2차 격자: 벽등·랜턴·가로등(s_071·075·080·084·086·095·096·102), 손바닥·베개 위 빛 구슬(s_047·072) — 부정어가 오히려 등을 불러와 묘사에서 빛 낱말을 뺌
 "lf24s_071": "a long quiet ancient Roman villa corridor at night, bare plastered walls with nothing mounted on them, a row of plain wooden doors all closed and dark except a faint warm glow under the very last door, pale moonlight on the stone floor" + NOP,
 "lf24s_075": "a long quiet ancient Roman villa corridor at night, bare plastered walls with nothing mounted on them, a row of plain wooden doors, the last door ajar with a faint warm glow, pale moonlight on the stone floor" + NOP,
 "lf24s_080": "a long quiet ancient Roman villa corridor at night, bare plastered walls with nothing mounted on them, a row of plain closed wooden doors, everything dark and calm, only pale blue moonlight on the stone floor" + NOP,
 "lf24s_084": "a large quiet ancient Roman villa atrium at night, bare plastered walls and closed wooden doors, pale moonlight pouring through the square roof opening onto a still rain pool, deep blue calm shadows" + NOP,
 "lf24s_086": "a dark ancient Roman bedroom at night, a low wooden bed with a wool blanket, a bare plastered wall, a patch of pale moonlight on the stone floor from an open square wall opening" + NOP,
 "lf24s_095": "soft rain falling at night on the clay roof tiles of a quiet ancient Roman farmhouse, water dripping from the eaves into a stone basin, bare walls, pale moonlight through thin clouds" + NOP,
 "lf24s_096": "gentle night rain over a wild dark garden, raindrops on broad green leaves and ferns, a wet mossy rock, pale moonlight through clouds" + NOP,
 "lf24s_102": "a quiet ancient Roman villa atrium at night seen from a corner, bare plastered walls, closed wooden doors, pale moonlight on a still rain pool and on the stone floor, calm blue shadows" + NOP,
 "lf24s_047": "close-up of an older person's open relaxed empty hand resting palm up on a soft cream quilt in a dim bedroom at night, soft blue shadows, calm",
 "lf24s_072": f"{M} lying on his back in bed at night with one forearm resting across his eyes, a regretful, self-reproaching face, a dim blue bedroom",
})
REDO.update({   # 1/2 3차: r_004·r_014 창이 격자 유리창처럼 나옴 → 창을 '나무 덧문이 반쯤 열린 작은 네모 구멍'으로만 묘사
 "lf24s_004": "an ancient Roman stone farmhouse at night seen from the garden, a few tiny square holes high in the thick stone wall half closed by solid plank shutters, warm amber glow from only one of them, soft moonlight on the walls, cypress trees" + NOP,
 "lf24s_014": "a dark ancient Roman stone farmhouse seen from a moonlit garden, tiny square holes in the thick stone wall closed by solid plank shutters, one hole much brighter with warm amber glow, cypress trees, stars" + NOP,
})
CROP = {"lf24r_004": "lf24r3_004", "lf24r_014": "lf24r3_014", "lf24r_080": "lf24c_080"}   # 3차 다시 만든 그림 파일 이름
SRC_RE = re.compile(r"\s*\[([^\]]+)\]\s*$")
NIGHT_S = ("Photorealistic cinematic film still, peaceful night that is still softly bright and warm: amber lamplight and gentle silver-blue moonlight, "
           "details visible, calm and cozy, not dark, low contrast, shallow depth of field, 35mm film grain, horizontal 16:9.")
DAYL_S = "Photorealistic cinematic film still, warm soft daylight, amber and cream tones, bright and calm, shallow depth of field, 35mm film grain, horizontal 16:9."
ROMAN_S = " Ancient Roman setting only: stone, wood, clay, bronze, wool. No modern objects, no glass, no text, no logos."
MODERN_S = " Present-day Korea, ordinary real life. No Roman elements, no text, no readable screens, no logos."
NATURE_S = " Timeless nature. No buildings, no people, no text, no logos."
# 황제(grok) 는 긴 꼬리, 사람 없는 장면(z-image) 은 780자 상한(gen.py ZIMG_MAX) 때문에 짧은 꼬리
LIGHTS = {"e": NIGHT + ROMAN_T, "ed": DAYL + ROMAN_T, "r": NIGHT_S + ROMAN_S, "rd": DAYL_S + ROMAN_S,
          "n": NIGHT_S + NATURE_S, "nd": DAYL_S + NATURE_S, "m": NIGHT_S + MODERN_S, "md": DAYL_S + MODERN_S}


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
        json.dump(E_ + T_[:4], open(os.path.join(gd, f"EDL{DAY}-{PFX}e.json"), "w"), ensure_ascii=False, indent=1)
        for i, suf in enumerate("sqpo"):
            part = (S_ + T_[4:])[i * 25:(i + 1) * 25]
            if part: json.dump(part, open(os.path.join(gd, f"EDL{DAY}-{PFX}{suf}.json"), "w"), ensure_ascii=False, indent=1)
    if len(sys.argv) <= 2 or sys.argv[2] == "voice":
        V = []
        for r in R_:
            rt = r["k"] in RETAKE
            V.append({"name": r["k"], "id": EMPV, "line": r["text"], "emotion": "tonedown",
                      "tempo": 0.9 if rt else (OPEN_TEMPO if r["n"] <= OPEN_N else TEMPO), **({"take": RETAKE[r["k"]]} if rt else {})})
        json.dump({"requested": "2027-01-02T11:50", "note": "lf24 쉬어도 쉬어지지 않는 머리 — 생각을 하나씩 끄는 1시간 · 황제 명일 첫 8줄 0.95 뒤 0.82", "tag": TAG, "keep": True,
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
         "cap_scale": 1.55, "bar": 0, "grain": 2.0, "crf": 21,
         "corner_logo": "scripts/side/ed_long/corner_logo.png",
         "id": f"edl_{TAG}", "voice_dir": f"social/side/voice_samples/{TAG}", "voice_files": vf, "subs": subs,
         "monologue_voices": [r["k"] for r in R_], "music": mus, "shots": shots, "cast_voices": []}
    json.dump(S, open(os.path.join(HERE, f"spec_{TAG}.json"), "w"), ensure_ascii=False, indent=1)
    print(f"장면 {n}개")


if __name__ == "__main__":
    {"gen": gen, "spec": spec}[sys.argv[1]]()
