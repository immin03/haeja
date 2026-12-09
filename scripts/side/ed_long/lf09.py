"""롱폼 B 목록 낭독 lf09 (12/9 17:30) 「세상이 너무 빨리 변해 따라가기 벅찰 때 7가지 | 명상록」
계획 ed_longform_plan 12/9 행: 7권 · 출발점 7.18 + 4.36. (9.28·10.7 은 쓰지 않고 같은 뜻의 안 쓴 절 9.19·7.25·8.6 으로)
인용 절은 전부 ed_verse_use 장부에서 안 쓴 절(verse_pool.py pool). 12/10~12/13 계획 행의 출발 절(6.13 8.31 4.32 4.33 9.30 6.36 12.32 10.5 10.6 5.8 3.7 3.12)은 피한다.
황제(명일) 한 목소리, 속도 0.86 + 줄 사이 쉼 1.3초. 대표 12/6: 소개 없이 0초부터 본론, 항목마다 실제 사례 + 새 구절 + 오늘 할 일 한 줄.
실제 사례 출처: 헤라클레이토스 '같은 강에 두 번 들어갈 수 없다'(플라톤 『크라튈로스』 402a),
 161년 처음으로 황제가 둘 — 루키우스 베루스를 공동 황제로(『로마 황제 전기』 마르쿠스 7.5~6),
 '이토록 많은 친구의 뜻을 내가 따르는 것이 더 옳다'(『로마 황제 전기』 마르쿠스 22.3~4),
 소크라테스가 늙어서 아이들 틈에서 리라를 배움(플라톤 『에우튀데모스』 272c, 키케로 『노년에 관하여』 26),
 대 카토가 노년에 그리스어를 배움(키케로 『노년에 관하여』 26, 플루타르코스 『카토』 2),
 솔론 '나는 늘 많은 것을 배우며 늙어 간다'(플루타르코스 『솔론』 2·31, 플라톤 『라케스』 188b),
 명상록 2권 끝 '카르눈툼에서'(전선의 진영에서 쓴 글).
황제(e)와 현대 장면(m)은 한 화면에 섞지 않는다.

저장소 루트에서:
  python3 scripts/side/ed_long/lf09.py gen    → scripts/side/gen/EDL261209-lf09{e,s}.json(그림·썸네일) + voices_req.json(tag lf09)
  python3 scripts/side/ed_long/lf09.py spec   → spec_lf09.json
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
TAG = "lf09"
EMPV = "tc_62d66c2d1523be99355fda02"   # 명일(황제) — 한 목소리
TEMPO = 0.86
GAP = 1.3
RETAKE = {}
TITLE = "세상이 너무 빨리 변해 따라가기 벅찰 때 7가지 | 명상록"
THESIS = "변하지 않고 이루어지는 일은 없으니, 도움을 청하며 하루에 하나씩 배우면 된다"

LIGHT = ("Photorealistic cinematic film still, warm soft natural light, gentle amber and cream tones, medium contrast, bright, not dark, not gloomy, "
         "shallow depth of field, 35mm film look with subtle grain, horizontal 16:9.")
ROMAN = LIGHT + (" Ancient Roman setting only: stone, wood, clay, bronze, wool. No modern objects, no modern furniture, no glass, "
                 "no text, no letters, no readable writing, no logos.")
MODERN = LIGHT + (" Present-day Korea, ordinary real life, clear faces. No ancient or Roman elements, no text, no readable screens, no logos.")
NATURE = LIGHT + " Timeless natural landscape. No buildings, no modern objects, no people, no text, no logos."
LAMP = "small flat open terracotta oil lamp shaped like a shallow saucer with one tiny flame at its spout, no chimney, no lantern, no glass"
EMP_REF = "social/side/gen/ref_emp_face.jpeg"
EMP_ID = ("The man is exactly the person in the reference image: the same face, the same curly grey hair and grey curly beard, "
          "brown tunic and red cloak with a round bronze brooch. Keep his face identical to the reference.")
EMP = "the same man as the reference image (Roman emperor Marcus Aurelius)"
NOP = " Empty scene with no people at all."
P = "a Korean man about 63 with short grey hair and glasses"
W = "a Korean woman about 61 with shoulder-length dark hair tied back"

CARDS = {1: ("변하지 않고 되는 일은 없다", "Nothing happens without change"),
         2: ("세상은 새로워지려고 바뀐다", "Change makes the world new"),
         3: ("새것도 알고 보면 낯익다", "Nothing new to fear"),
         4: ("모자라면 도와줄 사람을 곁에", "Take a helper"),
         5: ("배우는 자리를 부끄러워하지 않는다", "Stand straight, or be set straight"),
         6: ("하루에 하나면 충분하다", "One small thing done well"),
         7: ("거센 불은 던져진 것으로 더 타오른다", "A strong fire grows higher")}

# (장면, 종류, [줄...]) 종류: e=황제(grok+ref, 로마) / r=로마 배경·로마인(z-image, 황제 없음) / m=현대(z-image) / n=자연 / c=번호 카드
# 줄 끝 [권.절] = 화면 위 출처 표기. 한 줄 = 녹음 한 줄.
G = [
 # ── 0초: 핵심 한 줄
 (f"{P} standing in front of a large self-service ordering kiosk in a bright fast-food restaurant, one finger hesitating in the air, a slightly lost face, people waiting behind him softly out of focus", "m", [
  "세상이 빨리 변해서 따라가기 벅차다는 마음은, 뒤처진 사람의 마음이 아닙니다. 변화를 정직하게 느끼고 있다는 뜻입니다.",
  "식당 주문은 화면으로 바뀌고, 은행 창구는 문을 닫고, 어제 익힌 휴대폰 화면이 오늘 아침 또 달라져 있습니다.",
  "그럴 때 드는 생각은 대개 같습니다. 나만 못 따라가는 것 같다는 생각."]),
 (f"{EMP} standing on a wooden watchtower of a Roman frontier fort at dawn, looking out over a wide river and dark forests beyond, a thoughtful steady face", "e", [
  "이천 년 전에도, 세상이 너무 빨리 바뀐다고 느낀 황제가 있었습니다.",
  "역병이 돌고, 국경이 흔들리고, 해마다 처음 겪는 일이 밀려오던 시절이었습니다.",
  "그가 남긴 기록에서, 변화 앞에서 벅찰 때 기억할 일곱 가지를 하나씩 짚어 보겠습니다."]),

 # ── 1. 변하지 않고 되는 일은 없다 [7.18][9.19]
 ("c1", "c", ["첫째. 변하지 않고 이루어지는 일은, 하나도 없습니다."]),
 (f"{W} standing in front of a closed bank branch with a notice on the door, holding her phone, a puzzled face, a sunny city street", "m", [
  "예를 들어 삼십 년 다니던 동네 은행 지점이 문을 닫았다는 안내문 앞에 서 있는 날.",
  "이제는 휴대폰으로 하라는데, 그 말이 꼭 이제 당신 자리는 없다는 말처럼 들립니다."]),
 ("a steaming ancient Roman bathhouse furnace room, slaves feeding split firewood into a glowing brick furnace under the hot floor, warm orange light", "r", [
  "황제는 변화가 두려울 때, 아주 평범한 일상으로 돌아가 보았습니다.",
  "변화를 두려워하는 사람이 있는가. 그런데 변화 없이 일어날 수 있는 일이 무엇이냐. [7.18]",
  "장작이 변하지 않고서 네가 따뜻한 물에 몸을 씻을 수 있겠느냐. 음식이 변하지 않고서 네 몸이 힘을 얻을 수 있겠느냐. [7.18]"]),
 (f"{EMP} reading a half-open scroll on a stone bench beside a small garden fountain in soft morning light, a calm attentive face", "e", [
  "그리고 이렇게 결론을 내립니다.",
  "그러니 네가 변하는 것도 이와 똑같으며, 우주의 자연에 똑같이 필요한 일임을 보지 못하느냐. [7.18]",
  "모든 것이 변하고 있다. 너 자신도 끊임없이 바뀌고 있으며, 우주 전체도 그렇다. [9.19]"]),
 ("an old Greek philosopher with a long grey beard and a plain wool cloak, standing barefoot at the edge of a clear shallow river in a sunny ancient Greek landscape, looking down at the flowing water", "r", [
  "황제보다 칠백 년 가까이 앞서, 에페소스의 철학자 헤라클레이토스는 이렇게 말했다고, 플라톤이 전합니다.",
  "모든 것은 움직이고, 아무것도 머물지 않는다. 같은 강에 두 번 들어갈 수는 없다.",
  "강물이 바뀌어도, 강이 사라지는 것은 아닙니다. 흐르기 때문에, 그것은 강입니다."]),
 (f"{W} sitting at a kitchen table at home, carefully pressing buttons on her smartphone with a small notebook of handwritten steps beside her, a focused calm face, morning light", "m", [
  "변화는 세상이 나를 밀어내는 일이 아니라, 세상이 원래 살아 움직이는 방식입니다.",
  "변하는 것을 막을 수는 없지만, 변화를 바라보는 내 눈은 내가 고를 수 있습니다.",
  "오늘 할 일. 요즘 바뀐 것 하나를 떠올리고, 그것이 없었다면 불편했을 점을 한 가지만 찾아보십시오."]),

 # ── 2. 세상은 새로워지려고 바뀐다 [4.36][7.25]
 ("c2", "c", ["둘째. 세상은 망가지려고가 아니라, 새로워지려고 바뀝니다."]),
 (f"{P} on a video call on a tablet at a living room table, smiling at a grandchild waving on the screen, bright afternoon light", "m", [
  "예를 들어 처음에는 영상통화가 영 어색했던 사람이, 이제는 멀리 사는 손주 얼굴을 매일 저녁 봅니다.",
  "낯설던 것이, 어느새 하루의 기쁨이 되어 있습니다."]),
 ("rows of tiny green seedlings sprouting from dark soil in an ancient Roman terraced garden, clay pots and a wooden watering bucket, soft morning sunlight" + NOP, "r", [
  "모든 것이 변화로 이루어진다는 것을 늘 살펴라. [4.36]",
  "우주의 자연이 무엇보다 좋아하는 일은, 지금 있는 것을 바꾸어 그와 닮은 새것을 만드는 일이다. [4.36]",
  "있는 모든 것은, 앞으로 있을 것의 씨앗이다. [4.36]"]),
 ("the Roman Senate house interior in bright daylight, senators in white togas standing and raising their hands in acclaim toward two men in purple-bordered togas standing side by side on the steps, faces seen from a distance", "r", [
  "황제 자신도, 로마가 한 번도 해 보지 않은 일을 한 사람이었습니다.",
  "백육십일년, 원로원이 그에게 나라를 맡기자, 그는 곧바로 아우 루키우스 베루스를 자신과 똑같은 황제로 세웠습니다.",
  "로마 제국에 처음으로 황제가 둘이 된 순간이라고, 『로마 황제 전기』는 기록합니다."]),
 (f"{EMP} walking slowly through a sunlit Roman vineyard in early autumn, touching a cluster of ripening grapes with one hand, a quiet reflective face", "e", [
  "익숙한 방식만 고집했다면, 넓은 제국을 혼자 떠안았을 것입니다. 그는 바꾸는 쪽을 택했습니다.",
  "모든 것을 다스리는 자연은, 네가 보는 모든 것을 곧 바꾸고, 그 재료로 다른 것을, 또 다른 것을 만들 것이다. 세상이 언제나 새롭도록. [7.25]"]),
 (f"{W} trying on a new pair of bright running shoes in a sports shop, looking down with a shy smile, a young shop clerk kneeling to help", "m", [
  "세상이 바뀌는 까닭은, 나를 버리려는 것이 아니라 늘 새로워지려는 것입니다.",
  "새것이 싫은 마음도 자연스럽습니다. 다만 싫어하기 전에 한 번은 써 보는 것, 그것이 판단의 순서입니다.",
  "오늘 할 일. 요즘 새로 생긴 것 가운데 하나를, 불평 대신 한 번 써 보십시오. 시험 삼아 딱 한 번이면 됩니다."]),

 # ── 3. 새것도 알고 보면 낯익다 [8.6][10.27]
 ("c3", "c", ["셋째. 새것도 알고 보면, 낯익은 것입니다."]),
 (f"{P} sitting on a sofa holding an old flip phone in one hand and a modern smartphone in the other, comparing them with an amused nostalgic smile, warm living room light", "m", [
  "예를 들어 처음 휴대폰을 샀을 때를 떠올려 보십시오. 문자 한 통 보내는 데 한참이 걸렸습니다.",
  "처음 현금인출기 앞에 섰을 때도, 처음 컴퓨터를 켰을 때도, 우리는 지금과 똑같이 막막했습니다.",
  "그리고 결국, 하나씩 익혔습니다."]),
 (f"{EMP} seated at a plain wooden table in a stone room in the afternoon, a scroll open in front of him, looking up from it with a faint knowing smile, a {LAMP} unlit beside him", "e", [
  "황제는 이렇게 적었습니다.",
  "자연이 하는 일은, 여기 있는 것을 저기로 옮기고, 바꾸고, 가져가는 일이다. [8.6]",
  "모든 것이 변화다. 그러나 새로운 것을 두려워할 필요는 없다. 모든 것이 우리에게 익숙한 것들이다. [8.6]"]),
 ("a grand ancient Roman imperial palace hall full of courtiers in togas, guards and servants, warm afternoon light through high openings, a busy court scene seen from a distance", "r", [
  "그리고 자신에게 이런 연습을 시켰습니다.",
  "지금 있는 모든 일이 예전에도 그러했고, 앞으로도 그러하리라는 것을 늘 생각하라. [10.27]",
  "하드리아누스의 궁정 전체, 안토니누스의 궁정 전체, 필리포스와 알렉산드로스와 크로이소스의 궁정을 떠올려 보라. 모두 지금과 같은 연극이었고, 배우만 달랐다. [10.27]"]),
 (f"{W} and {P} laughing together while looking at an old family photo album on a living room floor, warm afternoon light", "m", [
  "기계는 바뀌어도, 사람이 바라는 것은 그대로입니다. 소식을 듣고, 밥을 먹고, 보고 싶은 얼굴을 보는 것.",
  "오늘 할 일. 낯선 새것 앞에서 막막할 때, 예전에 비슷하게 막막했다가 결국 익힌 것 하나를 떠올려 보십시오."]),

 # ── 4. 모자라면 도와줄 사람을 곁에 [7.5]
 ("c4", "c", ["넷째. 내 힘이 모자라면, 도와줄 사람을 곁에 두면 됩니다."]),
 (f"a young Korean woman in her twenties kindly pointing at a self-service kiosk screen while {P} watches and nods with a grateful smile, a bright cafe", "m", [
  "예를 들어 키오스크 앞에서 한참을 헤매다, 뒷사람에게 미안해 그냥 돌아 나온 적이 있으실지 모릅니다.",
  "그런데 뒤에 선 젊은이에게 이것 좀 알려 주겠느냐고 한마디만 했다면, 일 분이면 끝났을 일입니다.",
  "묻는 데 드는 것은 잠깐의 쑥스러움이지만, 묻지 않는 데 드는 것은 그날 하루의 기분입니다."]),
 (f"{EMP} reading a scroll alone at a campaign table inside a large leather command tent in the morning, wooden stools and a bronze brazier, a focused face", "e", [
  "황제는 일을 맡을 때마다 스스로에게 먼저 물었습니다.",
  "내 생각하는 힘이 이 일에 충분한가, 아닌가. 충분하면, 자연이 준 도구로 여기고 그 일에 쓴다. [7.5]",
  "충분하지 않으면, 더 잘할 수 있는 사람에게 맡기거나, 내가 할 수 있는 만큼 하되 도와줄 사람을 곁에 둔다. [7.5]"]),
 ("a group of Roman generals and advisers in tunics and cloaks gathered around a wooden table with a large map drawn on hide inside a command tent, one of them speaking while others listen, warm lamplight", "r", [
  "실제로 그는 전쟁이든 나랏일이든, 무엇을 하기 전에 가장 뛰어난 사람들과 먼저 의논했다고 『로마 황제 전기』는 전합니다.",
  "그리고 이런 말을 자주 했다고 합니다. 이토록 훌륭한 친구들이 나 한 사람의 뜻을 따르는 것보다, 내가 그 많은 친구의 뜻을 따르는 것이 더 옳다."]),
 (f"{P} sitting with his adult son at a dining table, the son showing him how to use an app on his phone, both smiling, warm evening light", "m", [
  "황제도 모르는 것은 물었습니다. 묻는 것은 약해서가 아니라, 일을 제대로 하려는 사람이 하는 일입니다.",
  "물어볼 가족이 곁에 없다면, 주민센터 직원에게 물어도 됩니다. 그것이 바로 그분들의 일입니다.",
  "오늘 할 일. 혼자 끙끙대던 것 하나를 골라, 오늘 누군가에게 알려 달라고 부탁해 보십시오. 고맙다는 말과 함께."]),

 # ── 5. 배우는 자리를 부끄러워하지 않는다 [7.12]
 ("c5", "c", ["다섯째. 배우는 자리를, 부끄러워하지 않습니다."]),
 (f"a bright community center classroom where several Korean people in their sixties and seventies sit at desks learning to use smartphones, a young instructor helping, {W} raising her hand with a shy smile", "m", [
  "예를 들어 주민센터의 스마트폰 교실. 신청은 해 놓고도, 이 나이에 거기 앉아 있는 모습이 부끄러워 결국 안 가는 분들이 있습니다."]),
 ("an elderly bald Greek man with a white beard, Socrates, sitting among a few young boys in a sunny ancient Athenian courtyard, holding a wooden lyre and learning to play it from a music teacher, the boys smiling", "r", [
  "아테네의 소크라테스는, 늙어서 리라라는 악기를 배우러 다녔습니다.",
  "아이들 틈에 섞여 앉아 배우자, 아이들이 웃었고, 그의 선생은 늙은이 선생이라는 놀림까지 받았다고, 플라톤이 기록했습니다.",
  "그래도 소크라테스는 개의치 않았고, 오히려 친구들에게 같이 배우러 가자고 권했습니다."]),
 (f"{EMP} standing upright in a simple stone courtyard in clear morning light, hands resting on a wooden railing, a dignified humble face", "e", [
  "황제는 아주 짧게 적었습니다.",
  "똑바로 서라. 아니면, 남의 손으로라도 바로 세워져라. [7.12]",
  "혼자 설 수 있으면 좋고, 그렇지 않으면 남이 세워 주는 손을 받아들이라는 말입니다. 어느 쪽이든, 바로 서는 것이 중요합니다."]),
 (f"{W} walking out of a community center building with a small notebook in her hand, a proud quiet smile, bright afternoon sun", "m", [
  "소크라테스가 아이들 틈에 앉았듯, 배우는 자리에서는 나이가 아니라 배우려는 마음이 자리를 차지합니다.",
  "배우는 모습이 부끄러운 것이 아니라, 모르는 채로 멈춰 서는 것이 아쉬운 일입니다.",
  "오늘 할 일. 망설이던 배움의 자리 하나에, 오늘 이름을 적어 보십시오."]),

 # ── 6. 하루에 하나면 충분하다 [9.29][7.29][6.17]
 ("c6", "c", ["여섯째. 하루에 하나, 작은 것 하나면 충분합니다."]),
 (f"{P} sitting at a desk at night, overwhelmed, with a smartphone, a tablet and a thick instruction booklet spread out in front of him, rubbing his forehead, warm desk lamp", "m", [
  "예를 들어 큰마음 먹고 앱 사용법을 한꺼번에 다 익히려다, 머리만 아프고 다 놓아 버린 밤.",
  "한꺼번에 다 하려는 마음이, 오히려 아무것도 못 하게 만듭니다.",
  "처음 자전거를 배울 때도, 페달과 핸들과 브레이크를 한꺼번에 익히지는 않았습니다."]),
 (f"{EMP} reading a scroll by a {LAMP} in a quiet stone room in the evening, a wool blanket over his shoulders, a patient calm face", "e", [
  "황제는 이렇게 적었습니다.",
  "할 수 있다면 스스로 움직여라. 누가 보는지 둘러보지 마라. 플라톤이 꿈꾼 완벽한 나라를 기대하지도 마라. [9.29]",
  "아주 작은 일 하나라도 잘되어 가면 그것으로 만족하고, 그것을 결코 작은 일로 여기지 마라. [9.29]"]),
 ("an elderly Roman statesman with short white hair and a stern weathered face, wearing a plain toga, sitting at a wooden table in a sunny ancient Roman study, carefully reading a Greek scroll with a young Greek tutor beside him", "r", [
  "로마의 대 카토는, 평생 그리스 학문을 탐탁지 않게 여기던 사람이었습니다.",
  "그런 그가 늙어서야 그리스어를 배우기 시작했다고, 키케로와 플루타르코스가 함께 전합니다.",
  "키케로의 글 속에서 카토는 말합니다. 나는 늙어서 그리스 글을 배웠다. 마치 오랜 목마름을 채우듯이."]),
 ("a single ancient Roman wax writing tablet with one neat line scratched on it and a bronze stylus resting beside it on a wooden table in soft morning sunlight" + NOP, "r", [
  "황제는 또 자신에게 짧게 일렀습니다. 상상을 지워라. 끌려다니는 줄을 끊어라. 지금 이 순간에 머물러라. [7.29]",
  "위에도 아래에도 사방에 원소들이 움직인다. 그러나 덕의 움직임은 그런 데 있지 않다. 거의 눈에 띄지 않는 길로, 즐겁게 제 길을 간다. [6.17]"]),
 (f"{P} showing his wife {W} a photo he just sent from his phone, both smiling, at a cozy kitchen table in the morning", "m", [
  "오늘은 사진 한 장 보내는 법 하나. 내일은 글자를 크게 하는 법 하나. 눈에 잘 띄지 않아도, 그렇게 길이 납니다.",
  "오늘 할 일. 새로 익히고 싶은 것을 딱 하나만 고르고, 오늘은 그 하나만 해 보십시오."]),

 # ── 7. 거센 불은 던져진 것으로 더 타오른다 [5.23][4.1][7.2]
 ("c7", "c", ["일곱째. 거센 불은, 던져진 것으로 더 높이 타오릅니다."]),
 ("a wide river flowing fast through a green valley in warm late afternoon light, sunlight glittering on the rippling water, smooth stones along the bank" + NOP, "n", [
  "황제는 흐르는 강을 보며 이렇게 적었습니다.",
  "있는 것과 생겨나는 것이, 얼마나 빨리 지나가 사라지는지 자주 생각하라. [5.23]",
  "실체는 끊임없이 흐르는 강과 같고, 그 움직임은 쉼 없이 바뀐다. 가만히 서 있는 것은 거의 없다. [5.23]"]),
 ("a bearded ancient Athenian statesman in his seventies, Solon, wearing a simple white himation, sitting on a stone bench under an olive tree and attentively reading a scroll, sunny ancient Greek agora in the background", "r", [
  "아테네에 법을 세운 솔론은, 노년에 이런 시구를 남겼다고 플루타르코스가 전합니다.",
  "나는 늘 많은 것을 배우며 늙어 간다.",
  "늙는다는 것이 배움을 멈추는 일이 아니라, 배움이 쌓여 가는 일이라는 뜻입니다."]),
 (f"{EMP} standing at the entrance of a leather army tent in a snowy frontier camp in pale winter morning light, a wool cloak over his shoulders, looking at the soldiers' campfires, a resolute calm face", "e", [
  "황제도 그랬습니다. 평생 궁정과 서재에서 지낸 그가, 쉰 가까운 나이에 북쪽 전선의 진영에서 겨울을 났습니다.",
  "명상록 2권 끝에는, 카르눈툼에서 라는 짧은 표시가 남아 있습니다. 낯선 전선에서, 그는 그렇게 배우며 적었습니다."]),
 ("a large bright bonfire blazing high in the night at an ancient Roman camp, a soldier tossing a bundle of dry branches into it, sparks rising, warm orange glow", "r", [
  "그리고 이렇게 적었습니다.",
  "우리 안의 다스리는 마음은, 자연을 따를 때 무슨 일이 닥치든 쉽게 맞추어 나아가며, 가로막는 것에서도 제 재료를 만든다. [4.1]",
  "작은 불은 던져진 것에 꺼지지만, 거센 불은 던져진 것을 금세 삼켜, 그것으로 더 높이 타오른다. [4.1]"]),
 (f"{W} and {P} walking together through a bright modern subway station, she checking the route on her phone and showing him, both smiling confidently", "m", [
  "변화는 우리를 꺼뜨리려고 던져지는 것이 아닙니다. 마음이 살아 있으면, 그것은 땔감이 됩니다.",
  "네 삶을 되찾는 일은 네 힘 안에 있다. 예전에 보던 대로, 사물을 다시 보라. [7.2]",
  "오늘 할 일. 요즘 나를 가장 막막하게 하는 변화 하나를 적고, 그 옆에 그것으로 배울 수 있는 것 하나를 적어 보십시오."]),

 # ── 정리
 ("a quiet ancient Roman courtyard at golden evening with a stone fountain, olive trees and long soft shadows" + NOP, "r", [
  "다시 짚어 보겠습니다. 첫째, 변하지 않고 이루어지는 일은 없습니다. 둘째, 세상은 새로워지려고 바뀝니다.",
  "셋째, 새것도 알고 보면 낯익은 것입니다. 넷째, 힘이 모자라면 도와줄 사람을 곁에 두면 됩니다.",
  "다섯째, 배우는 자리를 부끄러워하지 않습니다. 여섯째, 하루에 작은 것 하나면 충분합니다.",
  "일곱째, 거센 불은 던져진 것으로 더 높이 타오릅니다."]),
 # ── 맺음
 (f"{EMP} standing on a riverbank at sunrise, watching the flowing water with a gentle calm face, wind in his red cloak", "e", [
  "세상을 다 따라잡을 필요는 없습니다. 나에게 필요한 만큼만, 내 걸음으로 가면 됩니다.",
  "묻는 것을 부끄러워하지 않고, 하루에 하나씩 익히다 보면, 낯선 세상도 어느새 내 세상이 됩니다.",
  "강물은 바뀌어도, 강가에 선 나는 오늘도 배울 수 있습니다.",
  "매일 밤, 황제처럼 생각하라."]),
]

# 썸네일 전용 새 장면(황제 얼굴 0장) — 구도·빛 서로 다르게: t1 낮·왼쪽 인물 허리 위 / t2 노을·강물 클로즈업 / t3 새벽·넓은 시장 전경
THUMBS = {
 "lf9t_1": f"{P}, seen from the side at waist height on the left third of the frame, standing in front of a tall self-service ordering kiosk in a bright modern restaurant at midday, "
           "his finger hesitating near the screen, a lost uncertain face, bright clean daylight, the right side of the frame is a softly blurred bright wall. " + MODERN,
 "lf9t_2": "extreme close-up of fast clear river water rushing over smooth round stones, the surface glittering with orange and gold sunset light, tiny splashes frozen in motion, "
           "dark shadows at the top of the frame. Timeless nature. No buildings, no modern objects, no text, no letters, no logos." + NOP,
 "lf9t_3": "wide view of an ancient Roman street market opening at dawn: merchants in wool tunics setting up wooden stalls with baskets of fruit, bread and clay jars along a stone-paved street, "
           "pale blue and soft pink dawn sky, the first golden sunlight touching the tops of brick buildings, people small in the frame. Ancient Roman setting only. No modern objects, no glass, no text, no letters, no logos.",
}

# 줄이 많은 장면은 뒤쪽 줄에 두 번째 그림을 붙인다(목록형 45~60장). {장면 번호: (나눌 줄 위치, 장면, 종류)}
ALT = {
 2: (2, "a Roman frontier fort with wooden palisade walls beside a wide river at dawn, soldiers in brown wool cloaks on the walkway, mist over the water", "r"),
 5: (2, "a clean ancient Roman bath hall with a warm steaming pool, stone columns and soft daylight from small high openings" + NOP, "r"),
 7: (2, "a clear river flowing over pebbles in bright sunlight, close view of the moving water and ripples" + NOP, "n"),
 8: (2, "a bright Korean bank lobby corner with two ATM machines and a potted plant, soft daylight, screens not readable" + NOP, "m"),
 12: (2, "a young bearded Roman man with curly golden-brown hair in a purple-bordered toga standing proudly in a bright marble hall, seen from a slight distance", "r"),
 14: (2, "a bright modern Korean electronics store aisle with tablets and phones on display tables, warm light, screens not readable" + NOP, "m"),
 16: (2, "an old beige desktop computer with a bulky monitor on a wooden desk in a sunny room, nostalgic mood, screen not readable" + NOP, "m"),
 18: (2, "an ancient Roman theatre stage with painted wooden scenery and empty stone seats in warm afternoon light" + NOP, "r"),
 21: (2, "close-up of a young hand and an older hand together pointing at a self-service kiosk screen in a bright cafe, screen not readable" + NOP.replace("Empty scene with no people at all", "Only hands visible"), "m"),
 23: (1, "a Roman officer in a bronze helmet and red cloak nodding while listening at a council table in a leather tent, warm lamplight", "r"),
 24: (2, "a bright Korean community service center lobby with a friendly staff counter and waiting chairs, soft daylight" + NOP, "m"),
 27: (1, "close-up of an old man's wrinkled hands holding a wooden lyre while a small boy's hand shows him where to place his fingers, sunny ancient Greek courtyard. Only hands visible", "r"),
 29: (2, f"{W} sitting in a classroom chair with a smartphone and a notebook, carefully writing down steps, a bright focused face", "m"),
 31: (2, "a child's bicycle leaning against a tree in a sunny Korean apartment park in the morning" + NOP, "m"),
 32: (2, "a sunny ancient Roman library room with wooden shelves of rolled scrolls and a reading table" + NOP, "r"),
 33: (2, "close-up of old weathered hands slowly unrolling a papyrus scroll on a wooden table in warm sunlight, the writing blurred and unreadable. Only hands visible", "r"),
 37: (2, "a gentle mountain stream flowing between mossy rocks in a green forest in soft daylight" + NOP, "n"),
 38: (2, "an ancient Greek agora at noon with stone stoas, olive trees and citizens walking in plain cloaks, seen from a distance", "r"),
 39: (1, "a snowy Roman frontier camp by a wide river in pale winter morning light, rows of leather tents and smoke from campfires", "r"),
 40: (2, "close-up of glowing logs and tall flames of a campfire at night with sparks rising into the dark sky" + NOP, "n"),
 41: (2, f"{P} writing two short lines in a small notebook at a cafe table by a sunny window, a calm determined face", "m"),
 42: (2, "an ancient Roman road of large grey paving stones lined with umbrella pines at golden evening light" + NOP, "r"),
 43: (2, "the sun rising over a wide calm river valley, golden rays spreading over the water and the hills" + NOP, "n"),
}
# 12/9 격자 점검: 가짜 한글 간판(s_24b) · 돌판처럼 보이는 밀랍판과 펜 같은 철필(s_34) → 다시 만든다(lf9r_)
REDO = {
 "lf9s_24b": "a bright Korean community service center lobby with a long wooden staff counter, two friendly staff members at computers seen from a distance, rows of grey waiting chairs, soft daylight, plain blank walls with no signs, no lettering anywhere",
 "lf9s_34": "a single ancient Roman wooden-framed wax writing tablet with a dark honey-coloured wax surface and one short scratched line, a thin pointed bronze stylus with a flat end lying beside it on a rough wooden table, soft morning sunlight. No pens, no paper" + NOP,
}
CROP = {}
SRC_RE = re.compile(r"\s*\[([^\]]+)\]\s*$")


def prompt_of(scene, kind):
    if kind == "e": return EMP_ID + " " + scene + ". " + ROMAN
    return scene + ". " + {"r": ROMAN, "n": NATURE, "m": MODERN}[kind]


def rows():
    out = []; n = 0
    for g, (scene, kind, lines) in enumerate(G, 1):
        if kind == "c": img = scene
        else:
            img = f"lf9{'e' if kind == 'e' else 's'}_{g:02d}"
            if img in REDO: img, scene = "lf9r_" + img.split("_", 1)[1], REDO[img]
        for i, t in enumerate(lines):
            n += 1; gg, im, sc, kd = g * 10, img, scene, kind
            if g in ALT and i >= ALT[g][0]:
                _, sc, kd = ALT[g]; gg = g * 10 + 1; im = f"lf9{'e' if kd == 'e' else 's'}_{g:02d}b"
                if im in REDO: im, sc = "lf9r_" + im.split("_", 1)[1], REDO[im]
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
    T_ = [{"id": k, "kind": "image", "endpoint": "z-image/turbo", "raw_prompt": True, "body": {"prompt": v, "aspect_ratio": "16:9"}} for k, v in THUMBS.items()]
    return E_, S_, T_


def gen():
    E_, S_, T_ = jobs(); R_ = rows(); gd = os.path.join(ROOT, "scripts/side/gen")
    if len(sys.argv) > 2 and sys.argv[2] == "redo":
        J = [j for j in E_ + S_ + T_ if j["id"].startswith("lf9r_")]
        json.dump(J, open(os.path.join(gd, f"EDL261209-lf09{sys.argv[3] if len(sys.argv) > 3 else 'r'}.json"), "w"), ensure_ascii=False, indent=1)
        print(f"다시 만들 그림 {len(J)}장"); return
    if len(sys.argv) <= 2 or sys.argv[2] == "img":
        json.dump(E_, open(os.path.join(gd, "EDL261209-lf09e.json"), "w"), ensure_ascii=False, indent=1)
        json.dump(S_ + T_, open(os.path.join(gd, "EDL261209-lf09s.json"), "w"), ensure_ascii=False, indent=1)
    if len(sys.argv) <= 2 or sys.argv[2] == "voice":
        V = []
        for r in R_:
            rt = r["k"] in RETAKE
            V.append({"name": r["k"], "id": EMPV, "line": r["text"], "emotion": "tonedown",
                      "tempo": 0.9 if rt else TEMPO, **({"take": RETAKE[r["k"]]} if rt else {})})
        json.dump({"requested": "2026-12-09T09:30", "note": "lf09 세상이 빨리 변할 때 7가지 · 황제 명일 0.86", "tag": TAG, "keep": True,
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
         "id": "edl_lf09", "voice_dir": f"social/side/voice_samples/{TAG}", "voice_files": vf, "subs": subs,
         "monologue_voices": [r["k"] for r in R_], "music": mus, "shots": shots, "cast_voices": []}
    json.dump(S, open(os.path.join(HERE, "spec_lf09.json"), "w"), ensure_ascii=False, indent=1)
    print(f"장면 {n}개")


if __name__ == "__main__":
    {"gen": gen, "spec": spec}[sys.argv[1]]()
