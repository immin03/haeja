"""The Emperor's Diary (EN) long-form enlf01 — list type (B), 6 items.
"When Someone DISRESPECTS You, Do THIS | Marcus Aurelius"   (2026-12-28 run, publish 2026-12-29 23:00Z = US Eastern Tue 18:00)
English original for a US audience. Narrator Ron, Marcus's own quoted words Robert (voices_en.json).
Quotes: Meditations, George Long (scripts/side/emperor/meditations_long.json), lightly modernised: 4.7 9.27 9.42 11.18 12.4 11.13 6.20 6.6 7.15 8.59. Lead book 11.
Recorded episodes (3): Socrates and the kick (Diogenes Laertius 2.21) · Cato struck in the baths (Seneca, On Anger 2.32) ·
 Herodes Atticus before Marcus at Sirmium (Philostratus, Lives of the Sophists 2.1). Everyday scenes are "imagine" level, second person.
The emperor (e) and modern people (m) never share a frame. No bars (spec "bar": 0), logo text only.

From the repository root:
  python3 scripts/side/ed_long/en/enlf01.py gen [img|voice|redo]  → scripts/side/gen/EDLEN261228-enlf01{e,s,q}.json + voices_req.json (tag enlf01)
  python3 scripts/side/ed_long/en/enlf01.py spec                  → scripts/side/ed_long/en/spec_enlf01.json
  python3 scripts/side/ed_long/en/enlf01.py logo                  → corner_logo_en.png
"""
import glob, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
TAG = PFX = "enlf01"; DAY = "261228"
V = json.load(open(os.path.join(HERE, "voices_en.json")))["roles"]
NARR, EMPV = V["N"]["voice_id"], V["M"]["voice_id"]
N_TEMPO, M_TEMPO = 1.0, 0.92          # Marcus's own words a little slower
GAP, M_GAP = 0.75, 1.0
OPEN_N, OPEN_GAP = 4, 0.35            # first 4 lines: tight, item 1 card before 25 s
RETAKE = {}
TITLE = "When Someone DISRESPECTS You, Do THIS | Marcus Aurelius"
THESIS = ("Disrespect is two events, their words and your verdict on yourself: wait, see who is speaking, expect rudeness, "
          "weigh your own opinion above theirs, set one calm limit in private, and never become like them.")

LIGHT = ("Photorealistic cinematic film still, warm soft natural light, gentle amber and cream tones, medium contrast, bright, not dark, not gloomy, "
         "shallow depth of field, 35mm film look with subtle grain, horizontal 16:9.")
ROMAN = LIGHT + (" Ancient Roman setting only: stone, wood, clay, bronze, wool. No modern objects, no modern furniture, no glass, "
                 "no text, no letters, no readable writing, no logos.")
GREEK = LIGHT + " Ancient Greek setting only: stone, wood, clay, bronze, wool. No modern objects, no glass, no text, no letters, no logos."
MODERN = LIGHT + " Present-day United States, ordinary real life, clear faces. No ancient or Roman elements, no text, no readable screens, no logos."
NATURE = LIGHT + " Timeless natural landscape. No buildings, no modern objects, no people, no text, no logos."
EMP_REF = "social/side/gen/ref_emp_face.jpeg"
EMP_ID = ("The man is exactly the person in the reference image: the same face, the same curly grey hair and grey curly beard, "
          "brown tunic and red cloak with a round bronze brooch. Keep his face identical to the reference.")
EMP = "the same man as the reference image (Roman emperor Marcus Aurelius)"
NOP = " Empty scene with no people at all."
LAMP = "small flat open terracotta oil lamp shaped like a shallow saucer with one tiny flame at its spout, no chimney, no lantern, no glass"

D = "a white American man about 58 with short grey hair and a trimmed grey beard, in a dark green flannel shirt"
BIL = "a heavyset white American man about 55 with a clean-shaven red face and thinning blond hair, in a maroon sweater"
W2 = "a Black American woman about 55 with short natural grey hair, in a teal blouse and a grey blazer"
MGR = "a white American man about 35 with slick dark hair, in a slim navy suit"
W = "a white American woman about 57 with shoulder-length silver-blonde hair, in a cream knitted cardigan"
FR = "a tanned white American man about 60 with swept-back white hair, in a pale pink polo shirt with a gold watch"
SON = "a white American man about 30 with short brown hair and light stubble, in a grey hoodie"
NB = "an American woman about 60 with a dark brown bob haircut, in a red quilted vest"

CARDS = {1: ("Don't Answer Yet", "Take away the complaint, and the harm is taken away"),
         2: ("See Who Is Talking", "See what kind of men they are"),
         3: ("Stop Being Surprised", "Do not require what is impossible"),
         4: ("Whose Opinion Is It?", "Let him look to that himself"),
         5: ("Once. Calmly. In Private.", "Mildness and gentleness are more manly"),
         6: ("Don't Become Like Them", "I must be emerald, and keep my color")}

# (scene, kind, [lines...])  kind: e emperor (grok + ref, Roman) / r Roman / g Greek / n nature / m modern US / c number card
# "M|" = Marcus's own words (Robert). A trailing [book.section] is the on-screen source label. One line = one recording.
G = [
 # ── 0 s: a life scene, then what you get (4 images in the first 20 s)
 (f"a big family holiday dinner table in a warm American dining room, {BIL} leaning back laughing loudly and pointing across the table with his fork, relatives around him laughing, candles and a roast on the table", "m", [
  "It's a holiday dinner, and your brother-in-law makes a joke about your job."]),
 (f"close portrait of {D} sitting at a crowded holiday dinner table, a tight forced smile, eyes lowered, hurt and holding it in, blurred laughing relatives around him, warm candle light", "m", [
  "Everyone laughs, except you."]),
 (f"{D} standing alone on a wooden front porch at dusk with his hands on the railing, breathing out, composed and dignified, warm light from the house window behind him", "m", [
  "Here are six things to do when someone disrespects you, so you keep your dignity without starting a war."]),
 (f"{EMP} sitting at a rough wooden table inside a leather army tent, writing on a papyrus scroll with a thin reed pen, calm concentrated face, a {LAMP} beside him, warm morning light through the tent opening", "e", [
  "Each one comes with a line from Marcus Aurelius, and one small thing you can try today."]),

 # ── 1. Don't answer yet [4.7]
 ("c1", "c", ["Number one. Don't answer in the first three seconds."]),
 (f"{D} at the holiday dinner table looking down at his plate with his jaw set, his cheeks slightly flushed, a fork gripped in his hand, relatives out of focus still chuckling", "m", [
  "Back at that table, the joke is still hanging in the air, and you can feel your face getting warm.",
  "A sharp answer is already on your tongue. You know exactly where it would hurt him."]),
 ("a long holiday dinner table gone silent, American relatives of different ages staring down at their plates awkwardly, nobody speaking, half-eaten food, candles burning, tense quiet mood", "m", [
  "But if you say it, the whole evening becomes about what you said, and not about what he did."]),
 (f"{EMP} standing in a marble audience hall while two richly dressed Roman senators in togas whisper to each other behind his back with sneering faces, the emperor looking ahead with calm, knowing eyes", "e", [
  "Marcus Aurelius ruled an empire, and people still talked down to him.",
  "In his private notebook, he wrote this."]),
 (f"{EMP} writing on a scroll at a wooden desk in a quiet stone room, serious steady face, afternoon light from a small open window hole in the thick stone wall with no frame and no panes", "e", [
  "M|Take away your opinion, and the complaint, I have been harmed, is taken away. [4.7]",
  "M|Take away the complaint, I have been harmed, and the harm is taken away. [4.7]"]),
 ("two plain clay cups standing apart on a rough wooden table in an ancient Roman room, one in sunlight and one in shadow, stone wall behind" + NOP, "r", [
  "He is not saying the joke was fine. He is saying that two things happened here, not one.",
  "The first is the words that left another man's mouth.",
  "The second is the verdict you pass on yourself: I have been made small."]),
 ("a perfectly still mountain lake at sunrise reflecting pine trees and pale gold sky, thin mist on the water" + NOP, "n", [
  "The first one belongs to him. The second one belongs to you, and it takes a moment to form.",
  "That moment is where all of your power lives."]),
 (f"{D} at the dinner table calmly lifting a glass of water to his lips, looking steadily and quietly at someone across the table, composed face, warm candle light", "m", [
  "So today, when a remark stings, do one thing. Let three slow seconds pass before you say anything at all.",
  "Take a sip of water. Look at the person. Let the silence do some of the work.",
  "Very often, the room hears the insult more clearly in that silence than in any comeback."]),
 (f"{D} smiling slightly and passing a serving dish to an older woman beside him at the holiday table, relaxed shoulders, warm family light", "m", [
  "Three seconds of quiet is not weakness. It is you, deciding who is in charge of your answer."]),

 # ── 2. See who is talking [9.27] — Socrates and the kick
 ("c2", "c", ["Number two. Look closely at who is talking."]),
 (f"an office meeting room with a long table, {W2} standing mid-sentence with an open notebook in her hand while {MGR} seated at the head of the table raises a dismissive hand toward her without looking up, colleagues watching silently", "m", [
  "Imagine a Monday meeting. You are halfway through a sentence when a younger manager cuts in.",
  "He says, let's move on to something useful."]),
 (f"{W2} sitting at an office meeting table slowly closing her notebook, eyes lowered, hurt but controlled face, blurred colleagues looking away", "m", [
  "Nobody says a word. You close your notebook, and twenty years of work seem to shrink to nothing.",
  "Before you believe him, do what Marcus did with every critic."]),
 (f"{EMP} standing under a stone colonnade, studying someone off-frame with narrowed, thoughtful, searching eyes, one hand at his beard, soft daylight", "e", [
  "M|When another blames you or hates you, or when men say anything injurious about you, approach their poor souls, look within, and see what kind of men they are. [9.27]",
  "M|You will discover that there is no reason to take any trouble that these men may have this or that opinion about you. [9.27]"]),
 (f"{MGR} alone in an empty office late in the evening, tie loosened, rubbing his forehead anxiously while staring at papers on his desk, a worried insecure face, city dusk in the window behind", "m", [
  "Look within. What is this man afraid of? What does he need the room to believe about him?",
  "A person who is steady inside has no need to make someone else smaller.",
  "Contempt is usually a symptom. It is not a verdict."]),
 ("an old Greek philosopher about 65 with a bald head, a snub nose and a short white beard, in a plain worn grey cloak, walking barefoot through a sunny ancient Athenian marketplace with a calm amused face", "g", [
  "Socrates understood this. The ancient biographer Diogenes Laertius records that a man once kicked him in the street.",
  "People were amazed that he took it so quietly."]),
 ("a grey donkey standing in a narrow sunlit ancient Greek street with whitewashed stone walls and clay jars, looking toward the camera" + NOP, "g", [
  "And Socrates asked them: if a donkey had kicked me, should I have taken it to court?",
  "He was not being clever. He was saying that a kick tells you about the one who kicks."]),
 (f"{W2} walking out of a glass office building into bright afternoon sun, shoulders back, a small private knowing smile, a bag on her shoulder", "m", [
  "So today, when someone talks down to you, quietly finish one sentence in your head. This is a person who.",
  "This is a person who is scared of looking slow. This is a person who was never shown another way.",
  "You do not have to say it out loud. You only have to see it."]),
 (f"{W2} sitting on a park bench in golden afternoon light with a paper coffee cup, relaxed, looking into the distance with a calm, clear face", "m", [
  "Once you see who is talking, the words lose most of their weight."]),

 # ── 3. Stop being surprised [9.42][11.18] — Cato in the baths
 ("c3", "c", ["Number three. Stop being surprised."]),
 ("a crowded American supermarket parking lot on a sunny Saturday seen through a car windshield, a large grey pickup truck swinging sharply into an empty parking space just ahead, the driver's hands on the steering wheel in the foreground", "m", [
  "Picture a crowded parking lot on a Saturday. You have waited with your blinker on, and a truck swings into your space."]),
 ("a burly American man about 45 in a baseball cap and work jacket walking away from a grey pickup truck in a parking lot, glancing back over his shoulder with an indifferent shrug, open palms", "m", [
  "You roll down the window. The driver looks straight at you, shrugs, and walks away."]),
 (f"{D} sitting in the driver's seat of a parked car gripping the steering wheel with both hands, staring ahead in disbelief and anger, daylight through the windshield", "m", [
  "Half of your anger is about the parking space.",
  "The other half is a single thought: how can people be like this?",
  "Marcus had an answer for that thought."]),
 (f"{EMP} walking alone along the edge of a busy Roman market street, watching the noisy crowd off-frame with a patient, slightly amused, unsurprised face, sunlit stone arches behind him", "e", [
  "M|When you are offended by any man's shameless conduct, immediately ask yourself: is it possible that shameless men should not be in the world? [9.42]",
  "M|It is not possible. Do not, then, require what is impossible. [9.42]",
  "And in another place, he put it even more bluntly.",
  "M|To expect bad men not to do wrong is madness. [11.18]"]),
 ("soft rain falling over a wide green wheat field while sunlight breaks through grey clouds on the horizon" + NOP, "n", [
  "This is not cynicism. It is the difference between being rained on, and being rained on while shouting that it ought to be sunny."]),
 ("a stern clean-shaven Roman man about 48 with short dark hair and a strong jaw, wrapped in a plain linen bath sheet, standing inside a steamy ancient Roman bathhouse with a stone pool and columns, turning his head calmly toward someone off-frame", "r", [
  "Seneca tells a story about Cato, one of the most respected men in Rome.",
  "In the public baths, a stranger who did not recognize him struck him."]),
 ("a clean-shaven Roman man about 48 with short dark hair in a plain white toga walking calmly away down a sunlit stone colonnade, seen from the side, an untroubled face, while a younger Roman man in a brown tunic stands behind him with his head bowed in apology", "r", [
  "Later the man came to apologize. And Cato said: I do not remember being struck.",
  "He did not win the argument. He declined to have one."]),
 (f"{D} at his open front door in bright morning light, pulling on a canvas jacket and taking one calm breath before stepping out, a quiet ready face", "m", [
  "So today, before you leave the house, tell yourself plainly: I will meet at least one rude person today.",
  "Then, when that person appears, you can almost nod. There you are. Right on schedule."]),
 (f"{D} driving calmly along a sunny suburban road, one hand on the wheel, a relaxed half smile", "m", [
  "Rudeness that you expected cannot ambush you."]),

 # ── 4. Whose opinion is it? [12.4][11.13]
 ("c4", "c", ["Number four. Ask whose opinion you are carrying."]),
 (f"{FR} standing in a small modest cozy American living room, looking around at the old sofa and bookshelves with a faint condescending smirk, while {W} stands nearby holding a coffee pot with a polite strained smile", "m", [
  "Imagine an old friend visits your home. He looks around the living room and says: well, it's cozy.",
  "I guess not everyone needs much."]),
 (f"{W} sitting awake alone on her sofa at midnight in a dim living room lit by one table lamp, a blanket over her knees, looking around at her own furniture with a doubtful, troubled face", "m", [
  "He leaves at four. At midnight you are still awake, looking at your own furniture through his eyes.",
  "Marcus noticed this strange habit in himself, and in everyone around him."]),
 (f"{EMP} sitting on a stone bench in a quiet villa courtyard, shaking his head slightly with a puzzled wry half smile, cypress trees and warm afternoon light behind him", "e", [
  "M|I have often wondered how it is that every man loves himself more than all the rest of men, yet sets less value on his own opinion of himself than on the opinion of others. [12.4]"]),
 ("an ancient Roman bronze balance scale on a rough wooden table, one pan hanging much lower than the other, warm light on a plain stone wall behind" + NOP, "r", [
  "You know your whole life. He saw your living room for two hours. And somehow his sentence outweighs yours.",
  "Marcus decided to put the weight back where it belonged."]),
 (f"{EMP} standing tall and upright at a stone balustrade overlooking green hills at early morning, a calm, self-possessed, untroubled face, wind lightly moving his red cloak", "e", [
  "M|Suppose any man shall despise me. Let him look to that himself. [11.13]",
  "M|But I will look to this: that I be not discovered doing or saying anything deserving of contempt. [11.13]",
  "That is the whole division of labor. His contempt is his job. Your conduct is yours."]),
 (f"{W} pulling open the curtains of her living room in the morning, sunlight flooding over the old sofa and bookshelves, a small relieved smile", "m", [
  "If you have done nothing that deserves contempt, then his opinion is only a noise he made in your house.",
  "And if there is a grain of truth in it, you can keep the grain and leave the tone."]),
 (f"{W} sitting at a sunny kitchen table writing by hand in a paper notebook with a pen, a mug of coffee beside her, a thoughtful settled face", "m", [
  "So today, write one sentence on paper: what I think of the way I am living.",
  "Not what he thinks. What you think.",
  "Read it once, and let that be the opinion you carry to bed."]),
 (f"{W} sitting comfortably on her old sofa in the evening with a book and a cup of tea, content, warm lamp light, a peaceful face", "m", [
  "You were there for your whole life. Your vote counts for more."]),

 # ── 5. Once, calmly, in private [11.18][6.20]
 ("c5", "c", ["Number five. Say it once, calmly, and in private."]),
 (f"{D} standing in his kitchen holding a phone to his ear, his face falling, hurt and taken aback, afternoon light through the kitchen window", "m", [
  "Staying calm does not mean staying silent forever. Some disrespect repeats until someone names it.",
  "Imagine your grown son on the phone. You offer a piece of advice, and he snaps: you never know what you're talking about."]),
 (f"{D} sitting down heavily at his kitchen table, his phone lying face down in front of him, rubbing the back of his neck, torn and tired", "m", [
  "It is the third time this month. If you shout, you lose him for weeks. If you swallow it, it happens again.",
  "Marcus wrote down exactly how to correct someone."]),
 (f"{EMP} sitting beside a young Roman man of about 20 in a plain tunic on a stone bench in a quiet garden, speaking to him gently and privately with a kind, patient face, one hand open, no one else around", "e", [
  "M|Do it affectionately, and without any rancor in your soul; not as if you were lecturing him, nor so that any bystander may admire. [11.18]",
  "M|Mildness and gentleness, as they are more agreeable to human nature, so also are they more manly. [11.18]",
  "M|He who possesses these qualities possesses strength, nerves and courage, and not the man who is subject to fits of passion. [11.18]"]),
 ("a single old oak tree standing calm and still in a wide sunlit meadow under a clearing sky after a storm" + NOP, "n", [
  "So the Stoic way is not to explode, and it is not to pretend. It is one clear sentence, said without heat."]),
 (f"{D} and {SON} sitting side by side on wooden porch steps in soft evening light, the older man speaking calmly with open hands, the younger man listening with his eyes lowered", "m", [
  "Wait until the moment has cooled. Then say it privately.",
  "When you speak to me like that, I end the call. And I would like to keep talking with you.",
  "No speech. No list of old offenses. One sentence, and then you do what you said."]),
 ("two muscular ancient Roman wrestlers in loincloths grappling on the sand of an open-air training ground surrounded by a stone colonnade, bright daylight, dust in the air", "r", [
  "And if the person cannot change, Marcus borrowed a picture from the wrestling ground, where a rough opponent is simply avoided.",
  "M|We are on our guard against him, yet not as an enemy, nor with suspicion; we quietly get out of his way. [6.20]"]),
 (f"{D} walking alone on a forest trail in bright morning light with a walking stick, an easy peaceful face, tall trees around him", "m", [
  "You may step back from someone without hating them. Distance is allowed. Bitterness is optional.",
  "So today, pick the one remark that keeps repeating, and write your one sentence for it.",
  "Keep it short enough to say in a single breath."]),
 (f"{D} and {SON} laughing together while fixing a wooden fence in a sunny backyard, relaxed and friendly", "m", [
  "A limit spoken calmly is heard. A limit that is shouted is only another fight."]),

 # ── 6. Don't become like them [6.6][7.15] — Herodes Atticus at Sirmium
 ("c6", "c", ["Number six. Refuse to become like them."]),
 (f"{NB} leaning over a white picket fence in a suburban front yard whispering behind her hand to another neighbor woman, both glancing sideways toward a house across the street", "m", [
  "Imagine learning that a neighbor has been telling a story about you, and the story is not true."]),
 (f"{W} sitting at a kitchen table at night typing angrily on a laptop seen from behind the lid, her face lit by the screen glow, jaw tight, eyes hard, a cold cup of tea beside her", "m", [
  "By evening you have written three replies in your head, each one crueler than the last.",
  "You could embarrass her in a single post. And for a day or two, it would feel wonderful.",
  "Marcus kept one short line for exactly this hour."]),
 (f"{EMP} writing a single short line on a scroll at night by the warm glow of a {LAMP}, a resolved, quiet face, rough stone wall behind him", "e", [
  "M|The best way of avenging yourself is not to become like the wrongdoer. [6.6]",
  "He lived it, too."]),
 (f"{EMP} seated on a plain wooden judge's chair on a low platform in a timber-beamed frontier hall, listening with a composed, still, unreadable face, Roman soldiers with spears standing far behind him", "e", [
  "The writer Philostratus records a trial held before Marcus at Sirmium, on the northern frontier."]),
 ("a furious tall thin old Greek aristocrat about 75 with a bald crown, long straight white hair at the sides and a long thin pointed white beard, in a rich deep-blue Greek cloak, shouting and pointing an accusing finger at someone off-frame inside a timber-beamed Roman frontier hall", "r", [
  "Herodes Atticus, one of the richest men in Greece and once the emperor's own teacher, lost his temper.",
  "He attacked Marcus to his face, in open court."]),
 ("a tall thin old Greek aristocrat about 75 with long white hair and a long thin white beard, in a deep-blue cloak, seen from behind striding out through the open wooden doors of a timber hall into daylight, two Roman guards with spears watching him go", "r", [
  "An officer warned him that he seemed to be asking for death.",
  "Herodes answered that an old man fears very little, and he walked out."]),
 (f"close portrait of {EMP} seated in a timber-beamed hall, his face completely calm and unchanged, steady gentle eyes looking slightly off-frame, soft daylight from the side", "e", [
  "Philostratus says that Marcus did not frown, and did not change his expression.",
  "He had every power to destroy the man, and he used none of it.",
  "Later, when Herodes wrote to him, Marcus answered with a warm letter."]),
 ("a rolled papyrus letter tied with a cord and sealed with a red wax seal lying on a wooden table beside a bronze stylus, soft morning light, ancient Roman room" + NOP, "r", [
  "Why? Because of a rule he repeated to himself like a promise."]),
 ("a single rough-cut green emerald gemstone resting on a weathered grey stone slab in a shaft of warm sunlight, deep vivid green, ancient Roman courtyard blurred behind" + NOP, "r", [
  "M|Whatever anyone does or says, I must be good; just as if the emerald were always saying this: [7.15]",
  "M|Whatever anyone does or says, I must be emerald, and keep my color. [7.15]",
  "An emerald does not turn gray because someone spoke badly of it.",
  "Their rudeness is their color. If you answer with cruelty, you have let them repaint you."]),
 (f"{W} closing her laptop firmly with one hand at the kitchen table in the morning, exhaling with relief, sunlight coming in", "m", [
  "So today, delete the reply you were drafting.",
  "Then do one decent thing that the insult tried to talk you out of."]),
 (f"{W} in a sunny front garden with gardening gloves and a watering can, giving a calm friendly wave toward the street, an easy genuine smile", "m", [
  "Wave to the neighbor. Do your work well. Be the same person you were before they spoke.",
  "The victory is not that they suffer. The victory is that you are still you."]),

 # ── recap + close (under 20 s after the recap)
 (f"{D} sitting in a wooden chair on his front porch in golden evening light with a mug in his hands, calm and settled, looking out at the yard", "m", [
  "So, six things. Wait three seconds. See who is talking. Stop being surprised.",
  "Ask whose opinion you are carrying. Say it once, calmly. And refuse to become like them."]),
 (f"{EMP} walking alone along a ridge above a Roman army camp at sunrise, his red cloak moving in the wind, a steady kind face, golden light", "e", [
  "None of this makes rude people disappear. Marcus never promised that.",
  "M|Men exist for the sake of one another. Teach them then, or bear with them. [8.59]"]),
 (f"{D} and {W} walking together down a quiet tree-lined neighborhood street in warm late afternoon light, relaxed, talking and smiling", "m", [
  "The next time someone tries to make you small, you will have three quiet seconds, and a choice.",
  "Use them the way an emperor would."]),
]

# Thumbnail candidates (always new scenes, emperor's face large on the right, left side clear for words, lower-right corner clean)
THV_TAIL = (" Ancient Roman setting only: stone, wood, clay, bronze, wool. No modern objects, no glass. Photorealistic cinematic film still, shallow depth of field. "
            "Composition for a horizontal 16:9 frame: the man is on the right side, head and shoulders large, his face filling the right 40 percent of the frame with eyes in the upper third; "
            "the left half of the frame is a dark, soft, out-of-focus background with empty space. High contrast, dramatic rim light on his face. No text, no letters, no logos.")
THUMBS = {
 f"{PFX}te_1": ("He stands still with his lips closed and his chin slightly raised, looking straight at the camera with calm, unshakable, dignified eyes, "
                "while the blurred shapes of two sneering men in togas stand far behind him in a dark hall lit by teal-blue dusk light and one warm torch." + THV_TAIL),
 f"{PFX}te_2": ("He looks straight at the camera with a faint knowing half smile and one eyebrow slightly raised, completely unbothered, "
                "deep orange sunset glow behind dark stone columns." + THV_TAIL),
 f"{PFX}te_3": ("He looks at the camera over his shoulder as he turns away from an argument, a serene, superior, peaceful face, "
                "dark storm-blue sky and a distant golden break in the clouds behind him." + THV_TAIL),
 f"{PFX}te_4": ("He holds up one open palm calmly toward the camera as if stopping an insult in mid-air, firm steady eyes, composed mouth, "
                "dark green cypress garden at dusk with a soft gold light on his face." + THV_TAIL),
 f"{PFX}te_5": ("He stands with arms folded and looks down slightly at the camera with a quiet, patient, immovable expression, "
                "a dark marble hall with deep teal shadows and a single shaft of golden light." + THV_TAIL),
 f"{PFX}te_6": ("He closes his eyes and breathes in calmly with a small peaceful smile while a blurred angry man shouts far behind him, "
                "warm amber torchlight against a deep navy night." + THV_TAIL),
}

REDO = {   # 12/28 grid check: s_02 the man was laughing (line says "except you") · e_08 senators looked like the emperor · s_19 modern-looking market awnings · e_54 feather quill + scribbled grid
 "enlf01s_02": f"close portrait of {D} sitting at a crowded holiday dinner table, not smiling, lips pressed together, eyes lowered to his plate, quietly hurt and embarrassed, while blurred relatives around him laugh, warm candle light",
 "enlf01e_08": f"{EMP} standing in the foreground of a marble audience hall looking ahead with calm, knowing eyes, while far behind him two old bald clean-shaven Roman senators in white togas whisper to each other with sneering faces, out of focus",
 "enlf01s_19": "an old Greek philosopher about 65 with a bald head, a snub nose and a short white beard, in a plain worn grey cloak, walking barefoot across a sunny ancient Athenian square paved with stone, a marble colonnade and olive trees behind him, a calm amused face",
 "enlf01e_54": f"{EMP} writing one short line on a papyrus scroll with a thin plain reed pen, no feather, no quill, at night by the warm glow of a {LAMP}, a resolved quiet face, rough stone wall behind him",
}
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
        for t in lines:
            n += 1; emp = t.startswith("M|"); t = t[2:] if emp else t
            m = SRC_RE.search(t); src = m.group(1) if m else None
            out.append({"k": f"d{n:03d}", "n": n, "g": g, "img": img, "scene": scene, "kind": kind, "emp": emp,
                        "text": SRC_RE.sub("", t).strip(), "src": src})
    return out


def jobs():
    E_, S_ = [], []; seen = set()
    for r in rows():
        if r["kind"] == "c" or r["img"] in seen: continue
        seen.add(r["img"]); p = prompt_of(r["scene"], r["kind"])
        if r["kind"] == "e":
            assert len(p) <= 1100, (r["img"], len(p))
            E_.append({"id": r["img"], "kind": "image", "endpoint": "xai/grok-imagine-image-2.0", "ref": [EMP_REF], "body": {"aspect_ratio": "16:9", "prompt": p}})
        else:
            assert len(p) <= 780, (r["img"], len(p))
            S_.append({"id": r["img"], "kind": "image", "endpoint": "z-image/turbo", "raw_prompt": True, "body": {"prompt": p, "aspect_ratio": "16:9"}})
    T_ = [{"id": REDO_T.get(k, k), "kind": "image", "endpoint": "xai/grok-imagine-image-2.0", "ref": [EMP_REF], "body": {"aspect_ratio": "16:9", "prompt": EMP_ID + " " + v}}
          for k, v in THUMBS.items()]
    return E_, S_, T_


REDO_T = {}
FIX = {"enlf01r_19": "enlf01x_19"}   # 12/28 grid: the philosopher wore a dark wristband like a watch → painted out locally (cv2 inpaint), saved as enlf01x_19
SKIP = {"d119"}   # 12/28 plan: closing ran 23 s after the recap (rule: under 20 s) → drop the lead-in line, the 8.59 quote follows the recap directly


def gen():
    E_, S_, T_ = jobs(); R_ = rows(); gd = os.path.join(ROOT, "scripts/side/gen"); a = sys.argv[2] if len(sys.argv) > 2 else ""
    if a == "redo":
        J = [j for j in E_ + S_ + T_ if j["id"].startswith(PFX + "r_") or j["id"].startswith(PFX + "tr_")]
        json.dump(J, open(os.path.join(gd, f"EDLEN{DAY}-{PFX}{sys.argv[3] if len(sys.argv) > 3 else 'r'}.json"), "w"), ensure_ascii=False, indent=1)
        print("redo images", len(J)); return
    if a in ("", "img"):   # side-gen: at most $3 a run → at most 25 images a file
        json.dump(E_ + T_, open(os.path.join(gd, f"EDLEN{DAY}-{PFX}e.json"), "w"), ensure_ascii=False, indent=1)
        json.dump(S_[:25], open(os.path.join(gd, f"EDLEN{DAY}-{PFX}s.json"), "w"), ensure_ascii=False, indent=1)
        if S_[25:]: json.dump(S_[25:], open(os.path.join(gd, f"EDLEN{DAY}-{PFX}q.json"), "w"), ensure_ascii=False, indent=1)
    if a in ("", "voice"):
        VV = []
        for r in R_:
            role = V["M"] if r["emp"] else V["N"]; rt = r["k"] in RETAKE
            VV.append({"name": r["k"], "id": role["voice_id"], "line": r["text"], "emotion": role["emotion"], "intensity": role.get("intensity", 1.0),
                       "tempo": M_TEMPO if r["emp"] else N_TEMPO, **({"take": RETAKE[r["k"]]} if rt else {})})
        json.dump({"requested": "2026-12-28T16:30", "note": "enlf01 EN long-form list type · narrator Ron 1.0 · Marcus Robert 0.92", "tag": TAG, "keep": True,
                   "lang": "eng", "model": "ssfm-v30", "emotion": "tonedown", "tempo": 1.0, "voices": [v for v in VV if not RETAKE or v["name"] in RETAKE]},
                  open(os.path.join(ROOT, "scripts/side/voices_req.json"), "w"), ensure_ascii=False, indent=1)
    short = [r["text"] for r in R_ if len(r["text"].split()) < 3]
    assert not short, short
    print(f"images: emperor {len(E_)} · scenes {len(S_)} · thumbs {len(T_)} · lines {len(R_)} (Marcus {sum(r['emp'] for r in R_)}) · words {sum(len(r['text'].split()) for r in R_)}")


def subs_of(txt, lim=62):
    """English subtitle chunks: sentence by sentence; a long sentence is split at the comma/semicolon/colon nearest its middle."""
    def cut(s):
        if len(s) <= lim: return [s]
        ps = [m.end() for m in re.finditer(r"[,;:] ", s)]
        if not ps:
            w = s.split(" "); h = len(w) // 2; return cut(" ".join(w[:h])) + cut(" ".join(w[h:])) if len(w) > 9 else [s]
        b = min(ps, key=lambda i: abs(i - len(s) / 2))
        return cut(s[:b].strip()) + cut(s[b:].strip())
    out = []
    for s in re.split(r"(?<=[.?!])\s+", txt.strip()):
        out += cut(s)
    merged = []
    for s in out:   # never leave a one- or two-word chunk on its own
        if merged and (len(s.split()) < 3 or len(merged[-1].split()) < 3) and len(merged[-1]) + len(s) < lim + 14: merged[-1] += " " + s
        else: merged.append(s)
    return merged


def label(src):
    return "Meditations " + src


def spec():
    R_ = rows()
    vf = {r["k"]: f"voice_{TAG}_{r['n']:02d}_{r['k']}.mp3" for r in R_}
    for k in vf:   # retakes: use the file that really exists (a retake has the smallest number)
        hit = sorted(glob.glob(os.path.join(ROOT, "social/side/voice_samples", TAG, f"voice_{TAG}_*_{k}.mp3")))
        if hit:
            num = lambda f: int(os.path.basename(f).split("_")[2])
            vf[k] = os.path.basename(min(hit, key=num) if k in RETAKE and len(hit) > 1 else max(hit, key=num))
    subs = {r["k"]: subs_of(r["text"]) for r in R_}
    shots = [{"type": "black", "dur": 0.2, "fixed": True}]
    groups = {}
    for r in R_:
        if r["k"] not in SKIP: groups.setdefault(r["g"], []).append(r)
    j = 0; prev = None
    for g, rs in sorted(groups.items()):
        if rs[0]["kind"] == "c":
            num = int(rs[0]["img"][1:]); ttl, en = CARDS[num]; prev = "c"
            shots.append({"type": "card", "num": str(num), "num_size": 220, "title": ttl, "en": en, "voice": [r["k"] for r in rs], "dur": 4.0,
                          "pre": 0.8, "post": 1.0, "nocap": True, "sfx": [["paper_3.mp3", 0.25, 0.4]]})
            continue
        op = all(r["n"] <= OPEN_N for r in rs)
        s = {"type": "still", "src": FIX.get(rs[0]["img"], rs[0]["img"]), "voice": [r["k"] for r in rs], "pre": 0.25 if j == 0 else (0.3 if op else 0.6),
             "gap": OPEN_GAP if op else (M_GAP if any(r["emp"] for r in rs) else GAP), "post": 0.35 if op else 0.9,
             "move": {"zoom": [1.0, 1.07] if j % 2 == 0 else [1.07, 1.0]}}
        if j > 0 and prev != "c" and not op: s.update({"tin": "dissolve", "fin": 0.8})
        srcs = [r["src"] for r in rs if r["src"]]
        if srcs:
            s["overlays"] = [{"kind": "caption", "text": " · ".join(dict.fromkeys(label(x) for x in srcs)), "at": 0.4, "pos": "top", "left": 150}]
        shots.append(s); j += 1; prev = rs[0]["kind"]
    shots.append({"type": "finale", "dur": 8.0, "voice": [], "pre": 0.8, "gap": 0.8, "post": 1.0, "nocap": True, "tin": "black",
                  "slogan": "Think like an emperor, every night.", "brand_ko": "Marcus Aurelius  ·  Meditations", "cta": "See you in the next one",
                  "endcard": "v2", "amb": ["wind_2.mp3", 0.12], "sfx": []})
    n = len(shots); q = n // 3
    mus = [{"file": f, "at_shot": a, "offset": 0.3, "start": 0, "until_shot": b, "vol": 0.08, "fin": 4, "fout": 4}
           for f, a, b in [("cinematic_2.mp3", 1, q), ("sad_3.mp3", q, 2 * q), ("cinematic_1.mp3", 2 * q, n)]]
    S = {"root": "../../../..", "gen_dir": "social/side/gen", "sfx_dir": "social/side/ed_long/sfx", "music_dir": "social/side/ed_long/music", "out_dir": "_long",
         "intro": {"logo": "docs/emperor/profile_final.png"}, "monologue_fx": "highpass=f=70,", "narr_fx": "", "voice_gain": {"mono": 3.8, "narr": 1.2, "cast": 1.2},
         "cap_scale": 1.55, "bar": 0, "corner_logo": "scripts/side/ed_long/en/corner_logo_en.png",
         "lang": "en", "id": TAG, "voice_dir": f"social/side/voice_samples/{TAG}", "voice_files": vf, "subs": subs,
         "monologue_voices": [r["k"] for r in R_ if r["emp"]], "music": mus, "shots": shots, "cast_voices": []}
    bad = [x for x in json.dumps(S, ensure_ascii=False).split('"') if re.search(r"[\u3131-\uD7A3]", x)]
    assert not bad, bad
    json.dump(S, open(os.path.join(HERE, f"spec_{TAG}.json"), "w"), ensure_ascii=False, indent=1)
    print("shots", n)


def logo():
    """Top-right logo: the words THE EMPEROR'S DIARY only (Cinzel, gold, thin rules)."""
    from PIL import Image, ImageDraw, ImageFont, ImageFilter
    F = os.environ.get("ED_FONTS", "/root/fonts").rstrip("/") + "/"; k = 3; sz = 27 * k; tr = 4 * k
    f = ImageFont.truetype(F + "Cinzel-SemiBold.ttf", sz); t = "THE EMPEROR'S DIARY"
    d0 = ImageDraw.Draw(Image.new("L", (10, 10))); w = int(sum(d0.textlength(c, font=f) for c in t) + tr * (len(t) - 1))
    rule = 30 * k; gap = 14 * k; Wd = w + 2 * (rule + gap) + 8 * k; Hd = int(sz * 1.7)
    sh = Image.new("RGBA", (Wd, Hd), (0, 0, 0, 0)); im = Image.new("RGBA", (Wd, Hd), (0, 0, 0, 0))
    for layer, col, off in ((sh, (0, 0, 0, 200), 2 * k), (im, (226, 190, 120, 255), 0)):
        d = ImageDraw.Draw(layer); x = 4 * k + rule + gap; y = int(Hd / 2 - sz * 0.62) + off
        for c in t:
            d.text((x + off, y), c, font=f, fill=col); x += d.textlength(c, font=f) + tr
        yl = Hd // 2 + off
        d.line((4 * k + off, yl, 4 * k + rule + off, yl), fill=col, width=k); d.line((Wd - 4 * k - rule + off, yl, Wd - 4 * k + off, yl), fill=col, width=k)
    out = Image.alpha_composite(sh.filter(ImageFilter.GaussianBlur(2 * k)), im).resize((Wd // k, Hd // k), Image.LANCZOS)
    out.save(os.path.join(HERE, "corner_logo_en.png")); print("logo", out.size)


if __name__ == "__main__":
    {"gen": gen, "spec": spec, "logo": logo}[sys.argv[1]]()
