"""롱폼 형식 실험 E — 잠들기 전 1시간 (lf06, 12/5 17:30) 「잠들기 전 듣는 명상록 1시간 | 명상록」
계획 LONGFORM-5FORMAT-PLAN-2026-11-30 의 E. 황제(명일) 혼자 1인칭으로 아주 느리게(속도 0.82 + 줄 사이 쉼 2초).
밤 장면 약 46장(황제 16 grok+기준 얼굴 ref, 로마 밤 배경·자연 밤 풍경 30 z-image), 장면마다 검은 화면을 거치는 느린 전환, 음악 작게.
현대인·현대 장면 없음(황제와 현대인 섞일 일 없음). 로마 장면은 현대 물건 금지, 밤이어도 밝고 따뜻하게.
적용 규칙(12/1 대표): 첫 30초 안에 본론, 소개 4줄 안, 예고·인사 문장 없음, 인용 권·절 정확히, 건강 과장 약속 없음.

저장소 루트에서:
  python3 scripts/side/ed_long/lf06.py gen    → scripts/side/gen/EDL261205-lf06{e,s}.json(그림) + voices_req.json(tag lf06)
  python3 scripts/side/ed_long/lf06.py spec   → spec_lf06.json
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
TAG = "lf06"
EMPV = "tc_62d66c2d1523be99355fda02"   # 명일(황제)
TEMPO = 0.82
GAP = 2.0
RETAKE = {"s014": 2}   # 12/5 녹음 직후 조각 검사: 말이 느림 4.15자/초 → take 2·0.86
TITLE = "잠들기 전 듣는 명상록 1시간 | 명상록"

NIGHT = ("Photorealistic cinematic film still of a peaceful evening or night scene that is still softly bright and warm: glowing amber lamplight "
         "and gentle warm moonlight, details clearly visible, honey and cream tones, calm and cozy, not dark, not gloomy, low contrast, "
         "shallow depth of field, 35mm film look with subtle grain, horizontal 16:9.")
ROMAN = NIGHT + (" Ancient Roman, stone walls, clay oil lamp, wood, bronze, wool. No modern objects, no modern furniture, no glass, "
                 "no text, no letters, no readable writing, no logos.")
NATURE = NIGHT + " Timeless natural landscape. No buildings, no modern objects, no people, no text, no logos."
EMP_REF = "social/side/gen/ref_emp_face.jpeg"
EMP_ID = ("The man is exactly the person in the reference image: the same face, the same curly grey hair and grey curly beard, "
          "brown tunic and red cloak with a round bronze brooch. Keep his face identical to the reference.")
EMP = "the same man as the reference image (Roman emperor Marcus Aurelius)"
NOP = " Empty scene with no people at all."

# (장면, 종류, [줄...]) 종류: e=황제(grok+황제 ref, 로마 밤) / r=로마 밤 배경(z-image, 사람 없음) / n=자연 밤 풍경(z-image)
# 줄 끝 [권.절] = 화면 위 출처 표기. 한 줄 = 녹음 한 줄.
G = [
 # 바로 본론(0초) → 소개 4줄
 (f"{EMP} seated on a simple wooden bench in a lamplit stone room in the evening, shoulders relaxed, eyes softly half closed, a gentle calm face", "e", [
  "오늘 하루도, 정말 애쓰셨습니다.",
  "이제는, 아무것도 하지 않아도 됩니다.",
  "오늘 일어난 일은 이미 지나갔고, 내일 일은 아직 오지 않았습니다.",
  "지금 당신에게 남은 일은, 천천히 숨을 쉬는 것 하나뿐입니다.",
  "나는 로마의 황제, 마르쿠스 아우렐리우스입니다.",
  "이천 년 전, 전쟁터의 막사에서 잠들기 전마다, 나 자신에게 글을 썼습니다.",
  "사람들은 그 글을, 명상록이라 부릅니다.",
  "오늘 밤은 그 글을, 아주 천천히 읽어 드리겠습니다."]),
 ("a calm lake at dusk under a warm peach and lavender afterglow, the first stars appearing, soft reeds at the shore" + NOP, "n", [
  "눈을 감으셔도 좋습니다.",
  "어깨에 들어간 힘을, 조금만 내려놓으십시오.",
  "이마와 눈가에 남아 있던 긴장도, 천천히 풀어 주십시오.",
  "꽉 다문 턱도, 살짝 놓아 주십시오.",
  "숨을 들이쉬고, 길게 내쉬어 보십시오.",
  "한 번 더. 들이쉬고, 내쉬고.",
  "잘하고 계십니다.",
  "오늘 밤에는, 잘하려고 애쓸 필요도 없습니다.",
  "그저 여기 누워, 내 목소리를 듣기만 하면 됩니다.",
  "내 목소리가 들리다 말다 해도, 괜찮습니다.",
  "잠깐 잠이 들었다가 깨어나도, 괜찮습니다.",
  "오늘 밤은, 무엇을 놓쳐도 괜찮은 밤입니다."]),

 # 마음의 별장 [4.3]
 (f"{EMP} sitting by a small terracotta clay oil lamp inside a leather military tent at night, an unrolled scroll resting on his knees, a peaceful tired face, only ancient objects", "e", [
  "나는 낮 동안, 수많은 사람을 만났습니다.",
  "장군들의 보고를 듣고, 재판을 하고, 편지에 답하고, 병사들의 막사를 돌았습니다.",
  "밤이 되어 등불 하나만 남으면, 그제야 나는 나에게 돌아올 수 있었습니다.",
  "그때 적은 글이 있습니다.",
  "사람들은 시골이나 바닷가, 산속에서 쉴 곳을 찾는다. [4.3]",
  "그러나 사람이 물러나 쉴 수 있는 곳 가운데, 자기 마음보다 더 고요하고 근심 없는 곳은 없다. [4.3]",
  "이 말을 적던 밤, 막사 밖에는 차가운 바람이 불었습니다.",
  "그래도 등불 아래 내 마음만은, 조용했습니다.",
  "당신의 오늘도, 바깥은 시끄러웠을지 모릅니다.",
  "그래도 지금, 당신의 방은 조용합니다.",
  "그 조용함 속으로, 천천히 들어오십시오."]),
 ("the interior of a quiet ancient Roman villa bedroom at night, a simple wooden bed with thick wool blankets, a terracotta clay oil lamp glowing in a stone wall niche" + NOP, "r", [
  "멀리 떠나지 않아도 괜찮습니다.",
  "바다를 보러 가지 않아도, 산에 오르지 않아도 괜찮습니다.",
  "지금 누워 있는 그 자리에서, 마음 안쪽으로 한 걸음만 물러나면 됩니다.",
  "그곳에는, 아무도 따라 들어오지 못합니다.",
  "오늘 당신을 서운하게 한 사람도, 당신을 바쁘게 한 일도, 그 문 앞에서 멈춥니다.",
  "나는 이렇게도 적었습니다.",
  "그러니 끊임없이 이 물러남을 너 자신에게 허락하고, 너 자신을 새롭게 하라. [4.3]",
  "새롭게 한다는 것은, 대단한 일을 하라는 뜻이 아닙니다.",
  "그저 하루에 한 번, 그 조용한 방으로 돌아오라는 뜻입니다."]),
 ("a quiet sandy seashore at twilight with small gentle waves, a warm golden afterglow on the water and a soft pink sky" + NOP, "n", [
  "마음 안쪽의 그 방은, 크지 않아도 됩니다.",
  "등불 하나, 이불 한 장, 그리고 조용한 숨소리면 충분합니다.",
  "그 방에서는, 누구에게도 설명하지 않아도 됩니다.",
  "오늘 왜 그렇게 말했는지, 왜 그것밖에 못 했는지, 아무도 묻지 않습니다.",
  "그저, 쉬기만 하면 되는 곳입니다.",
  "파도가 밀려왔다가, 다시 물러갑니다.",
  "생각도 그렇게, 밀려왔다가 물러가게 두십시오.",
  "들이쉬는 숨에 파도가 오고, 내쉬는 숨에 파도가 갑니다.",
  "다시, 파도가 옵니다.",
  "그리고, 파도가 갑니다.",
  "그 소리를 들으며, 조금 더 깊이 쉬십시오."]),
 (f"{EMP} sitting on a stone bench in a moonlit Roman garden with cypress trees, eyes closed, breathing calmly, a clay oil lamp glowing beside him", "e", [
  "생각이 자꾸 떠오른다고, 자신을 탓하지 마십시오.",
  "나도 밤마다 그랬습니다.",
  "낮의 일들이 등불 주위의 나방처럼, 머릿속을 맴돌았습니다.",
  "그럴 때면 나는, 생각을 쫓아내려 하지 않았습니다.",
  "그냥, 아, 이런 생각이 왔구나, 하고 바라보았습니다.",
  "그러면 생각은 잠시 머물다가, 스스로 떠나갔습니다.",
  "당신도 그렇게 해 보십시오.",
  "붙잡지도 말고, 밀어내지도 말고.",
  "구름이 하늘을 지나가듯, 그냥 지나가게 두십시오.",
  "하늘은, 구름을 붙잡지 않습니다.",
  "구름이 아무리 짙어도, 하늘은 하늘 그대로 있습니다.",
  "당신의 마음도, 그 하늘과 같습니다.",
  "생각은 지나가고, 마음은 그대로 남습니다."]),

 # 지금 이 순간 [3.10][2.14][9.6]
 ("a starry night sky over gentle rolling hills, a warm amber glow lingering on the horizon, soft grass in the foreground" + NOP, "n", [
  "오늘 밤 당신이 가진 시간은, 지금 이 순간 하나뿐입니다.",
  "나는 이렇게 적었습니다.",
  "사람은 누구나, 오직 지금 이 짧은 순간만을 산다. [3.10]",
  "나머지는 이미 지나갔거나, 아직 알 수 없는 것이다. [3.10]",
  "어제의 일은, 어제에게 맡기십시오.",
  "내일의 일은, 내일의 당신에게 맡기십시오.",
  "지금 이 순간에는, 이불의 따뜻함과 숨소리만 있습니다.",
  "그 따뜻함을, 가만히 느껴 보십시오.",
  "발끝에 닿는 이불의 감촉,",
  "베개에 기댄 머리의 무게,",
  "천천히 오르내리는, 당신의 가슴.",
  "그것이, 지금 이 순간의 전부입니다."]),
 (f"{EMP} reclining on a simple wooden couch with soft wool blankets in a lamplit ancient Roman room at night, eyes closed, a peaceful resting face", "e", [
  "나는 또 이렇게 적었습니다.",
  "삼천 년을 산다 해도, 사람이 잃는 것은 지금 살고 있는 이 삶뿐이다. [2.14]",
  "가장 긴 삶과 가장 짧은 삶은, 그런 점에서 같다. 지금 이 순간은, 누구에게나 같은 크기이기 때문이다. [2.14]",
  "그러니 지나간 날을, 아까워하지 않아도 됩니다.",
  "놓친 기회도, 돌아가고 싶은 시절도, 지금 이 순간을 빼앗아 가지는 못합니다.",
  "당신은 지금, 여기 있습니다.",
  "그것으로, 충분합니다.",
  "이천 년 전의 나도, 지금의 당신도,",
  "똑같이 이 한 순간을 살고 있습니다.",
  "그러니 우리는, 그리 멀리 있지 않습니다."]),
 ("a terracotta clay oil lamp burning on a rough wooden table beside a rolled papyrus scroll, a stone wall behind, a warm golden glow" + NOP, "r", [
  "하루를 마치며, 나는 나에게 이렇게 물었습니다.",
  "지금 나의 생각이 바르고, 지금 나의 행동이 다른 이들에게 이로우며, [9.6]",
  "지금 일어나는 일들을 기꺼이 받아들이고 있다면, 그것으로 족하다. [9.6]",
  "오늘 하루가, 완벽하지 않아도 괜찮습니다.",
  "할 수 있는 만큼 했다면, 오늘 몫은 다 한 것입니다.",
  "못다 한 일은, 못다 한 대로 두십시오.",
  "나머지는, 이제 밤에게 맡기십시오.",
  "밤은, 맡겨진 것을 잘 품어 줍니다.",
  "당신이 자는 동안에도, 밤은 쉬지 않고 오늘을 정리해 줍니다.",
  "아침이 오면, 오늘은 한결 가벼워져 있을 것입니다."]),
 ("gentle moonlight shining on a slow river winding through a quiet meadow, soft mist over the water" + NOP, "n", [
  "숨을 한 번, 깊게 들이쉬어 보십시오.",
  "그리고 아주 천천히, 내쉬십시오.",
  "내쉬는 숨과 함께, 오늘의 무게가 조금씩 빠져나간다고 생각해 보십시오.",
  "들이쉴 때는, 밤의 서늘하고 깨끗한 공기가 들어오고,",
  "내쉴 때는, 오늘의 피로가 따뜻한 숨이 되어 흘러나갑니다.",
  "다시 한 번. 들이쉬고.",
  "내쉬고.",
  "서두를 것은 없습니다.",
  "밤은, 아직 깁니다."]),

 # 걱정·내일 [7.8][세네카][8.47]
 (f"{EMP} standing at an open window with wooden shutters in a stone room at night, looking out at the moon, warm lamplight on his face, thoughtful calm expression", "e", [
  "잠이 오지 않는 밤은, 대개 내일 때문입니다.",
  "내일 만나야 할 사람, 내일 해야 할 일, 내일 들을지도 모를 말.",
  "나에게도, 그런 밤이 많았습니다.",
  "내일 아침이면, 다시 전투가 시작되는 밤도 있었지요.",
  "그때 나는, 나에게 이렇게 일렀습니다.",
  "미래의 일로 마음을 어지럽히지 마라. [7.8]",
  "필요하다면, 지금 현재의 일에 쓰고 있는 그 같은 이성을 가지고, 그 일을 맞이하게 될 것이다. [7.8]",
  "그 말을 되뇌고 나면, 이상하게도 마음이 놓였습니다.",
  "내일의 전투는, 내일의 내가 치를 것이다.",
  "오늘 밤의 나는, 그저 쉬면 된다.",
  "당신의 내일도, 내일의 당신이 맞이할 것입니다."]),
 ("an empty ancient Roman military camp at night, rows of leather tents glowing softly from oil lamps inside, campfire embers, a bright moon above" + NOP, "r", [
  "내일의 당신은, 오늘 밤의 당신보다 더 많은 것을 알게 됩니다.",
  "내일 필요한 지혜는, 내일 아침에 함께 옵니다.",
  "그러니 오늘 밤, 내일의 일까지 미리 다 감당하려 하지 마십시오.",
  "로마의 철학자 세네카는, 이렇게 썼습니다.",
  "우리는 실제로 겪는 일보다, 상상 속에서 더 자주 괴로워한다. [세네카 『도덕 서한』 13]",
  "오늘 밤 당신을 괴롭히는 내일의 대부분은, 아직 일어나지 않은 상상입니다.",
  "상상은, 밤에 더 커집니다.",
  "그리고 아침 햇빛 아래에서는, 대개 제 크기로 돌아옵니다."]),
 ("a misty valley at night under a full moon, soft silver and warm amber light on the hills and trees" + NOP, "n", [
  "걱정이 다시 찾아오면, 조용히 이렇게 말해 주십시오.",
  "고맙다. 하지만, 그건 내일 생각할게.",
  "걱정은 당신을 지키려고 온 것입니다. 나쁜 손님은 아닙니다.",
  "다만 오늘 밤에는, 문 앞에서 기다려 달라고 부탁하면 됩니다.",
  "나는 이렇게도 썼습니다.",
  "바깥의 일로 괴롭다면, 너를 괴롭히는 것은 그 일이 아니라, 그 일에 대한 너의 판단이다. [8.47]",
  "그리고 그 판단은, 지금 당장 지워 버릴 수 있다. [8.47]",
  "지금 당장, 이라는 말이 좋았습니다.",
  "내일까지 기다리지 않아도 되고,",
  "누구의 허락을 받지 않아도 됩니다.",
  "지금 이 자리에서, 당신이 내려놓으면 되는 것입니다."]),
 (f"{EMP} seated by a bronze brazier with glowing embers inside a leather military tent at night, holding a rolled scroll loosely in his lap, gazing into the warm fire with a soft calm face", "e", [
  "판단을 지운다는 것은, 일을 없던 것으로 하라는 뜻이 아닙니다.",
  "큰일이다, 끝났다, 나는 안 된다.",
  "그렇게 덧붙인 말들만, 내려놓으라는 뜻입니다.",
  "일은 일대로 두고, 무서운 이름표만 떼어 내는 것이지요.",
  "이름표를 뗀 일은, 생각보다 작습니다.",
  "에픽테토스도, 이렇게 가르쳤습니다.",
  "사람을 괴롭히는 것은 일 그 자체가 아니라, 그 일에 대한 생각이다. [에픽테토스 「엥케이리디온」 5]",
  "오늘 밤에는, 그 생각을 잠시 내려놓으십시오.",
  "내일의 일은, 내일 아침에 다시 집어 들면 됩니다."]),

 # 남의 말·상처 [4.7][4.3][12.4]
 ("a quiet ancient Roman stone courtyard at night with a small stone fountain, moonlight shimmering on the water, terracotta clay oil lamps along the wall" + NOP, "r", [
  "오늘 누군가의 말이, 아직 마음에 걸려 있을지도 모릅니다.",
  "무심코 던진 한마디가, 하루 종일 가시처럼 박혀 있었을지도 모릅니다.",
  "나는 황제였지만, 날 선 말을 많이 들었습니다.",
  "그 말들을 밤까지 들고 와서, 몇 번이고 다시 꺼내 보았지요.",
  "그러다, 이렇게 적었습니다.",
  "해를 입었다는 생각을 버려라. 그러면, 해를 입었다는 느낌도 사라진다. [4.7]",
  "해를 입었다는 느낌을 버려라. 그러면, 해 자체도 사라진다. [4.7]",
  "그 말이 쉽다는 뜻은 아닙니다.",
  "나도, 몇 번이고 다시 버려야 했습니다.",
  "오늘 밤 한 번에 다 버리지 못해도 괜찮습니다.",
  "조금만, 내려놓으면 됩니다."]),
 (f"{EMP} walking slowly along a stone colonnade of a Roman villa at night, warm lamplight on the columns, hands clasped behind his back, a calm face", "e", [
  "그 말은, 그 사람의 입에서 나와 공기 중에 흩어졌습니다.",
  "그것을 가슴에 다시 새기는 것은, 이제 당신의 몫입니다.",
  "오늘 밤에는, 새기지 않기로 해 보십시오.",
  "나는 이렇게도 썼습니다.",
  "일 그 자체는, 마음에 닿지 못한다. [4.3]",
  "마음을 흔드는 것은, 언제나 안에서 일어나는 생각뿐이다. [4.3]",
  "그 사람의 말은 밖에 두고, 당신은 안으로 들어오십시오.",
  "문을 닫고, 등불을 낮추십시오.",
  "바깥의 소리가, 멀어집니다.",
  "이제 이 방에는, 당신과 고요만 남았습니다."]),
 ("a tall ancient olive tree on a quiet hillside under a sky full of stars, soft moonlight on the silver leaves" + NOP, "n", [
  "사람은 누구나 자기 자신을 가장 사랑하면서, 왜 자기 생각보다 남의 생각을 더 무겁게 여기는가. [12.4]",
  "이천 년 전에도, 사람은 그랬습니다.",
  "남이 나를 어떻게 볼까, 그 생각에 밤을 새우곤 했지요.",
  "그런데 오늘 당신에게 상처를 준 그 사람도,",
  "지금쯤 자기 걱정으로, 뒤척이고 있을지 모릅니다.",
  "당신을 생각할 겨를도 없이 말입니다.",
  "그러니 그 사람의 생각을, 당신 베개 위에까지 올려 두지 마십시오.",
  "베개 위에는, 당신의 머리만 두십시오.",
  "그리고 그 머리도, 이제 쉬게 해 주십시오."]),
 ("a moonlit ancient Roman stone terrace with laurel bushes in terracotta pots and a glowing clay oil lamp on a low stone wall, a quiet night" + NOP, "r", [
  "그래도 아프다면, 아프다고 인정해 주십시오.",
  "아픈 마음을, 억지로 괜찮다고 하지 않아도 됩니다.",
  "오늘, 많이 아팠구나.",
  "그렇게 한마디만, 해 주면 됩니다.",
  "상처는 자꾸 들여다볼수록 덧나지만, 따뜻하게 덮어 두면 천천히 아뭅니다.",
  "이불을 덮듯이, 오늘의 상처도 살며시 덮어 두십시오.",
  "나는 또 이렇게 적었습니다.",
  "가장 좋은 복수는, 그와 같은 사람이 되지 않는 것이다. [6.6]",
  "오늘 밤 당신은, 아무에게도 갚지 않아도 됩니다. 그저, 당신으로 있으면 됩니다."]),

 # 바위 곶 [4.49] · 자책 [5.9][6.11]
 ("a rocky headland by a calm sea at twilight, gentle waves breaking softly on the rocks, a warm golden and rose sky" + NOP, "n", [
  "나는, 바닷가의 바위를 자주 떠올렸습니다.",
  "파도가 끊임없이 부딪쳐 와도, 꿋꿋이 서 있는 바위 곶처럼 되어라. [4.49]",
  "그 주위로, 성난 물결도 마침내 잠잠해진다. [4.49]",
  "바위는, 파도와 싸우지 않습니다.",
  "그저, 그 자리에 있을 뿐입니다.",
  "그러면 파도는 부서지고, 물러가고, 다시 고요해집니다.",
  "오늘 밤 당신도, 그렇게 그 자리에 있기만 하면 됩니다.",
  "싸우지 않아도 됩니다.",
  "이기지 않아도 됩니다.",
  "그저, 그 자리에서 숨을 쉬면 됩니다.",
  "파도는, 결국 잠잠해집니다."]),
 (f"{EMP} sitting on a large rock by the sea at dusk wrapped in his red cloak, watching gentle waves, a serene peaceful face, warm golden afterglow", "e", [
  "나는, 이렇게도 적었습니다.",
  "이런 일이 일어나다니 나는 불행하다, 라고 말하지 마라. [4.49]",
  "이런 일이 일어났는데도 내가 무너지지 않고 견디고 있으니, 나는 다행이다, 라고 말하라. [4.49]",
  "오늘 힘든 일이 있었다면,",
  "그런데도 당신은, 지금 여기 누워 있습니다.",
  "하루를, 끝까지 건너온 것입니다.",
  "그것만으로도, 당신은 충분히 잘해 낸 것입니다.",
  "나는 이 말을, 나에게도 자주 해 주었습니다.",
  "마르쿠스, 오늘도 무너지지 않았구나.",
  "당신에게도, 똑같이 말해 드리고 싶습니다.",
  "오늘도, 무너지지 않으셨습니다."]),
 ("a quiet ancient Roman bedroom at night, a folded wool blanket on a simple wooden bed, a terracotta clay oil lamp burning low on a wooden stool" + NOP, "r", [
  "잠들기 전, 우리는 자주 자신을 나무랍니다.",
  "그 말은 하지 말걸. 그때 좀 더 참을걸. 왜 또 그랬을까.",
  "나도 매일 밤, 그랬습니다.",
  "황제답지 못한 하루가, 많았으니까요.",
  "그러다, 이렇게 적었습니다.",
  "옳은 원칙대로 모든 일을 해내지 못했다고 해서, 역겨워하거나 낙심하지 마라. [5.9]",
  "넘어지면, 다시 돌아오라. [5.9]",
  "다시 돌아와서, 네가 한 일 가운데 사람다운 일이 더 많았다면, 그것으로 기뻐하라. [5.9]"]),
 (f"{EMP} resting his head back against a stone wall beside a small clay oil lamp at night, eyes closed, a faint gentle smile, wrapped in his red cloak", "e", [
  "돌아온다는 것은, 처음부터 다시 시작한다는 뜻이 아닙니다.",
  "그냥, 다시 길 위에 선다는 뜻입니다.",
  "나는 또, 이렇게 썼습니다.",
  "어쩔 수 없이 마음이 흔들렸다면, 서둘러 너 자신에게 돌아오라. [6.11]",
  "자꾸 돌아올수록, 조화를 더 잘 지키게 될 것이다. [6.11]",
  "오늘 흔들렸다면, 지금 돌아오면 됩니다.",
  "이 밤이, 바로 돌아오는 길입니다.",
  "천천히, 돌아오십시오. 아무도 재촉하지 않습니다."]),
 ("a winding gravel path through an ancient Roman garden at night with a wild thorny briar bush beside it, terracotta clay oil lamps glowing along the low stone edge" + NOP, "r", [
  "나는 때로, 아주 짧은 글도 남겼습니다.",
  "오이가 쓰면, 버려라. 길에 가시덤불이 있으면, 비켜 가라. [8.50]",
  "그것으로 충분하다. 세상에 왜 이런 것이 있느냐고, 덧붙여 묻지 마라. [8.50]",
  "쓴 오이를 붙들고, 왜 쓰냐고 밤새 따지지 마십시오.",
  "가시덤불 앞에 서서, 왜 하필 여기 있느냐고 원망하지 마십시오.",
  "버리면 되고, 비켜 가면 됩니다.",
  "오늘 당신을 찌른 가시도, 내일은 비켜 가면 됩니다."]),

 # 시간의 강 [4.43][6.15][2.17]
 ("a broad river flowing gently under the moon, tall reeds on the bank, soft silver and warm light on the water" + NOP, "n", [
  "시간은, 흘러가는 일들의 강이다. [4.43]",
  "거센 물살과 같아서, 무엇이 보이자마자 휩쓸려 가고, 다른 것이 흘러온다. [4.43]",
  "나는 강가에 앉아, 오래 물을 바라보곤 했습니다.",
  "같은 강인데, 한 번도 같은 물이 흐른 적은 없었습니다.",
  "오늘의 일도, 그 물처럼 흘러갔습니다.",
  "기쁜 일도, 속상한 일도,",
  "이미 저만치, 떠내려가고 있습니다.",
  "멀어지는 물결을, 가만히 바라보십시오.",
  "손을 흔들어 보내 주어도 좋습니다.",
  "잘 가라, 오늘아."]),
 (f"{EMP} sitting on the grassy bank of a calm river at dusk, watching the water flow, a reflective peaceful face, warm golden afterglow", "e", [
  "흘러가는 것을, 붙잡지 않아도 됩니다.",
  "강물을 손으로 붙잡으려 하면, 손만 젖고 물은 그대로 흘러갑니다.",
  "그냥, 바라보십시오. 흘러가는 대로.",
  "나는, 이렇게 적었습니다.",
  "어떤 것은 서둘러 생겨나고, 어떤 것은 서둘러 사라진다. [6.15]",
  "흐름과 변화가, 세상을 늘 새롭게 한다. [6.15]",
  "오늘이 흘러가야, 내일이 새로 올 수 있습니다.",
  "오늘을 보내 주는 것은, 잃는 것이 아닙니다.",
  "내일을 맞을 자리를, 비워 두는 것입니다."]),
 ("stars reflected on a perfectly still lake at night, a few dark pine trees on the shore, a soft warm glow on the horizon" + NOP, "n", [
  "사람의 삶에서 시간은 한 점이고, 존재는 흐름이며, 감각은 희미하다. [2.17]",
  "이 말이, 쓸쓸하게 들릴지도 모르겠습니다.",
  "하지만 나에게는, 오히려 위로였습니다.",
  "모든 것이 흐른다면, 오늘의 괴로움도 흘러갈 것이기 때문입니다.",
  "영원히 머무는 슬픔은, 없습니다.",
  "오늘 밤 당신을 누르는 무게도,",
  "언젠가는, 기억조차 희미한 일이 될 것입니다.",
  "십 년 전의 걱정을, 지금 몇 개나 기억하십니까.",
  "그때는 세상이 무너질 것 같았던 일도,",
  "지금은, 잘 떠오르지도 않습니다.",
  "오늘의 걱정도, 그렇게 될 것입니다."]),
 ("ancient Roman stone steps leading down into a moonlit garden with tall cypress trees, terracotta clay oil lamps glowing on the steps" + NOP, "r", [
  "그러니 오늘 밤에는, 강가에 앉은 사람처럼 쉬십시오.",
  "해야 할 일은, 아무것도 없습니다.",
  "물소리를 듣고,",
  "숨소리를 듣고,",
  "그러다 졸리면, 그대로 졸면 됩니다.",
  "잠을 억지로 부르지 않아도 괜찮습니다.",
  "잠은, 제 시간에 찾아옵니다.",
  "잠이 늦게 와도, 누워 쉬는 이 시간이 이미 쉼입니다.",
  "눈을 감고, 숨을 고르는 것만으로도,",
  "몸은, 고맙다고 말하고 있습니다."]),

 # 별 [7.47][4.23]
 (f"{EMP} standing on a stone terrace of a Roman villa at night looking up at a sky full of stars, his red cloak around his shoulders, a warm lamp glowing nearby, a calm wondering face", "e", [
  "잠이 오지 않는 밤이면, 나는 막사 밖으로 나가 별을 보았습니다.",
  "국경의 밤하늘은, 로마의 하늘보다 훨씬 많은 별로 가득했습니다.",
  "그리고, 이렇게 적었습니다.",
  "별들의 운행을 바라보라. 마치 너도, 그들과 함께 달리고 있는 것처럼. [7.47]",
  "이런 생각은, 땅 위의 삶에 묻은 먼지를 씻어 준다. [7.47]",
  "오늘 하루의 먼지도, 별빛 아래에서 조금씩 씻겨 나갑니다.",
  "막사로 돌아올 때면, 내 발걸음은 한결 가벼웠습니다.",
  "별들은 아무 말도 하지 않았지만,",
  "그 침묵이, 어떤 말보다 큰 위로였습니다."]),
 ("the Milky Way over a quiet green hill with a single old tree, a warm amber glow at the horizon, soft starlight" + NOP, "n", [
  "저 별들은, 당신이 태어나기 전에도 그 자리에 있었습니다.",
  "오늘 당신에게 있었던 일을, 별들은 알지 못합니다.",
  "그래도 별들은, 오늘 밤에도 어김없이 떠올랐습니다.",
  "당신이 무엇을 이루었는지 묻지 않고, 그저 빛나고 있습니다.",
  "하늘 아래에서, 우리는 모두 작습니다.",
  "그 작음이, 이상하게도 마음을 편하게 해 줍니다.",
  "다 해내지 않아도 된다고,",
  "다 알지 않아도 된다고,",
  "별들이, 조용히 말해 주는 것 같습니다."]),
 ("the round open oculus of an ancient Roman domed temple at night with moonlight falling through onto the stone floor, soft warm clay lamps around the walls" + NOP, "r", [
  "나는, 이렇게도 썼습니다.",
  "오, 우주여. 너에게 어울리는 것은, 나에게도 어울린다. [4.23]",
  "너에게 알맞은 때에 오는 것은, 나에게도 이르지도 늦지도 않다. [4.23]",
  "모든 것이 제때에 옵니다.",
  "잠도, 아침도, 그리고 오늘의 고민에 대한 답도.",
  "그러니 오늘 밤, 당신이 다 짊어지지 않아도 됩니다.",
  "세상은 당신이 잠든 사이에도, 오늘 밤을 잘 지나갑니다.",
  "그러니 당신은, 쉬어도 됩니다."]),
 ("fireflies glowing softly over a meadow at dusk near the edge of a quiet forest, warm twilight" + NOP, "n", [
  "숨을 들이쉬고, 내쉬십시오.",
  "별빛이 이마에 내려앉는다고, 상상해 보십시오.",
  "그 빛이 눈가로, 뺨으로, 어깨로 천천히 흘러내립니다.",
  "가슴으로, 배로,",
  "그리고 다리 끝까지.",
  "온몸이, 조금씩 무거워지고 따뜻해집니다.",
  "그대로 두십시오.",
  "아무것도, 하지 않아도 됩니다."]),

 # 감사 [1.1][1.3][1.16][1.17][6.48]
 (f"{EMP} reading an unrolled papyrus scroll by a terracotta clay oil lamp in a quiet stone study at night, a tender nostalgic smile, only ancient objects", "e", [
  "명상록의 첫 권은, 고마운 사람들에 대한 기록입니다.",
  "나는 잊지 않으려고, 그들에게서 배운 것을 하나하나 적었습니다.",
  "할아버지 베루스에게서는, 고운 성품과 화를 다스리는 법을 배웠다. [1.1]",
  "어머니에게서는, 경건함과 너그러움을 배웠다. [1.3]",
  "나쁜 일을 하지 않을 뿐 아니라, 생각조차 하지 않는 법을 배웠다. [1.3]",
  "그리고 부자들의 습관과는 먼, 소박한 삶을 배웠다. [1.3]",
  "어머니는, 화려한 것을 좋아하지 않으셨습니다.",
  "작은 등불 하나와 소박한 식탁이면, 충분하다고 하셨지요.",
  "오늘 밤 당신의 방도, 그것으로 충분합니다."]),
 ("an ancient Roman villa garden at dusk with a stone table holding a terracotta bowl of figs and a clay jug, warm lamplight among the plants" + NOP, "r", [
  "양아버지 안토니누스 황제에게서는, 많은 것을 배웠습니다.",
  "깊이 생각한 끝에 내린 결정은, 흔들림 없이 지키는 것. [1.16]",
  "헛된 명예를 좇지 않는 것. [1.16]",
  "그리고 공익을 위해 말하는 사람에게는, 끝까지 귀 기울이는 것. [1.16]",
  "그분은 밤늦게까지 일하고도, 아침이면 다시 같은 얼굴로 사람들을 맞았습니다.",
  "나는 평생, 그분처럼 살고 싶었습니다.",
  "당신에게도, 그런 사람이 있을 겁니다.",
  "닮고 싶었던 사람, 지금도 문득 생각나는 사람.",
  "그 사람의 얼굴을, 잠시 떠올려 보십시오."]),
 (f"{EMP} sitting quietly in a lamplit ancient Roman room at night with his hands resting together on his knees, eyes closed in gratitude, a warm calm face", "e", [
  "그리고 마지막에, 나는 신들께 감사를 적었습니다.",
  "좋은 할아버지와 좋은 부모, 좋은 누이와 좋은 스승들, 좋은 벗들을 가진 것에 대하여. [1.17]",
  "당신도 오늘 밤, 고마운 얼굴 하나를 떠올려 보십시오.",
  "거창하지 않아도 됩니다.",
  "오늘 웃어 준 사람, 안부를 물어 준 사람, 밥을 함께 먹은 사람.",
  "그 얼굴을 떠올리면, 마음 한쪽이 조금 따뜻해집니다.",
  "그 따뜻함을, 가슴에 가만히 올려 두십시오.",
  "손난로처럼, 오늘 밤 내내 품고 있으면 됩니다."]),
 ("a large warm golden moon rising over gentle rolling hills and a quiet vineyard, soft evening haze" + NOP, "n", [
  "나는, 이렇게도 적었습니다.",
  "기운을 북돋우고 싶을 때는, 함께 사는 이들의 좋은 점을 떠올려라. [6.48]",
  "어떤 이의 부지런함, 어떤 이의 겸손함, 어떤 이의 너그러움을. [6.48]",
  "서운했던 사람에게도, 좋은 점 하나쯤은 있습니다.",
  "오늘 밤에는, 그 하나만 기억하기로 해 보십시오.",
  "미운 마음은 밤을 길게 만들지만,",
  "고마운 마음은, 밤을 부드럽게 만듭니다."]),
 ("a single terracotta clay oil lamp glowing in a stone window niche at night, the moon visible beyond the open niche, warm stone textures" + NOP, "r", [
  "그리고, 당신 자신에게도 고마워해 주십시오.",
  "오늘 하루를 버텨 준 몸에게,",
  "오늘도 일어나 걸어 준 다리에게,",
  "오늘 수없이 마음을 써 준, 당신의 마음에게.",
  "고맙다. 오늘도 수고했다.",
  "그 말을, 다른 누구보다 먼저 당신에게 해 주십시오.",
  "남에게는 그렇게 자주 하던 말을,",
  "정작 당신에게는, 거의 하지 않았을 겁니다.",
  "오늘 밤에는, 당신 차례입니다."]),
 (f"{EMP} as an older man sitting by a terracotta clay oil lamp in a quiet stone room at night, looking down at his open hands resting on his knees, a gentle accepting smile", "e", [
  "나도, 나이가 들었습니다.",
  "머리는 희어지고, 몸은 예전 같지 않았습니다.",
  "전쟁터의 겨울은, 해마다 더 길게 느껴졌습니다.",
  "그래도 나는, 지나온 날을 원망하지 않으려 했습니다.",
  "이 두 손으로, 할 수 있는 만큼은 해 왔으니까요.",
  "나는 이렇게 적었습니다.",
  "살아 있는 동안, 할 수 있는 동안, 선한 사람이 되어라. [4.17]",
  "당신이 지나온 날들에도, 선한 날이 분명히 많았습니다.",
  "오늘 밤에는, 그날들을 떠올려 보십시오."]),
 ("a quiet garden at dusk with night-blooming white flowers opening softly, a warm twilight glow and a few early stars" + NOP, "n", [
  "오늘 하루에도, 작은 기쁨이 있었을 겁니다.",
  "따뜻한 밥 한 그릇,",
  "창으로 들어온 햇살,",
  "누군가의 웃음소리.",
  "그때는 지나쳤지만, 지금 다시 꺼내 보십시오.",
  "작은 기쁨은, 꺼내 볼 때마다 다시 따뜻해집니다.",
  "그 따뜻함을 안고, 오늘 밤을 지나가십시오."]),

 # 마음의 샘·생각의 빛깔 [7.59][5.16][4.24]
 (f"{EMP} sitting beside a small stone fountain in a moonlit Roman garden, listening to the trickling water, a peaceful face, a clay oil lamp glowing on the stone rim", "e", [
  "안을 들여다보라. 안에, 선의 샘이 있다. [7.59]",
  "그 샘은, 네가 파고 또 파면 언제든 솟아오를 것이다. [7.59]",
  "바깥에서 위로를 찾느라, 오늘도 많이 지치셨을 겁니다.",
  "인정해 주는 말, 알아주는 눈빛.",
  "그런 것을, 기다리느라.",
  "그런데 가장 깊은 위로는, 언제나 안에서 솟아납니다.",
  "그 샘은, 마르지 않습니다.",
  "오늘 많이 퍼 주었어도,",
  "밤새, 다시 차오릅니다.",
  "그러니 오늘 밤에는, 샘이 다시 차오르도록 쉬십시오."]),
 ("a small clear spring bubbling among mossy stones in a quiet forest at dusk, soft warm light through the trees" + NOP, "n", [
  "나는, 이렇게도 적었습니다.",
  "네가 자주 하는 생각이, 곧 네 마음의 모습이 된다. 영혼은, 생각의 빛깔로 물들기 때문이다. [5.16]",
  "그래서 나는, 잠들기 전 마지막 생각을 고르려고 애썼습니다.",
  "하루의 끝에 무엇을 생각하느냐가, 밤새 마음을 물들이니까요.",
  "오늘 밤의 마지막 생각은, 부드러운 것으로 고르십시오.",
  "고마운 얼굴, 따뜻한 이불,",
  "그리고 내일 아침의 햇살.",
  "그 생각들을, 하나씩 마음에 올려놓으십시오.",
  "마음이, 그 빛깔로 천천히 물들어 갑니다."]),
 ("a peaceful ancient Roman atrium at night with a shallow rainwater pool reflecting the moon, terracotta clay oil lamps on the stone edges" + NOP, "r", [
  "옛 철학자의 말을, 나는 이렇게 옮겨 적었습니다.",
  "평온하고 싶다면, 적은 일에 힘쓰라. [4.24]",
  "그리고 덧붙였습니다. 아니, 꼭 필요한 일을 하라. [4.24]",
  "우리가 하는 말과 일의 대부분은, 꼭 필요한 것이 아니다. 그것을 덜어 내면, 더 여유롭고 덜 어지러워진다. [4.24]",
  "오늘 밤, 내일 할 일 가운데 하나만 지워 보십시오.",
  "꼭 하지 않아도 되는 일, 하나를.",
  "그만큼, 내일의 당신이 가벼워집니다."]),

 # 쉼도 자연의 몫 [5.1][7.69][10.16]
 (f"{EMP} pulling a thick wool blanket over himself on a simple wooden bed in a lamplit ancient Roman room at night, a relaxed sleepy face", "e", [
  "나는 아침마다, 이불 속에 더 있고 싶은 나와 싸웠습니다.",
  "그래서 이렇게 적기도 했습니다. 나는 이불 속에 따뜻하게 누워 있으려고 태어났는가. [5.1]",
  "그런데 바로 그 글에, 나는 이렇게도 적었습니다.",
  "그러나 쉬는 것도 필요하다. 그렇다. [5.1]",
  "그러나 자연은, 먹고 마시는 일처럼 쉬는 일에도 알맞은 정도를 정해 두었다. [5.1]",
  "쉬는 것은, 게으른 것이 아닙니다.",
  "오늘 밤 쉬는 것은, 자연이 정해 둔 당신의 몫입니다.",
  "나무도 밤에는 쉬고,",
  "새들도 둥지로 돌아가고,",
  "들판도, 어둠 속에서 숨을 고릅니다.",
  "당신도, 그 자연의 일부입니다."]),
 ("a quiet country path through fields under a soft moonlit sky, a distant stone farmhouse with a warm glowing open doorway" + NOP, "n", [
  "그러니, 미안해하지 말고 쉬십시오.",
  "일을 다 끝내지 못했어도,",
  "답장을 다 하지 못했어도,",
  "쉬는 시간은, 와야 할 때 옵니다.",
  "밤이 오는 것을 막을 수 없듯이,",
  "쉼이 오는 것도, 막지 마십시오.",
  "천천히 들이쉬고, 길게 내쉬고.",
  "몸이 이불 속으로, 조금 더 가라앉습니다."]),
 ("an ancient Roman villa bedroom with wooden shutters half open to a starry night, thick wool blankets on the bed, a terracotta clay oil lamp burning low" + NOP, "r", [
  "나는, 이렇게 적었습니다.",
  "하루하루를 마지막 날처럼, 들뜨지도, 무디지도, 꾸미지도 않고 사는 것. 그것이 완성된 성품이다. [7.69]",
  "마지막 날처럼 산다는 것은, 서두르라는 뜻이 아닙니다.",
  "오늘을, 오늘로 끝내라는 뜻입니다.",
  "미뤄 둔 원망도, 쌓아 둔 걱정도, 오늘 밤에 내려놓고 가라는 뜻입니다.",
  "그러면 내일은, 깨끗한 새날로 시작됩니다.",
  "깨끗한 새날.",
  "그 말을, 마음속으로 한 번 불러 보십시오.",
  "내일은, 아무것도 적히지 않은 새 두루마리입니다."]),
 (f"{EMP} sitting on the edge of a simple wooden bed at night looking at the small flame of a terracotta clay oil lamp, a tender relieved smile, stone walls", "e", [
  "좋은 사람이란 어떤 사람인가를, 더 이상 논하지 마라. 그런 사람이 되어라. [10.16]",
  "그런데 오늘 밤은, 그것조차 내일로 미뤄 두셔도 좋습니다.",
  "오늘 당신은 이미, 많이 애썼습니다.",
  "좋은 사람이 되려고, 좋은 부모가 되려고, 좋은 자식이 되려고.",
  "그 애씀을, 이제 내려놓으십시오.",
  "내일 아침의 당신이, 다시 이어 갈 것입니다."]),
 ("a gentle field of lavender under soft warm moonlight, a quiet starry sky and a faint glow on distant hills" + NOP, "n", [
  "이제, 몸을 한 곳씩 쉬게 해 보겠습니다.",
  "먼저, 발끝입니다.",
  "오늘 하루, 당신을 여기까지 데려온 발입니다.",
  "발끝의 힘을, 스르르 풀어 주십시오.",
  "발목과 종아리도, 이불 속으로 가라앉습니다.",
  "무릎과 허벅지가, 무거워집니다.",
  "허리와 등이, 바닥에 편히 기댑니다.",
  "배가, 숨을 따라 천천히 오르내립니다.",
  "가슴이, 부드럽게 열립니다.",
  "어깨가, 아래로 내려앉습니다.",
  "팔과 손끝까지, 따뜻해집니다.",
  "목과 턱, 그리고 눈가가 풀립니다.",
  "이마가, 넓고 고요해집니다."]),

 # 내일 아침 [2.1]
 ("a soft pre-dawn glow over misty mountains seen from a quiet valley, the last stars fading, gentle warm light" + NOP, "n", [
  "내일 아침이 오면, 나는 이렇게 나에게 일렀습니다.",
  "오늘 나는, 참견하기 좋아하고, 고마움을 모르고, 거만한 사람들을 만날 것이다. [2.1]",
  "그러나 그들도 나와 같은 본성을 나누어 가진 사람이니, 그들 가운데 누구도 나를 해칠 수 없다. [2.1]",
  "우리는 두 손과 두 발, 위아래 눈꺼풀처럼, 서로 돕기 위해 태어났다. [2.1]",
  "내일 만날 사람들도, 당신과 같은 사람들입니다.",
  "그들도 오늘 밤, 어딘가에서 지친 몸을 누이고 있습니다.",
  "그렇게 생각하면, 미운 사람도 조금은 덜 밉습니다.",
  "우리는 모두, 같은 밤 아래 누워 있습니다."]),
 ("a quiet ancient Roman street at night with stone houses, warm light glowing from open doorways, moonlight on the cobblestones" + NOP, "r", [
  "그러니 내일을, 미리 두려워하지 마십시오.",
  "내일도, 오늘처럼 지나갈 것입니다.",
  "어려운 순간이 있으면, 숨을 한 번 고르면 됩니다.",
  "고마운 순간이 있으면, 마음속으로 한 번 웃으면 됩니다.",
  "그리고 밤이 오면, 오늘처럼 다시 쉬면 됩니다.",
  "삶은, 그렇게 하루씩 이어집니다."]),

 # 맺음
 ("a calm lake at night with soft mist and moonlight, a small wooden rowboat resting quietly at the shore" + NOP, "n", [
  "이제, 거의 다 왔습니다.",
  "몸은 무겁고, 숨은 느려지고 있을 겁니다.",
  "그대로 두십시오.",
  "생각이 흐려져도, 괜찮습니다.",
  "내 목소리가 멀어져도, 괜찮습니다.",
  "당신은 이미, 쉬고 있습니다.",
  "숨이 들어오고,",
  "숨이 나갑니다.",
  "그것을, 그저 바라보십시오.",
  "들어오고,",
  "그리고 천천히, 나갑니다."]),
 ("the inside of an ancient Roman leather military tent at night, a terracotta clay oil lamp burning low beside a closed rolled scroll on a wooden camp table, a warm glow" + NOP, "r", [
  "이천 년 전 그 막사에서, 나도 이렇게 하루를 마쳤습니다.",
  "등불을 낮추고, 두루마리를 덮고,",
  "오늘 할 수 있는 것은 다 했다. 그렇게 말하고, 눈을 감았습니다.",
  "그리고 아침이 오면, 다시 일어났습니다.",
  "당신의 내일도, 그렇게 올 것입니다.",
  "오늘 밤 당신이 할 일은, 그것을 믿고 눈을 감는 것뿐입니다."]),
 (f"{EMP} lying asleep on a simple camp bed under a thick wool blanket in a softly lamplit leather military tent at night, eyes closed, a deeply peaceful face", "e", [
  "단순하고, 선하고, 순수하고, 진지하며, 꾸밈없이. 그렇게 너 자신을 지켜라. [6.30]",
  "오늘 밤 당신은, 아무것도 지키지 않아도 됩니다.",
  "그냥, 쉬면 됩니다.",
  "오늘도, 고마웠습니다."]),
 ("a starry night sky over a calm sea, a soft warm glow along the horizon, gentle moonlight on the water" + NOP, "n", [
  "들이쉬고,",
  "그리고 길게, 내쉬고.",
  "편히, 주무십시오."]),
]

# 12/5 격자 점검: z-image 가 '오일 램프'에 유리 갓 램프·랜턴을 넣음(04 09 12 18 23 30 36 48 50), 19 곶에 등대, 44 창에 유리 같은 판,
# 황제 32 선반 유리병, 51 유리 랜턴 → 다시 만든다(lf6n_)
LAMP = "small flat open terracotta oil lamp shaped like a shallow saucer with one tiny flame at its spout, no chimney, no lantern, no glass"
REDO = {
 4: f"the interior of a quiet ancient Roman villa bedroom at night, a simple wooden bed with thick wool blankets, a {LAMP} resting in a stone wall niche" + NOP,
 9: f"a {LAMP} burning on a rough wooden table beside a rolled papyrus scroll, a stone wall behind, a warm golden glow" + NOP,
 12: "an empty ancient Roman military camp at night, rows of cream canvas and leather tents lit by several small campfires on the ground, glowing embers, a bright moon above, no lanterns, no lamps on poles" + NOP,
 18: f"a moonlit ancient Roman stone terrace with laurel bushes in terracotta pots and a {LAMP} on a low stone wall, a quiet night" + NOP,
 19: "a natural rocky headland by a calm sea at twilight, gentle waves breaking softly on bare rocks, a warm golden and rose sky, no lighthouse, no tower, no lights on the rocks" + NOP,
 23: f"a winding gravel path through an ancient Roman garden at night with a wild thorny briar bush beside it, several {LAMP}s set on the low stone edge, no lanterns" + NOP,
 30: f"the round open oculus of an ancient Roman domed temple at night with moonlight falling through onto the stone floor, several {LAMP}s placed on the floor along the walls, no lanterns" + NOP,
 36: f"a single {LAMP} glowing on the sill of a stone window niche at night, the moon visible beyond the open niche, warm stone textures" + NOP,
 44: f"an ancient Roman villa bedroom at night with two wooden shutters swung wide open to a starry sky, an open empty window hole with no pane, thick wool blankets on the bed, a {LAMP} burning low" + NOP,
 48: f"a quiet ancient Roman street at night with plain stone houses, warm firelight glowing from open wooden doorways, a {LAMP} on a doorstep, moonlight on the paving stones, no lanterns, no wall lamps, no windows with panes" + NOP,
 50: f"the inside of an ancient Roman leather military tent at night, a {LAMP} burning beside a closed rolled scroll on a wooden camp table, a warm glow" + NOP,
 112: "a wide view from a low grassy hill at night of a distant ancient Roman army camp: many small cream canvas tents far away lit warmly by scattered campfires, a bright moon in a deep blue sky, the camp small in the frame, no lanterns, no lamps, no poles with lights" + NOP,
 119: "a quiet natural sea coast at twilight with smooth round boulders in the foreground and gentle waves washing over them, a warm golden and rose sky, only rocks, water and sky, nothing built, no lighthouse, no tower, no lights" + NOP,
 32: f"{EMP} reading an unrolled papyrus scroll by a {LAMP} at a wooden table in a quiet study with plain rough stone walls at night, a tender nostalgic smile, no shelves, no bottles, no jars",
 51: f"{EMP} lying asleep on a simple camp bed under a thick wool blanket inside a leather military tent at night, a {LAMP} on a wooden stool beside him, eyes closed, a deeply peaceful face, no lantern",
}
SRC_RE = re.compile(r"\s*\[([^\]]+)\]\s*$")


def rows():
    out = []; n = 0
    for g, (scene, kind, lines) in enumerate(G, 1):
        img = f"lf6{'e' if kind == 'e' else 's'}_{g:02d}"
        if g in REDO: img, scene = f"lf6n_{g:02d}", REDO[g]
        if g + 100 in REDO: img, scene = f"lf6m_{g:02d}", REDO[g + 100]   # 12/5 2차 격자: 12 랜턴·19 등대가 또 나와 다시
        for t in lines:
            n += 1
            m = SRC_RE.search(t); src = m.group(1) if m else None
            out.append({"k": f"s{n:03d}", "n": n, "g": g, "img": img, "scene": scene, "kind": kind, "emp": True,
                        "text": SRC_RE.sub("", t).strip(), "src": src})
    return out


def jobs():
    E_, S_ = [], []; seen = set()
    for r in rows():
        if r["img"] in seen: continue
        seen.add(r["img"])
        if r["kind"] == "e":
            p = EMP_ID + " " + r["scene"] + ". " + ROMAN; assert len(p) <= 1100, (r["img"], len(p))
            E_.append({"id": r["img"], "kind": "image", "endpoint": "xai/grok-imagine-image-2.0", "ref": [EMP_REF], "body": {"aspect_ratio": "16:9", "prompt": p}})
        else:
            p = r["scene"] + ". " + {"r": ROMAN, "n": NATURE}[r["kind"]]; assert len(p) <= 1000, (r["img"], len(p))
            S_.append({"id": r["img"], "kind": "image", "endpoint": "z-image/turbo", "raw_prompt": True, "body": {"prompt": p, "aspect_ratio": "16:9"}})
    return E_, S_


def gen():
    E_, S_ = jobs(); R_ = rows(); gd = os.path.join(ROOT, "scripts/side/gen")
    if len(sys.argv) > 2 and sys.argv[2] == "redo":
        J = [j for j in E_ + S_ if j["id"].startswith(sys.argv[3] if len(sys.argv) > 3 else "lf6n_")]
        json.dump(J, open(os.path.join(gd, f"EDL261205-lf06{(sys.argv[3] if len(sys.argv) > 3 else 'lf6n_')[3]}.json"), "w"), ensure_ascii=False, indent=1); print(f"다시 만들 그림 {len(J)}장"); return
    if len(sys.argv) <= 2 or sys.argv[2] == "img":
        json.dump(E_, open(os.path.join(gd, "EDL261205-lf06e.json"), "w"), ensure_ascii=False, indent=1)
        h = len(S_) // 2
        json.dump(S_[:h], open(os.path.join(gd, "EDL261205-lf06s.json"), "w"), ensure_ascii=False, indent=1)
        json.dump(S_[h:], open(os.path.join(gd, "EDL261205-lf06t.json"), "w"), ensure_ascii=False, indent=1)
    if len(sys.argv) <= 2 or sys.argv[2] == "voice":
        V = []
        for r in R_:
            rt = r["k"] in RETAKE
            V.append({"name": r["k"], "id": EMPV, "line": r["text"], "emotion": "tonedown",
                      "tempo": 0.86 if rt else TEMPO, **({"take": RETAKE[r["k"]]} if rt else {})})
        json.dump({"requested": "2026-12-05T09:30", "note": "lf06 잠들기 전 1시간 — 황제 명일 0.82", "tag": TAG, "keep": True,
                   "lang": "kor", "model": "ssfm-v30", "emotion": "tonedown", "tempo": 1.0, "voices": V},
                  open(os.path.join(ROOT, "scripts/side/voices_req.json"), "w"), ensure_ascii=False, indent=1)
    print(f"그림 황제 {len(E_)}장 · 배경 {len(S_)}장 · 녹음 {len(R_)}줄 · 글자 {sum(len(r['text']) for r in R_)}")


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
    subs = {r["k"]: subs_of(r["text"]) for r in R_}
    shots = [{"type": "black", "dur": 0.5, "fixed": True}]
    groups = {}
    for r in R_: groups.setdefault(r["g"], []).append(r)
    j = 0
    for g, rs in sorted(groups.items()):
        # 잠들기 전 형식: 장면마다 검은 화면에서 천천히 밝아지고(2.5초) 천천히 어두워진다(2.5초) — 렌더 조각 경계로도 쓰인다
        s = {"type": "still", "src": rs[0]["img"], "voice": [r["k"] for r in rs], "pre": 1.2 if j == 0 else 3.0, "gap": GAP, "post": 5.0,
             "move": {"zoom": [1.0, 1.05] if j % 2 == 0 else [1.05, 1.0]}, "tin": "black", "fin": 2.5, "tout": "black", "fout": 2.5}
        srcs = [r["src"] for r in rs if r["src"]]
        if srcs:
            s["overlays"] = [{"kind": "caption", "text": " · ".join(dict.fromkeys(label(x) for x in srcs)), "at": 1.0, "pos": "top", "left": 150}]
        shots.append(s); j += 1
    shots.append({"type": "black", "dur": 6.0, "fixed": True})
    n = len(shots)
    # 음악: 잔잔한 곡만 작게(0.05), 약 8장면마다 바꾼다
    tracks = ["sad_3.mp3", "cinematic_4.mp3", "sad_1.mp3", "cinematic_5.mp3", "sad_5.mp3", "sad_3.mp3", "cinematic_4.mp3"]
    step = max(1, (n - 1) // len(tracks) + 1); mus = []
    for i, f in enumerate(tracks):
        a = 1 + i * step
        if a >= n - 1: break
        b = min(n, a + step)
        mus.append({"file": f, "at_shot": a, "offset": 0.0, "start": 0, "until_shot": b, "vol": 0.05, "fin": 6, "fout": 6})
    S = {"root": "../../..", "gen_dir": "social/side/gen", "sfx_dir": "social/side/ed_long/sfx", "music_dir": "social/side/ed_long/music", "out_dir": "_long",
         "intro": {"logo": "docs/emperor/profile_final.png"}, "monologue_fx": "highpass=f=70,", "narr_fx": "", "voice_gain": {"mono": 3.8, "narr": 1.2, "cast": 1.2},
         "cap_scale": 1.25, "grain": 2.0, "crf": 21,   # 12/5: 51분 렌더가 8.7GB → 병합 재압축이 60분 제한 초과. 입자 줄이고 crf 21
         "corner_logo": "scripts/side/ed_long/corner_logo.png",
         "id": "edl_lf06", "voice_dir": f"social/side/voice_samples/{TAG}", "voice_files": vf, "subs": subs,
         "monologue_voices": [r["k"] for r in R_], "music": mus, "shots": shots, "cast_voices": []}
    json.dump(S, open(os.path.join(HERE, "spec_lf06.json"), "w"), ensure_ascii=False, indent=1)
    print(f"장면 {n}개")


if __name__ == "__main__":
    {"gen": gen, "spec": spec}[sys.argv[1]]()
