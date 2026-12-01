"""롱폼 형식 실험 A — 위로 독백형 (lf03) 「【99%가 모릅니다】 걱정을 멈추는 순간 인생이 풀리는 이유 | 명상록」
11/30 대표: "기적의 마음(쇼펜하우어) 느낌으로", "다양한 형태를 5편 다르게 시도, 매일 1편" → 계획 LONGFORM-5FORMAT-PLAN-2026-11-30 의 A.
벤치마크: @기적의마음 「"어떻게든 된다"는 최강의 진리」 — 0초부터 2인칭 위로 독백, 권위자 소개, 짧은 인사, 본문, 잠들기 전 습관, 따뜻한 웹툰풍 삽화.
우리 규칙: 인용은 원전대로(권·절 화면 표기), 건강·돈에 대한 과장 약속 금지, 출처 틀린 인용 금지(에픽테토스·세네카는 이름을 밝힌다).
화면: 실사 시네마틱 그림(밝고 따뜻하게) 한 줄에 한 장, 천천히 확대·축소. 인트로·카드 없음. 목소리: 명일(황제) 0.92.

저장소 루트에서:
  python3 scripts/side/ed_long/lf03.py gen    → scripts/side/gen/EDL261130-lf03.json(그림) + voices_req.json(tag lf03)
  python3 scripts/side/ed_long/lf03.py spec   → spec_lf03.json
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
TAG = "lf03"
VOICE = "tc_62d66c2d1523be99355fda02"   # 명일(황제)
RETAKE = {"a046": 2, "a139": 2}   # 12/1 0.86 에서 음성 관문 불통과 → 새 테이크, 이 두 줄만 0.9
TEMPO = 0.86   # 12/1 01:43 대표 "이번 편부터 늦추자" (0.9 → 0.86, 줄 사이 쉼 0.8 → 1.3초)
TITLE = "【99%가 모릅니다】 걱정을 멈추는 순간 인생이 풀리는 이유 | 명상록"

# 11/30 22:31 대표: "애니메이션으로 하란 적은 없는데, 이미지가 너무 안 맞지 않아?" → 웹툰풍 폐기, 실사 시네마틱(lf01 계열)로.
# 다만 "너무 어둡다"는 지인 피드백(11/29)에 맞춰 lf01보다 밝고 따뜻하게.
STYLE = ("Photorealistic cinematic film still, warm soft natural light, gentle amber and cream tones, clear faces, medium contrast, "
         "not dark, shallow depth of field, 35mm film look with subtle grain, horizontal 16:9, subject in the middle of the frame. "
         "No text, no letters, no readable screens, no logos.")
M = "Marcus Aurelius, a Roman emperor about 58 with short curly grey hair and a full curly grey beard, gentle tired eyes, cream wool tunic and dark red cloak"
P = "a tired Korean man about 55 with greying temples, forehead wrinkles and worried eyebrows, beige knit sweater"
W = "a Korean woman about 58 with a short permed bob, soft wrinkles, worried kind face, lavender cardigan"
R = "Roman emperor Marcus Aurelius, short curly grey beard, writing on a scroll by an oil lamp inside a military leather tent at night"

# (장면 영어 묘사, 낭독 글) — 한 줄 = 그림 한 장 = 녹음 한 줄. 출처는 [권.절] 로 적고 화면 위에 표기한다.
L = [
 # 들어가며 — 2인칭 위로
 (f"{M} looks warmly at the viewer and smiles gently, cozy study with bookshelves, afternoon light", "괜찮습니다. 정말로, 다 괜찮아질 겁니다."),
 (f"{W} lies awake in bed at night staring at the ceiling, dim bedside lamp, phone glowing", "지금 당신을 잠 못 들게 하는 그 걱정. 그 일은 아직 일어나지 않았습니다."),
 (f"{P} sits on the edge of his bed at night, head in his hands, a small lamp on", "그런데도 당신은 오늘 밤에도 그 일을 머릿속에서 몇 번이고 미리 겪고 있습니다."),
 (f"{W} at a kitchen table, untouched bowl of rice, staring out the window blankly", "일어나지도 않은 일 때문에, 오늘의 잠과 오늘의 밥맛과 오늘의 웃음을 먼저 내어주고 있는 겁니다."),
 (f"wide view of an ancient Roman legion camp at dusk on a misty frontier river, many tents and campfires", "이천 년 전, 한 남자도 그랬습니다."),
 (f"{M} in a purple imperial cloak standing on a Roman palace balcony overlooking a vast city at sunset", "그는 그 시대 가장 넓은 나라를 다스린 로마의 황제였습니다. 마르쿠스 아우렐리우스."),
 (f"Roman soldiers marching through a cold northern forest in rain, banners, tired faces", "그가 황제였던 내내 국경에서는 전쟁이 끊이지 않았습니다."),
 (f"a quiet Roman street with closed doors and mourning families, smoke from distant fires, somber mood", "역병이 돌아 수많은 백성이 쓰러졌고, 가장 믿었던 장군은 반란을 일으켰습니다."),
 (f"{M} sitting alone beside a small empty child's bed, holding a tiny wooden toy horse, grieving quietly", "그는 여러 아이를 먼저 떠나보내야 했던 아버지이기도 했습니다."),
 (f"{R}", "누구보다 걱정할 일이 많았던 사람. 그런데 그는 전쟁터의 막사에서, 밤마다 자기 자신에게 짧은 글을 썼습니다."),
 (f"close-up of an old parchment scroll covered with handwritten Greek letters lit by an oil lamp, quill resting on it", "남에게 보이려고 쓴 글이 아니었습니다. 흔들리는 자기 마음을 붙잡기 위해 쓴 글이었습니다."),
 (f"an old leather-bound book on a wooden desk beside a window, warm light, a cup of tea", "그 글이 지금 우리가 명상록이라고 부르는 책입니다."),
 (f"{M} sits at a wooden table in a cozy study and gently welcomes {P}, who is just sitting down", "오늘 이 이야기를 찾아와 주셔서 고맙습니다."),
 (f"{M} speaks sincerely across the table, {P} listens closely", "지금부터 들려 드릴 이야기는 잠깐 듣기 좋은 위로가 아닙니다."),
 (f"{R}, looking up thoughtfully from the scroll", "걱정에 하루를 통째로 내어주며 살았던 한 황제가, 그 걱정을 내려놓기 위해 평생 붙들었던 생각들입니다."),
 (f"{W} in bed, her face slightly softer, lamp light, a calm night", "끝까지 들으시면, 오늘 밤은 조금 다르게 잠드실 수 있을 겁니다."),
 # 1. 걱정은 아직 오지 않은 일을 미리 겪는 것 [7.8][8.36]
 (f"{R}", "마르쿠스는 이렇게 썼습니다. 앞날의 일로 마음을 어지럽히지 마라. [7.8]"),
 (f"{M} taps his temple gently while explaining to {P} at the table", "필요하다면 그 일이 닥쳤을 때, 지금 쓰고 있는 바로 그 이성을 가지고 맞서면 된다."),
 (f"{P} on a crowded subway at night, staring at his reflection in the dark window, anxious", "생각해 보면 우리는 늘 두 번 아픕니다. 한 번은 걱정하면서, 또 한 번은 그 일이 실제로 일어났을 때."),
 (f"{P} lying awake, many faint thought clouds above his head drawn as grey scribbles", "그런데 밤새 했던 걱정 가운데 많은 것은 끝내 일어나지 않습니다."),
 (f"{P} at dawn looking out a window, tired, realizing something, soft morning light", "그러면 우리는 일어나지도 않은 일 때문에, 혼자서 한 번 더 아팠던 셈입니다."),
 (f"{M} walking slowly along a quiet path with {P}, explaining calmly", "마르쿠스는 또 이렇게 썼습니다. 네 삶 전체를 한꺼번에 떠올리며 괴로워하지 마라. [8.36]"),
 (f"{P} staring at a towering pile of heavy boxes labeled with nothing, looking small and overwhelmed", "앞으로 닥칠지 모를 온갖 괴로움을 한데 모아 놓고 바라보지 마라."),
 (f"{M} picks up a single small box from the pile and hands it to {P}", "대신 지금 눈앞의 일 하나하나에 이렇게 물어라. 이 일에 정말 견딜 수 없는 것이 무엇인가."),
 (f"{P} holding the single small box, surprised that it is light", "그러면 부끄러워질 것이다. 너를 짓누르는 것은 미래도 과거도 아니고, 언제나 지금 이 순간뿐이다."),
 (f"{W} at a bank counter looking at a pension document with a worried face", "노후가 걱정되십니까."),
 (f"{W} looking at a family photo of her grown son on the fridge, worried", "자식이 걱정되십니까."),
 (f"{P} sitting in a clinic waiting room holding a paper envelope, nervous", "몸이 걱정되십니까."),
 (f"{P} trying to carry many heavy bags at once on a staircase, struggling", "그 걱정을 한꺼번에 끌어안으면, 누구라도 무너집니다."),
 (f"{P} carrying just one bag easily up the stairs, steady steps", "하지만 오늘 하루치만 떼어 들여다보면, 오늘 당신이 끝내 견디지 못할 일은 생각보다 많지 않습니다."),
 (f"{W} sitting up in bed with a hand on her chest, taking a calm breath, night", "걱정이 밀려올 때는 스스로에게 한 가지만 물어보십시오. 지금, 이 순간, 나는 괜찮은가."),
 (f"{W} lying down peacefully, eyes closed, moonlight through the curtain", "대부분의 밤에, 대답은 괜찮다, 입니다."),
 # 2. 괴로움은 일이 아니라 생각에서 온다 [8.47][4.7] + 에픽테토스
 (f"young Marcus Aurelius as a student receiving a scroll from his elderly bearded teacher in a Roman garden", "마르쿠스가 젊은 시절 스승에게서 건네받아 평생 곁에 둔 책이 있습니다."),
 (f"an old Greek philosopher with a limp and a walking stick teaching a small group in a plain stone room", "노예 출신의 철학자, 에픽테토스의 말을 제자가 받아 적은 책이었습니다."),
 (f"close-up of an old scroll in warm lamp light, a hand resting on it", "그 책에는 이런 문장이 있습니다. 사람을 괴롭히는 것은 일 그 자체가 아니라, 그 일에 대한 생각이다."),
 (f"{R}, underlining a line on the scroll", "마르쿠스는 이 생각을 자기 글에서 몇 번이고 되새겼습니다."),
 (f"{M} gently explaining to {P} at the table, both cups of tea steaming", "바깥의 어떤 일 때문에 괴롭다면, 너를 괴롭히는 것은 그 일이 아니라 그 일에 대한 너의 판단이다. [8.47]"),
 (f"{M} lifts an open hand as if releasing something, {P} watches", "그리고 그 판단은, 지금 당장 지울 수 있다."),
 (f"a man frowning under a bus stop roof in heavy rain without an umbrella, splashing cars", "같은 비가 내려도 어떤 사람은 우산이 없다고 짜증을 냅니다."),
 (f"{W} sitting by a rainy window at home, brewing a cup of tea, peaceful smile", "어떤 사람은 창밖을 보며 차를 끓입니다."),
 (f"close-up of raindrops on a window, soft warm interior light behind", "비는 똑같습니다. 다른 것은 비를 바라보는 마음입니다."),
 (f"{R}", "해를 입었다는 생각을 버려라. 그러면 해를 입었다는 느낌도 사라진다. 그 느낌이 사라지면, 해도 사라진다. [4.7]"),
 (f"{P} looks doubtful and slightly hurt, arms crossed, at the table across from {M}", "이 말이 처음에는 차갑게 들릴 수 있습니다. 아픈 걸 아프지 않다고 우기라는 말처럼요."),
 (f"{M} shakes his head kindly and places a hand on {P}'s shoulder", "하지만 그런 뜻이 아닙니다. 일은 일어났지만, 거기에 이야기를 덧붙이는 것은 우리 자신이라는 뜻입니다."),
 (f"{P} at night surrounded by dark swirling thought shapes, looking small", "나는 왜 이렇게 운이 없을까. 이러다 다 잃으면 어떡하지. 다 내 잘못이야."),
 (f"{P} hunched over under the weight of an invisible burden on a city street", "이런 이야기들이, 일어난 일보다 더 무겁게 우리를 짓누릅니다."),
 (f"{M} draws a vertical line down the middle of a sheet of paper on the table, {P} watches", "그러니 걱정이 커질 때는, 일어난 사실과 내가 덧붙인 이야기를 나누어 보십시오."),
 (f"{P} writing on a sheet of paper divided into two columns at a kitchen table at night, pen in hand", "종이에 적어 보셔도 좋습니다. 왼쪽에는 일어난 일. 오른쪽에는 내가 덧붙인 생각."),
 (f"close-up of the paper with a short left column and a very long right column of scribbles", "대부분의 무게는 오른쪽에 있다는 걸 알게 되실 겁니다."),
 (f"{P} smiling slightly as he crosses out the long right column with a pen", "그리고 오른쪽은, 당신이 지울 수 있는 쪽입니다."),
 # 3. 내 손에 있는 것과 없는 것 [엥케이리디온 1][10.3]
 (f"the old Greek philosopher with a walking stick holding up two open hands, one full and one empty", "에픽테토스의 책은 이런 문장으로 시작합니다. 세상에는 우리 손에 달린 것이 있고, 우리 손에 달리지 않은 것이 있다."),
 (f"{M} holding his own hand over his heart, speaking to {P}", "우리 손에 달린 것은 우리의 생각, 우리의 선택, 무엇을 바라고 무엇을 피할지입니다."),
 (f"{M} gestures toward the window where clouds, a city and people are seen", "우리 손에 달리지 않은 것은 몸과 재산, 남들의 평판, 그리고 지위입니다."),
 (f"{P} reaching out with both arms trying to grab drifting clouds, frustrated", "걱정의 대부분은 손에 달리지 않은 것을 붙잡으려는 데서 시작됩니다."),
 (f"{W} on the phone with a worried face, looking at a photo of her adult daughter", "다 큰 자식의 인생."),
 (f"{P} in an office meeting room, managers deciding while he waits outside the glass door", "회사의 결정."),
 (f"{W} looking out at a grey cloudy sky from an apartment balcony", "내일의 날씨, 남의 마음."),
 (f"{P} awake at 3 a.m., clock glowing, staring into darkness", "아무리 밤을 새워 걱정해도, 그것은 당신의 손 밖에 있습니다."),
 (f"{M} on a throne in a grand Roman hall with senators, looking heavy-hearted", "마르쿠스는 황제였습니다. 세상에서 가장 많은 것을 손에 쥔 사람이었죠."),
 (f"{M} standing alone in a dark corridor of the palace looking out at a plague-stricken city", "그런데도 그는 자기 손으로 어쩔 수 없는 일이 얼마나 많은지 누구보다 잘 알았습니다. 역병도, 전쟁도, 아이들의 목숨도."),
 (f"{M} at dawn reading petitions at a desk, attentive and calm", "그래서 그는 손에 달린 일에만 온 힘을 쏟았습니다."),
 (f"{M} kindly listening to an ordinary Roman citizen in a courtyard", "오늘 해야 할 일을 하고, 오늘 만나는 사람에게 바르게 대하고, 오늘 자기 마음을 지키는 일."),
 (f"{R}", "일어나는 모든 일은 네가 견딜 수 있게 타고난 것이거나, 그렇지 않은 것이다. [10.3]"),
 (f"{M} smiling encouragingly at {P} across the table", "견딜 수 있는 일이라면, 불평하지 말고 타고난 대로 견뎌라."),
 (f"{P} watering plants on his balcony with care in the morning", "손에 달린 것에는 최선을 다하고, 손에 달리지 않은 것은 내려놓는다."),
 (f"{P} letting go of a balloon that floats up into a blue sky, relieved face", "이것은 포기가 아닙니다. 내 힘을 쓸 곳에 정확히 쓰는 것입니다."),
 (f"{W} in bed at night, eyes open, gently asking herself, hand on blanket", "오늘 밤 걱정이 떠오르면, 한 번만 물어보십시오. 이것은 내 손에 있는가."),
 (f"{W} writing one short line in a small notebook on the nightstand, then closing it", "손에 있다면, 내일 아침에 할 일 하나만 정해 두고 잠드십시오."),
 (f"{W} turning off the bedside lamp with a calm face", "손에 없다면, 그냥 내려놓고 잠드십시오. 그것은 오늘 밤 당신이 짊어질 짐이 아닙니다."),
 # 4. 지금 이 순간만 [2.14][2.5]
 (f"{R}", "마르쿠스는 이렇게 썼습니다. 삼천 년을 살든 삼만 년을 살든 기억하라. [2.14]"),
 (f"{M} speaking softly by a fireplace, {P} listening", "누구도 지금 살고 있는 삶 말고 다른 삶을 잃지 않는다."),
 (f"an hourglass on a table with sand falling, warm light", "지나간 것과 오지 않은 것은 잃을 수 없다. 갖고 있지 않은 것을 어떻게 빼앗기겠는가."),
 (f"{P} sitting on a park bench in sunlight, noticing the present moment, leaves falling", "우리가 가진 것은 오직 지금 이 순간뿐입니다."),
 (f"{P} being pulled forward by a rope toward a foggy road ahead", "걱정은 언제나 마음을 앞으로 끌고 갑니다."),
 (f"{P} looking back over his shoulder at a road behind him full of old photos", "후회는 언제나 마음을 뒤로 끌고 갑니다."),
 (f"an empty park bench in afternoon sun with a cup of tea going cold", "그러는 동안 정작 지금 이 순간은, 아무도 살아 주지 않은 채 지나가 버립니다."),
 (f"{W} holding a teacup but staring at her phone calendar, distracted", "차 한 잔을 마시면서도 내일 일을 생각하고,"),
 (f"{W} holding her small grandchild on her lap but looking away, lost in thought", "손주를 안고 있으면서도 지난 일을 곱씹습니다."),
 (f"{R}, writing carefully", "마르쿠스는 자신에게 몇 번이고 일렀습니다. 지금 손에 든 일을, 삶의 마지막 일처럼 정성껏 하라. [2.5]"),
 (f"{P} eating a simple meal slowly at a small table, savoring it", "밥을 먹을 때는 밥을 먹고,"),
 (f"{P} walking along a riverside path in morning light, breathing in", "걸을 때는 걷고,"),
 (f"{W} listening attentively to an old friend at a cafe, warm smile", "사람을 만날 때는 그 사람만 보는 것."),
 (f"{M} nodding to {P} with a gentle smile at the table", "이렇게 단순한 것이, 걱정을 이기는 가장 오래된 방법입니다."),
 (f"{W} sitting on her bed with eyes closed, breathing in deeply, soft lamp light", "지금 이 이야기를 들으시는 동안, 숨을 한 번 깊게 들이쉬어 보십시오."),
 (f"{W} exhaling slowly, shoulders relaxing, peaceful", "그리고, 천천히 내쉬어 보십시오."),
 (f"{W} smiling softly in bed, moonlight, calm room", "지금 이 순간, 당신은 숨을 쉬고 있고, 무사히 여기 있습니다. 그것으로 충분합니다."),
 # 7. 남의 시선에 대한 걱정 [12.4][4.18]
 (f"{W} getting ready in front of a mirror, worried about how she looks, wedding invitation on the dresser", "걱정 가운데 아주 많은 것이, 사실은 남의 눈에 대한 걱정입니다."),
 (f"{P} at a family gathering table, forcing a smile while relatives talk", "저 사람이 나를 어떻게 볼까. 내 나이에 이러면 우습지 않을까. 체면이 서야 할 텐데."),
 (f"{R}", "마르쿠스는 이렇게 썼습니다. 나는 자주 이상하게 여겼다. [12.4]"),
 (f"{M} speaking to {P} with a wry, gentle smile", "사람은 누구나 다른 누구보다 자기 자신을 사랑하면서, 자신에 대한 자기 생각보다 남들의 생각을 더 무겁게 여긴다."),
 (f"{M} standing before a crowd of Roman senators who whisper among themselves", "황제였던 그도 그랬습니다. 원로원의 평가, 백성의 소문, 훗날 역사가 자신을 어떻게 적을지."),
 (f"{R}, calm and focused", "그래서 그는 자신에게 이렇게 일렀습니다. 이웃이 무엇을 말하고 무엇을 생각하는지 보지 않는 사람은, 얼마나 많은 시간을 얻는가. [4.18]"),
 (f"many people on a busy city crosswalk, each absorbed in their own phones and thoughts", "생각해 보십시오. 당신이 신경 쓰는 그 사람들은, 지금 이 순간 당신을 생각하고 있지 않습니다."),
 (f"several middle-aged people each sitting alone with their own worries in separate apartment windows at night", "그들도 자기 걱정을 하느라 바쁩니다. 자기 노후, 자기 자식, 자기 몸."),
 (f"{P} standing outside a stranger's house holding a suitcase, looking lost", "남의 눈을 의식하며 사는 삶은, 남의 마음속에 세 들어 사는 것과 같습니다."),
 (f"{P} walking up the path to his own small warm-lit home, relieved", "이제 그 방에서 나와, 당신 자신의 집으로 돌아오십시오."),
 (f"{M} nodding at {P}, hand resting on the table", "남이 나를 어떻게 볼지는 내 손에 있지 않습니다. 내가 오늘 어떻게 살지는, 내 손에 있습니다."),
 # 8. 몸이 아플 때 [7.64]
 (f"{W} sitting on the sofa with a hot water bottle, uncomfortable, worried", "몸이 아플 때, 걱정은 더 커집니다."),
 (f"{M} wrapped in a blanket by a brazier in a tent, pale and tired but writing", "마르쿠스는 평생 몸이 약했습니다. 가슴과 배가 자주 아팠고, 잠을 잘 이루지 못했다고 전해집니다."),
 (f"{R}, wincing slightly but steady", "그런 그가 아플 때마다 되새긴 말이 있습니다. 고통은 견딜 수 없는 것도 아니고, 영원한 것도 아니다. [7.64]"),
 (f"{M} speaking softly to {P}, one hand raised to make a point", "네가 그 한계를 기억하고, 거기에 상상을 덧붙이지 않는다면."),
 (f"{P} at night searching symptoms on his phone, anxious face lit by the screen", "아픔 그 자체보다 우리를 더 아프게 하는 것은 상상입니다. 이러다 더 나빠지면 어떡하지. 큰 병이면 어떡하지."),
 (f"{W} talking with a kind doctor in a bright clinic, nodding", "물론 아플 때는 병원을 찾고, 해야 할 일을 해야 합니다. 그것은 내 손에 있는 일입니다."),
 (f"{W} waiting on a bench in a hospital corridor holding a number ticket", "그러나 결과를 기다리는 밤까지, 상상으로 몇 배 더 아프게 만들 필요는 없습니다."),
 (f"{W} resting in bed with a calm face, a glass of water on the nightstand", "오늘의 아픔은, 오늘만큼만 아프면 됩니다."),
 # 9. 잃을까 봐 두려울 때 [9.40]
 (f"{W} looking at a framed photo of her family with a tender, anxious face", "가장 깊은 걱정은, 사랑하는 사람을 잃을까 하는 걱정입니다."),
 (f"{M} standing at a window at dusk, thinking of his children, quiet sorrow", "마르쿠스는 그 걱정을 누구보다 잘 알았습니다."),
 (f"{R}", "그는 이렇게 썼습니다. 어떤 사람은 이렇게 기도한다. 내 아이를 잃지 않게 해 주소서. [9.40]"),
 (f"{M} looking gently at {W} across the table", "너는 이렇게 기도하라. 아이를 잃을까 두려워하지 않게 해 주소서."),
 (f"{W} holding her adult daughter's hand on a sofa, both smiling softly", "사랑하는 사람을 지키고 싶은 마음은 당연합니다. 그러나 잃을까 두려워하는 마음은, 지금 함께 있는 시간을 조금씩 갉아먹습니다."),
 (f"{P} calling his elderly mother on the phone from a quiet bench, warm smile", "걱정하는 대신, 오늘 한 번 더 안부를 물어 주십시오."),
 (f"{W} and her husband holding hands on an evening walk", "오늘 한 번 더, 그 손을 잡아 주십시오. 그것이 걱정을 사랑으로 바꾸는 방법입니다."),
 # 5. 잠들기 전 — 세네카의 하루 돌아보기, 고마움 [분노에 대하여 3.36][4.3][1권]
 (f"Roman philosopher Seneca, a balding older man with a short beard, in a Roman house at night as servants put out the lamps", "이번에는 마르쿠스보다 조금 앞서 살았던 로마의 철학자, 세네카의 이야기를 하나 들려 드리겠습니다."),
 (f"Seneca sitting quietly in a dark room with only one small oil lamp, reflecting", "세네카는 매일 밤 등불이 꺼지고 집안이 조용해지면, 하루를 처음부터 다시 돌아보았다고 썼습니다."),
 (f"Seneca with eyes closed, calm face, moonlight on the floor", "오늘 나는 어떤 나쁜 습관을 고쳤는가. 어떤 잘못을 이겨냈는가. 어디에서 조금 더 나아졌는가."),
 (f"Seneca sleeping peacefully on a Roman couch, moonlight", "그리고 이렇게 덧붙였습니다. 이렇게 자신을 돌아본 뒤에 오는 잠은, 얼마나 깊고 평온한가."),
 (f"{M} speaking kindly to {P}, shaking his head as if saying not to scold yourself", "중요한 것은, 그가 자신을 꾸짖으려고 하루를 돌아본 것이 아니라는 점입니다."),
 (f"{P} in bed with a small gentle smile, eyes half closed", "오늘은 여기서 실수했구나. 다음엔 이렇게 하자. 그리고 이제는, 쉬자."),
 (f"a tidy bedroom at night, folded clothes, a closed notebook, calm moonlight", "하루를 이렇게 정리하고 나면, 걱정이 밤새 머릿속을 돌아다닐 자리가 없어집니다."),
 (f"a beautiful quiet seaside at sunset and mountains in the distance, a lone traveler", "마르쿠스도 비슷한 말을 남겼습니다. 사람들은 쉴 곳을 찾아 바닷가로, 산으로 가지만, [4.3]"),
 (f"{M} sitting cross-legged with eyes closed in a quiet garden, serene", "너는 원할 때 언제든, 네 안으로 물러날 수 있다."),
 (f"a small cozy candlelit room with a single chair by a window, very quiet", "사람이 물러날 곳 가운데, 자기 영혼보다 조용하고 한가로운 곳은 없다."),
 (f"{W} sitting in bed with a warm cup of tea before sleep, peaceful", "잠들기 전 몇 분은, 그 안쪽 방으로 물러나는 시간입니다."),
 (f"{M} writing a long list on a scroll with a fond smile, warm lamp", "명상록의 첫 권은, 통째로 고마운 사람들의 목록입니다. [1권]"),
 (f"a gentle Roman grandfather teaching a small boy in a garden, warm sunlight", "할아버지에게서는 온화함을 배웠고,"),
 (f"a kind Roman mother serving a simple meal to her son at a modest table", "어머니에게서는 소박하게 사는 법을 배웠다고, 그는 한 사람 한 사람 고마움을 적었습니다."),
 (f"{W} in bed counting on her fingers with a small smile, lamp light", "오늘 하루 고마웠던 일 세 가지를 떠올려 보십시오. 아주 작은 것이라도 괜찮습니다."),
 (f"three small warm vignettes floating like memories: a warm meal, a phone call with family, sunlight on a balcony plant", "따뜻한 밥 한 끼. 안부를 물어 온 전화 한 통. 베란다에 든 햇볕 한 줌."),
 (f"{M} smiling at {P} who is now smiling too", "걱정이 많은 밤일수록, 걱정 대신 고마움을 세어 보십시오. 마음은 한 번에 두 가지를 붙잡기 어렵습니다."),
 # 6. 강물에 맡기는 마음 [4.43][4.49]
 (f"{M} and {P} standing on a riverbank watching a wide river flow, leaves floating", "마르쿠스는 세상을 거대한 강물에 비유했습니다."),
 (f"a fast clear river with many floating leaves and branches, golden light", "시간은 일어나는 일들로 이루어진 강이며, 그 물살은 거세다. [4.43]"),
 (f"a single leaf being carried away down the river, close-up", "무엇이 보이자마자 떠내려가고, 다른 것이 오고, 그것도 곧 떠내려간다."),
 (f"{P} looking at one leaf on the water with a softened expression", "오늘 당신을 괴롭히는 그 일도, 이 강물 위에 떠 있는 나뭇잎 하나입니다."),
 (f"{P} looking at an old photo album, smiling at past worries", "지금은 커 보이지만, 몇 년 뒤에 돌아보면 무엇이 그렇게 무서웠는지조차 잘 떠오르지 않을 겁니다."),
 (f"{W} looking through old diaries at a table, thoughtful", "지난 십 년 동안 밤잠을 설치게 했던 걱정들을 떠올려 보십시오. 그 가운데 몇 개가 지금도 당신을 괴롭히고 있습니까."),
 (f"{W} closing the diary with a light, relieved smile", "대부분은 흘러갔습니다. 어떤 것은 걱정한 것보다 훨씬 쉽게 지나갔고, 어떤 것은 아예 오지 않았습니다."),
 (f"{P} standing at the top of a hill path after a long climb, catching his breath, sunrise", "그리고 정말 힘든 일이 왔을 때조차, 당신은 결국 여기까지 걸어왔습니다."),
 (f"waves crashing against a rocky promontory that stands firm, sunset", "마르쿠스는 이렇게 썼습니다. 이런 일이 내게 닥치다니 나는 불행하다고 말하지 마라. [4.49]"),
 (f"the promontory standing calmly as the sea quiets around it, golden light", "이런 일이 닥쳤는데도 꺾이지 않았으니, 나는 다행이라고 말하라."),
 (f"{M} placing a hand on {P}'s shoulder, both looking at the sunrise", "당신은 이미 수많은 일을 견뎌 낸 사람입니다. 그 사실이, 앞으로의 일도 견딜 수 있다는 가장 확실한 증거입니다."),
 (f"{P} rowing a small wooden boat steadily down a calm river", "그러니 물살을 거슬러 헤엄치느라 지치지 마십시오."),
 (f"{P} in the boat resting the oars, drifting peacefully with a smile", "손에 달린 노는 성실하게 젓되, 물살은 물살에 맡기십시오."),
 # 맺음 — 오늘 밤 세 가지
 (f"{M} holding up three fingers kindly at the table, {P} and {W} listening", "오늘 밤, 이 세 가지만 기억하고 잠드십시오."),
 (f"{W} in bed with a hand on her chest, calm", "첫째. 걱정이 떠오르면 물어보십시오. 지금, 이 순간, 나는 괜찮은가."),
 (f"{P} writing one line in a notebook then closing it on the nightstand", "둘째. 이것은 내 손에 있는가. 있다면 내일 할 일 하나만 정하고, 없다면 내려놓으십시오."),
 (f"{W} counting on her fingers with a warm smile before sleep", "셋째. 오늘 고마웠던 일 세 가지를 떠올리며 눈을 감으십시오."),
 (f"{R}, blowing out the oil lamp, starry night through the tent opening", "이천 년 전 전쟁터의 막사에서, 한 황제도 이렇게 자신을 달래며 잠들었습니다."),
 (f"a cozy modern Korean bedroom at night, warm blanket, moonlight, peaceful", "오늘 밤 당신의 잠자리가, 그날 밤 그의 막사보다 조금 더 편안하기를 바랍니다."),
 (f"{M} smiling gently at the viewer, warm candlelight", "전부, 괜찮을 겁니다. 편히 주무십시오."),
]
# 11/30 1차 실사 149장 점검: 사람이 없어야 할 장면에 엉뚱한 젊은 인물이 들어간 15장 → 사람 없는 장면으로 다시 생성(lf3s_)
NOP = " Empty scene with no people at all."
FIX = {12: "an old leather-bound book on a wooden desk beside a bright window, a cup of tea, still life" + NOP,
       41: "close-up of raindrops running down a window pane, warm blurred lamp light inside" + NOP,
       49: "close-up top view of a sheet of paper on a kitchen table divided by a pen line, short notes on the left, long scribbles on the right, a pen" + NOP,
       72: "an hourglass with falling sand on a wooden table, warm light" + NOP,
       76: "an empty park bench in warm afternoon sun with a paper cup of tea on it, autumn leaves" + NOP,
       114: "Seneca, a balding Roman philosopher about 65 with a short white beard and a plain toga, sitting alone in a dark Roman room lit by one small oil lamp, reflecting",
       115: "Seneca, a balding Roman philosopher about 65 with a short white beard, eyes closed in calm reflection, moonlight on a stone floor",
       116: "Seneca, a balding Roman philosopher about 65 with a short white beard, sleeping peacefully on a Roman couch under a wool blanket, moonlight",
       119: "a tidy Korean bedroom at night, folded clothes on a chair, a closed notebook on the nightstand, calm moonlight" + NOP,
       120: "a quiet seaside at sunset with distant mountains, gentle waves" + NOP,
       122: "a small cozy candlelit room with a single wooden chair by a window, very quiet" + NOP,
       131: "a fast clear river with floating autumn leaves and small branches, golden light" + NOP,
       132: "close-up of a single yellow leaf being carried away on flowing river water" + NOP,
       139: "a rocky promontory standing firm as the sea calms around it, golden sunset light" + NOP,
       148: "a cozy modern Korean bedroom at night with a warm blanket on the bed and moonlight through the curtain" + NOP}
# 12/1 01:44 대표 "황제 얼굴이 달라졌어" + 01:18 "황제와 현대인 섞지 말 것" → 황제가 나오는 장면 전부를 기준 얼굴(c1_emp_talk)을 참고 그림으로
# 다시 만든다(lf3m_, grok-imagine + ref). 현대인과 함께 있던 23장은 로마 배경에 황제 혼자로 바꾼다.
EMP_REF = "social/side/gen/ref_emp_face.jpeg"   # c1_emp_talk 사본(옛 CDN 주소가 만료돼 raw 주소로 읽게 .json 없는 이름)
EMP_ID = ("The man is exactly the person in the reference image: the same face, the same curly grey hair and grey curly beard, "
          "brown tunic and red cloak with a round bronze brooch. Keep his face identical to the reference.")
EMP = "the same man as the reference image (Roman emperor Marcus Aurelius)"
ALONE = {13: f"{EMP} seated at a wooden table in a Roman villa study, gently gesturing toward an empty chair across as if welcoming a guest",
         14: f"{EMP} seated at a table in a Roman villa study, speaking sincerely toward the viewer",
         18: f"{EMP} tapping his temple gently, speaking toward the viewer, Roman villa study",
         22: f"{EMP} walking slowly alone along a cypress-lined path in a Roman garden, thoughtful",
         24: f"{EMP} holding a single small wooden box in his palm and looking at it calmly, Roman storeroom with stacked crates behind",
         37: f"{EMP} seated by a window in a Roman villa with a clay cup of warm drink, explaining calmly toward the viewer",
         38: f"{EMP} lifting an open palm as if letting something go, sunny Roman courtyard",
         43: f"{EMP} listening patiently with a kind face, Roman villa study",
         44: f"{EMP} shaking his head kindly with a soft smile, Roman villa study",
         47: f"{EMP} drawing a vertical line down the middle of a wax tablet with a stylus at a Roman desk",
         52: f"{EMP} with his hand over his heart, speaking toward the viewer, Roman courtyard at golden hour",
         64: f"{EMP} smiling encouragingly toward the viewer, Roman villa study",
         71: f"{EMP} speaking softly beside a bronze brazier in a Roman room at evening",
         83: f"{EMP} nodding with a gentle smile in a Roman villa garden",
         90: f"{EMP} with a wry gentle smile under a marble Roman portico",
         97: f"{EMP} with one hand resting on a wooden table, calm, nodding, Roman study",
         101: f"{EMP} with one hand raised to make a point, inside a Roman military tent",
         109: f"{EMP} looking gently toward the viewer with compassion, Roman villa window at dusk",
         117: f"{EMP} shaking his head kindly as if saying do not blame yourself, Roman study by lamplight",
         129: f"{EMP} smiling warmly in a Roman garden in afternoon sun",
         130: f"{EMP} standing alone on a riverbank watching a wide river flow with floating leaves, Danube frontier",
         140: f"{EMP} standing on a hill watching the sunrise over a Roman army camp, calm",
         143: f"{EMP} holding up three fingers kindly toward the viewer, Roman study by lamplight"}


def emp_scene(i, scene):
    """황제 장면이면 (참고 그림용 장면, True). 젊은 시절(33)은 기준 얼굴과 나이가 달라 그대로 둔다."""
    if i == 33 or not ("Marcus Aurelius" in scene or "Roman emperor" in scene): return scene, False
    if i in ALONE: return ALONE[i], True
    return scene.replace(M, EMP).replace(R, f"{EMP}, writing on a scroll by an oil lamp inside a military leather tent at night"), True


SRC_RE = re.compile(r"\s*\[([^\]]+)\]\s*$")


# 12/1 15:00 대표 "인트로가 너무 길다, 본론부터 들려주고 인트로를 짧게" → 위로 4줄 + 본론(두 번 아픕니다) 3줄로 열고,
# 황제 소개는 4줄(새 줄 a150이 전쟁·역병·자식 잃음·막사의 글을 한 줄로 묶음), 그다음 1장. 본론 시작 1:49 → 약 1:10.
# 같은 날 "역병 사진이 현대가 나온다" → 역병 거리(a008)는 빠지고, 로마인이 현대 가구와 섞인 2장(116 소파, 126 유리컵 식탁)은 다시 만든다.
NEW = {150: ("(lf3m_010 재사용)", "전쟁과 역병, 아이들을 먼저 떠나보내는 슬픔 속에서도, 그는 밤마다 전쟁터의 막사에서 자기 자신에게 짧은 글을 썼습니다.")}
FIX2 = {116: "Seneca, a balding Roman philosopher about 65 with a short white beard, sleeping peacefully on a carved wooden ancient Roman couch with a plain wool blanket, bare stone walls, a small clay oil lamp, moonlight through a narrow window, ancient Roman bedroom, no modern furniture, no cushions",
        126: "a kind Roman mother in a simple wool tunic serving bread, olives and lentils in clay bowls to her young son at a rough wooden table in an ancient Roman house, terracotta jug and clay cups, stone walls, warm daylight, no glass, no modern objects"}
ORDER = [1, 2, 3, 4, 19, 20, 21, 5, 6, 150, 12] + [i for i in range(17, 150) if i not in (19, 20, 21)]


def all_rows():
    out = []
    for i, (scene, txt) in list(enumerate(L, 1)) + list(NEW.items()):
        m = SRC_RE.search(txt); src = m.group(1) if m else None; t = SRC_RE.sub("", txt).strip()
        sc, emp = emp_scene(i, FIX.get(i, scene))
        img = f"lf3m_{i:03d}" if emp else (f"lf3s_{i:03d}" if i in FIX else f"lf3r_{i:03d}")
        if i in FIX2: sc, emp, img = FIX2[i], False, f"lf3t_{i:03d}"
        if i == 150: sc, emp, img = "", True, "lf3m_010"
        out.append({"k": f"a{i:03d}", "i": i, "img": img, "scene": sc, "emp": emp, "text": t, "src": src})
    return out


def rows():
    """영상에 나오는 순서(ORDER)대로."""
    by = {r["i"]: r for r in all_rows()}
    return [by[i] for i in ORDER]


def gen():
    R_ = rows()
    imgs = []
    for r in R_:
        p = (r["scene"] + ". " + STYLE)
        assert len(p) <= 780, (r["k"], len(p))
        imgs.append({"id": r["img"], "kind": "image", "endpoint": "z-image/turbo", "raw_prompt": True, "body": {"prompt": p, "aspect_ratio": "16:9"}})
    json.dump(imgs, open(os.path.join(ROOT, "scripts/side/gen/EDL261130-lf03r.json"), "w"), ensure_ascii=False, indent=1)
    V = [{"name": r["k"], "id": VOICE, "line": r["text"], "emotion": "tonedown", "tempo": TEMPO} for r in R_]
    json.dump({"requested": "2026-12-01T01:50", "note": "lf03 위로 독백형 — 황제(명일) 속도 0.86으로 다시(녹음 캐시, 0원)", "tag": TAG, "keep": True,
               "lang": "kor", "model": "ssfm-v30", "emotion": "tonedown", "tempo": 1.0, "voices": V},
              open(os.path.join(ROOT, "scripts/side/voices_req.json"), "w"), ensure_ascii=False, indent=1)
    print(f"그림 {len(imgs)}장(약 ${len(imgs) * 0.015:.2f}) · 녹음 {len(V)}줄 · 글자 {sum(len(v['line']) for v in V)}")


def subs_of(txt):
    out = []
    for s in re.split(r"(?<=[.?])\s+", txt.strip()):
        if len(s) <= 40 or ", " not in s: out.append(s); continue
        parts = s.split(", "); best = min(range(1, len(parts)), key=lambda i: abs(len(", ".join(parts[:i])) - len(s) / 2))
        out += [", ".join(parts[:best]) + ",", ", ".join(parts[best:])]
    return out


def spec():
    R_ = rows()
    vf = {r["k"]: f"voice_{TAG}_{r['i']:02d}_{r['k']}.mp3" for r in R_}
    vf["a150"] = "voice_lf03_01_a150.mp3"   # 12/1 새 줄 따로 녹음(요청 1줄이라 순번 01)
    vf.update({"m_x1": "../lp3/voice_lp3_07_m_x1.mp3", "e_x2": "../ep01x/voice_ep01x_01_e_x2.mp3", "o1": "../lf01/voice_lf01_105_o1.mp3", "o2": "../lf01/voice_lf01_106_o2.mp3"})
    subs = {r["k"]: subs_of(r["text"]) for r in R_}
    subs["o1"] = ["좋아요와 구독은, 영상 제작에 큰 힘이 됩니다."]; subs["o2"] = ["감사합니다."]
    shots = [{"type": "black", "dur": 0.3, "fixed": True}]
    for j, r in enumerate(R_):
        s = {"type": "still", "src": r["img"], "voice": [r["k"]], "pre": 0.5 if j else 0.8, "post": 0.8,
             "move": {"zoom": [1.0, 1.06] if j % 2 == 0 else [1.06, 1.0]}, "tin": "dissolve", "fin": 0.6}
        if r["src"]:
            lab = r["src"] if not re.match(r"^\d", r["src"]) else f"명상록 {r['src'].replace('.', '권 ', 1)}절"
            if r["src"] == "1권": lab = "명상록 1권"
            s["overlays"] = [{"kind": "caption", "text": lab, "at": 0.4, "pos": "top", "left": 150}]
        shots.append(s)
    shots.append({"type": "finale", "dur": 18.0, "voice": ["m_x1", "e_x2", "o1", "o2"], "pre": 0.8, "gap": 0.8, "post": 1.0, "nocap": True, "tin": "black",
                  "slogan": "매일 밤, 황제처럼 생각하라", "prev_kicker": "다른 이야기  ·  황제의 일기", "amb": ["wind_2.mp3", 0.15], "sfx": []})
    n = len(shots); q = n // 4
    mus = [{"file": f, "at_shot": a, "offset": 0.3, "start": 0, "until_shot": b, "vol": 0.12, "fin": 4, "fout": 4}
           for f, a, b in [("sad_3.mp3", 1, q), ("cinematic_0.mp3", q, 2 * q), ("sad_1.mp3", 2 * q, 3 * q), ("cinematic_5.mp3", 3 * q, n)]]
    S = {"root": "../../..", "gen_dir": "social/side/gen", "sfx_dir": "social/side/ed_long/sfx", "music_dir": "social/side/ed_long/music", "out_dir": "_long",
         "intro": {"logo": "docs/emperor/profile_final.png"}, "monologue_fx": "highpass=f=70,", "voice_gain": {"mono": 3.8, "narr": 1.2, "cast": 0.85},
         "cap_scale": 1.35, "corner_logo": "scripts/side/ed_long/corner_logo.png",
         "id": "edl_lf03", "voice_dir": f"social/side/voice_samples/{TAG}", "voice_files": vf, "subs": subs,
         "monologue_voices": ["m_x1"] + [r["k"] for r in R_], "music": mus, "shots": shots, "cast_voices": []}
    json.dump(S, open(os.path.join(HERE, "spec_lf03.json"), "w"), ensure_ascii=False, indent=1)
    print(f"장면 {n}개")


if __name__ == "__main__":
    {"gen": gen, "spec": spec}[sys.argv[1]]()
