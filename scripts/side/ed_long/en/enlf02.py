"""The Emperor's Diary (EN) long-form enlf02 — list type (B), 5 items.
"They Will NEVER Apologize. Do This Instead | Stoicism"   (2026-12-30 run, publish 2026-12-31 23:00Z = US Eastern Thu 18:00)
English original for a US audience. Narrator Ron, Marcus's own quoted words Robert (voices_en.json).
Quotes: Meditations, George Long (scripts/side/emperor/meditations_long.json), lightly modernised: 8.4 12.16 7.26 2.1 7.29 9.4 10.30 7.22 5.25. Lead book 7.
 No overlap with enlf01 (4.7 9.27 9.42 11.18 12.4 11.13 6.20 6.6 7.15 8.59, lead book 11).
Recorded episodes (3): Epictetus's two handles (Enchiridion 43) · Seneca's nightly review (On Anger 3.36) ·
 Marcus and the revolt of Avidius Cassius (Cassius Dio, Roman History 72.26–28). Everyday scenes are "imagine" level, second person.
The emperor (e) and modern people (m) never share a frame. No bars (spec "bar": 0), logo text only.

From the repository root:
  python3 scripts/side/ed_long/en/enlf02.py gen [img|voice|redo]  → scripts/side/gen/EDLEN261230-enlf02{e,s,q}.json + voices_req.json (tag enlf02)
  python3 scripts/side/ed_long/en/enlf02.py gen voice add          → only the 13 lines added after the first recording (keys a01–a13)
  python3 scripts/side/ed_long/en/enlf02.py spec                  → scripts/side/ed_long/en/spec_enlf02.json
"""
import glob, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
TAG = PFX = "enlf02"; DAY = "261230"
V = json.load(open(os.path.join(HERE, "voices_en.json")))["roles"]
NARR, EMPV = V["N"]["voice_id"], V["M"]["voice_id"]
N_TEMPO, M_TEMPO = 1.0, 0.92          # Marcus's own words a little slower
GAP, M_GAP = 0.75, 1.0
OPEN_N, OPEN_GAP = 4, 0.35            # first 4 lines: tight, item 1 card before 25 s
RETAKE = {"d016": 2}   # 12/30 voice gate piece check: d016 dragging sound 0.62 s → new take
TITLE = "They Will NEVER Apologize. Do This Instead | Stoicism"
THESIS = ("An apology is a line only the other person can write, so waiting for it hands them the key to your peace: stop rehearsing it, "
          "see what it would cost them, leave the wrong where it happened, settle your own side, and forgive without the meeting.")

LIGHT = ("Photorealistic cinematic film still, warm soft natural light, gentle amber and cream tones, medium contrast, bright, not dark, not gloomy, "
         "shallow depth of field, 35mm film look with subtle grain, horizontal 16:9.")
ROMAN = LIGHT + (" Ancient Roman setting only: stone, wood, clay, bronze, wool. No modern objects, no modern furniture, no glass, "
                 "no text, no letters, no readable writing, no logos.")
MODERN = LIGHT + " Present-day United States, ordinary real life, clear faces. No ancient or Roman elements, no text, no readable screens, no logos."
NATURE = LIGHT + " Timeless natural landscape. No buildings, no modern objects, no people, no text, no logos."
EMP_REF = "social/side/gen/ref_emp_face.jpeg"
EMP_ID = ("The man is exactly the person in the reference image: the same face, the same curly grey hair and grey curly beard, "
          "brown tunic and red cloak with a round bronze brooch. Keep his face identical to the reference.")
EMP = "the same man as the reference image (Roman emperor Marcus Aurelius)"
NOP = " Empty scene with no people at all."
LAMP = "small flat open terracotta oil lamp shaped like a shallow saucer with one tiny flame at its spout, no chimney, no lantern, no glass"

A = "a white American woman about 56 with chin-length auburn hair streaked with grey, in a navy blue cardigan"
B = "a Black American man about 60 with a bald head and a short white beard, in a grey quarter-zip sweater"
FRD = "a white American man about 62 with thick grey hair and wire glasses, in a tan sport jacket"
C = "a Latino American man about 52 with short black hair greying at the temples, in a blue work shirt"
BRO = "a Latino American man about 58 with a grey mustache and slicked-back grey hair, in a brown leather jacket"
E = "a white American man about 64 with white hair and a weathered kind face, in a faded denim shirt"

CARDS = {1: ("Stop Writing Their Apology", "They will do the same, even if you burst"),
         2: ("See What It Would Cost Them", "Consider with what opinion he has done wrong"),
         3: ("Leave the Wrong Where It Happened", "Let the wrong stay where it was done"),
         4: ("Settle Your Own Side", "Turn to yourself"),
         5: ("Forgive Without the Meeting", "Soon both of you will die")}

# (scene, kind, [lines...])  kind: e emperor (grok + ref, Roman) / r Roman / n nature / m modern US / c number card
# "M|" = Marcus's own words (Robert). A trailing [book.section] is the on-screen source label. One line = one recording.
G = [
 # ── 0 s: a life scene, then what you get (4 images in the first 20 s)
 (f"{A} standing at a sunny kitchen counter in the morning, looking down at a smartphone held in her hand with a hopeful, anxious face, a small birthday cupcake with one unlit candle on the counter beside her", "m", [
  "It's your birthday, and you check your phone one more time."]),
 ("a smartphone lying face down on a wooden kitchen counter beside a birthday cupcake with one candle and a cold cup of coffee, soft morning window light, quiet lonely mood" + NOP, "m", [
  "Three years, and your sister still hasn't said she's sorry."]),
 (f"{A} standing at a living room window with her arms loosely folded, looking out at a bright winter morning, taking a slow breath, a composed, decided face", "m", [
  "Here are five ways to stop waiting for an apology that is never coming, and get your peace back."]),
 (f"{EMP} sitting on the stone steps of a villa at sunrise with an open papyrus scroll across his knees, a thin reed pen in his hand, looking up from the page with a calm, thoughtful face, golden early light", "e", [
  "Each one comes with a line from Marcus Aurelius, and one thing to do today."]),

 # ── 1. Stop writing their apology [8.4][12.16]
 ("c1", "c", ["Number one. Stop writing their apology for them."]),
 (f"{A} driving a car alone on a suburban road in daylight, seen through the windshield, her lips slightly parted as if speaking to herself, eyes far away, lost in an imagined conversation", "m", [
  "You know the speech by heart, because you wrote it yourself.",
  "In it, she calls. Her voice shakes. She says: I was wrong, and I have thought about it every single day."]),
 (f"{A} lying awake in bed at night staring at the ceiling, one arm behind her head, soft blue moonlight from the window, a tired restless face", "m", [
  "You have played that scene in the car, in the shower, and at three in the morning.",
  "And every time it ends, the phone is still quiet, and it hurts all over again.",
  "You are not only waiting. You are doing her part of the work for her, night after night."]),
 (f"{EMP} standing on a stone rampart of a frontier fort, looking out over a wide river valley with a patient, weathered, realistic face, his arms resting on the stone wall, grey morning sky with warm light on his face", "e", [
  "Marcus Aurelius spent his whole life among people who never admitted a thing.",
  "So he wrote himself a hard little reminder."]),
 (f"{EMP} writing on a papyrus scroll with a thin reed pen at a rough wooden table inside a timber frontier room, a firm, sober face, daylight falling from an open doorway", "e", [
  "M|Consider that men will do the same things nevertheless, even though you should burst. [8.4]",
  "You can burst with waiting. It will not move her one inch."]),
 ("a large old fig tree heavy with ripe purple figs in a sunny ancient Roman walled garden, a clay bowl of figs on a stone bench beneath it" + NOP, "r", [
  "Then he reached for a picture from the orchard.",
  "M|He who would not have the bad man do wrong is like the man who would not have the fig tree bear juice in the figs, and infants cry, and the horse neigh. [12.16]"]),
 ("a clear shallow river flowing steadily around a large grey boulder in morning sunlight, green banks, mist lifting" + NOP, "n", [
  "A fig tree makes figs. A person who cannot say sorry does not say sorry.",
  "That is not approval. It is only an accurate weather report.",
  "And once you believe the forecast, you can stop standing outside without a coat."]),
 (f"{A} sitting at a kitchen table in morning light with both hands around a mug, her eyes closed, breathing out slowly, her shoulders dropping with relief", "m", [
  "So today, when the speech starts playing, interrupt it with one true sentence. She may never say it.",
  "Say it out loud, once. It stings for a second.",
  "And then something in your chest sets down a very heavy bag.",
  "+|It is not giving up on her. It is giving up on a script."]),
 (f"{A} walking along a quiet neighborhood sidewalk in bright winter sunshine in a wool coat and scarf, her hands in her pockets, a lighter, clearer face", "m", [
  "You cannot write another person's lines. You can only stop holding the stage for them.",
  "+|The play was never going to open. You are allowed to go home."]),

 # ── 2. See what it would cost them [7.26][2.1]
 ("c2", "c", ["Number two. See what an apology would cost them."]),
 (f"{B} and {FRD} as business partners standing proudly side by side in front of a small brick storefront workshop on a sunny day, both smiling, arms crossed, a ladder and paint cans beside them", "m", [
  "Imagine a friend of thirty years. The two of you built a small business together.",
  "Then one spring, he walked away, and your best customers went with him."]),
 (f"a wedding reception in a bright banquet hall, {FRD} smiling broadly and shaking hands with {B}, who stands stiff and unsmiling in a dark suit, guests and white flowers blurred behind them", "m", [
  "He never explained. At a wedding last year, he shook your hand and asked about your golf game.",
  "As if nothing had ever happened."]),
 (f"{B} in a dark suit standing alone at the edge of a wedding reception holding a glass, watching the dance floor with a puzzled, wounded, thoughtful face, warm string lights behind him", "m", [
  "And you stood there with one question going around in your head. How does he sleep at night?",
  "+|It is a fair question. It is also one that you will never be able to answer from the outside.",
  "Marcus asked a more useful question."]),
 (f"{EMP} sitting in a quiet stone room lined with wooden shelves of papyrus scrolls, leaning forward with one hand at his beard, thinking carefully, soft side light from an open doorway", "e", [
  "M|When a man has done you any wrong, immediately consider with what opinion about good or evil he has done wrong. [7.26]",
  "M|For when you have seen this, you will pity him, and will neither wonder nor be angry. [7.26]"]),
 (f"{FRD} sitting alone in a leather armchair in a dim home office in the evening, holding a framed photograph in his lap and looking away from it with a guarded, uneasy face, one desk lamp glowing", "m", [
  "In his own story, he is not a man who betrayed a friend.",
  "He is a man who protected his family, or who finally took what he believed he was owed.",
  "To apologize, he would have to tear that story up, and meet a man he does not want to meet.",
  "Some people would rather lose a friend than lose that story."]),
 (f"{EMP} stepping out of a leather army tent at dawn, drawing his red cloak around his shoulders and looking toward the waking camp with a steady, prepared, unsurprised face, pink and gold sky", "e", [
  "Marcus prepared himself for such people before breakfast.",
  "M|Begin the morning by saying to yourself: I will encounter busybodies, the ungrateful, arrogant, deceitful, envious, and unsociable. [2.1]",
  "M|All these things happen to them because of their ignorance of what is good and evil. [2.1]"]),
 ("an ancient Roman bronze theater mask with a fixed smiling face lying on a rough wooden table beside a folded wool cloak, soft window light on a plain stone wall" + NOP, "r", [
  "Ignorance, here, does not mean stupidity. It means a blindness about oneself.",
  "And it is the most common blindness in the world.",
  "+|He is not hiding the truth from you. He is hiding it from himself."]),
 (f"{B} sitting at a wooden desk by a window writing by hand on a yellow legal pad with a pen, reading glasses low on his nose, a focused, calm face, morning light", "m", [
  "So today, take a sheet of paper and finish one sentence. To say sorry, he would have to admit that.",
  "Write whatever comes. That he was afraid. That he was jealous. That he was simply wrong.",
  "You are not excusing him. You are solving the mystery, so that it stops keeping you awake."]),
 (f"{B} walking a golden retriever along a lakeside path in early morning sun, relaxed, a small peaceful smile, mist on the water", "m", [
  "His silence is not a message about your worth. It is a price he is not able to pay.",
  "+|So you can stop waiting for a payment that was never in his pocket."]),

 # ── 3. Leave the wrong where it happened [7.29][9.4] — Epictetus's two handles
 ("c3", "c", ["Number three. Leave the wrong where it happened."]),
 (f"{C} standing in the open front doorway of an old family house, looking with shock into a living room that has been stripped almost bare, a few cardboard boxes on the floor, pale rectangles on the wallpaper where pictures used to hang", "m", [
  "Imagine the week after your father's funeral. You arrive at the house, and your brother has already emptied it."]),
 ("an empty wooden workbench in an old home garage with dusty outlines where tools used to hang on a pegboard, one forgotten work glove lying on the bench, afternoon light through a small window" + NOP, "m", [
  "The watch. The tools. The box of photographs. Gone, and never mentioned again.",
  "+|When you finally ask, he shrugs, and says that somebody had to deal with it."]),
 (f"a Thanksgiving dinner table in a warm American dining room, {C} sitting stiffly and staring across the table with a hard, hurt face at {BRO}, who is carving a turkey and laughing with relatives, unaware", "m", [
  "That was six years ago. But you bring it to every holiday, like an extra chair at the table.",
  "He did it once. You have gone through it a thousand times.",
  "Marcus wrote a short order to himself about that."]),
 (f"{EMP} walking away down a paved Roman road lined with tall cypress trees, seen from the front, his face calm and unburdened, a broken wooden cart wheel left lying at the roadside far behind him, bright morning light", "e", [
  "M|Let the wrong which is done by a man stay there where the wrong was done. [7.29]"]),
 ("a heavy rough grey stone lying alone at the edge of an ancient Roman paved road that runs on into sunny hills, long morning shadows" + NOP, "r", [
  "The wrong happened in one house, on one afternoon. It has an address.",
  "It does not have to ride in your car to every family dinner for the rest of your life.",
  "And Marcus was clear about who is really damaged by it."]),
 (f"{EMP} writing slowly on a scroll at a wooden desk beside an open stone archway that looks onto a sunlit garden, a serious, compassionate face", "e", [
  "M|He who does wrong does wrong against himself. He who acts unjustly acts unjustly to himself, because he makes himself bad. [9.4]",
  "+|The watch is in his drawer. But what the taking did to him, he has to carry everywhere."]),
 ("an old Greek teacher about 70 with a long grey beard and a bald head, in a plain rough brown cloak, sitting on a stone bench in a simple sunlit courtyard with a wooden walking staff across his knees, speaking with one hand raised, kind sharp eyes", "r", [
  "The Stoic teacher Epictetus, whose lessons Marcus read as a young man, gave a picture for this in his handbook.",
  "Everything, he said, has two handles. By one of them it can be carried, and by the other it cannot."]),
 ("a large plain terracotta amphora with two curved handles standing on a stone floor in a shaft of warm sunlight, one handle in light and one in shadow, plain plaster wall behind" + NOP, "r", [
  "If your brother wrongs you, do not pick it up by the handle of the wrong. By that handle, it cannot be carried.",
  "Pick it up by the other one: that he is your brother, and that you were brought up together."]),
 (f"{C} sitting on the tailgate of a pickup truck in a driveway at golden hour, holding a small old photograph in both hands and looking at it with a softened, remembering face", "m", [
  "So today, pick the memory up by the other handle, just once.",
  "Name one thing about this person that is true, and that has nothing to do with the injury.",
  "He taught you to ride a bike. He drove all night when your daughter was born."]),
 (f"{C} and {BRO} standing a little apart at a smoking backyard grill on a sunny afternoon, not hugging, simply talking calmly, each holding a paper plate", "m", [
  "You are not saying the wrong was small. You are refusing to carry it by the sharp end.",
  "+|Keeping the peace at one barbecue is not pretending. It is choosing which handle to hold."]),

 # ── 4. Settle your own side [10.30] — Seneca's nightly review
 ("c4", "c", ["Number four. Settle your own side of it."]),
 (f"{A} sitting on the edge of her bed in the evening beside a bedside lamp, hands clasped in her lap, looking down with an honest, uneasy, searching face", "m", [
  "This one is uncomfortable, so most people skip it.",
  "Go back to the sister who never called.",
  "Was there anything you said, that day or afterward, that you would not want played back to you?"]),
 (f"{A} looking at her own reflection in a bathroom mirror in soft morning light, one hand resting on the sink, a quiet, honest, unflinching expression", "m", [
  "Maybe it was one sentence at the funeral.",
  "Maybe it was three years of telling the story so that you come out of it spotless.",
  "Marcus used other people's faults as a mirror."]),
 (f"{EMP} sitting alone on a stone bench beside a still garden pool in a villa courtyard, looking down at the water with a humble, honest, reflective face, soft afternoon light", "e", [
  "M|When you are offended at any man's fault, immediately turn to yourself, and reflect in what like manner you err yourself. [10.30]",
  "M|For by attending to this, you will quickly forget your anger. [10.30]"]),
 ("a round polished ancient Roman bronze hand mirror lying on a folded linen cloth on a wooden table, warm light glinting softly on the metal, plain stone wall behind" + NOP, "r", [
  "This is not about taking the blame for what they did. Their part is still theirs.",
  "It is about the only page of the ledger that you are able to close.",
  "+|And oddly, it is the page that brings the most relief."]),
 ("a heavyset bald clean-shaven Roman man about 62 with a round face and a double chin, in a plain cream wool tunic, sitting on the edge of a simple wooden bed in a dim stone bedroom at night, eyes lowered in thought, one small clay oil lamp burning low on a stool", "r", [
  "The philosopher Seneca describes doing exactly this, every night, in his book On Anger.",
  "When the lamp had been taken away and the house was quiet, he went back over his whole day.",
  "He says that he hid nothing from himself, and passed nothing by.",
  "And he ended by telling himself: I pardon you this time. See that you do not do it again."]),
 (f"{A} sitting at a small writing desk by a window in the morning, writing a short note by hand on a plain card with a pen, a steady, sincere face", "m", [
  "So today, look for your one percent.",
  "If you find it, own it in one plain sentence, with no but attached. I am sorry for what I said that day.",
  "Send it, or simply say it aloud in an empty room. Only, do not send it as bait."]),
 ("morning fog lifting off a wide green meadow as the sun rises behind a line of trees, golden light spreading over wet grass" + NOP, "n", [
  "If an apology comes back, good. If nothing comes back, you are still free.",
  "Your side of the street is clean, and that was the only side you ever owned."]),
 (f"{A} dropping an envelope into a blue street mailbox on a sunny sidewalk, a calm, relieved half smile, bare winter trees behind her", "m", [
  "The person who is able to say sorry is never the weaker one in the room.",
  "+|It takes strength to go first, and it takes more to expect nothing back."]),

 # ── 5. Forgive without the meeting [7.22] — Marcus and Avidius Cassius
 ("c5", "c", ["Number five. Forgive without the meeting."]),
 (f"{E} sitting alone on a wooden bench under a large bare oak tree on a quiet grassy hillside in autumn, his hands folded, looking into the distance with a sad, unfinished expression, fallen leaves on the ground", "m", [
  "Sometimes the apology is not late. It is impossible.",
  "The person has died, or has gone out of your life for good.",
  "+|There is no one left to call, and no door to knock on.",
  "And then it can feel as if the case will stay open forever."]),
 (f"{EMP} standing on a low wooden platform in an army camp, speaking calmly with one open hand raised to ranks of Roman legionaries seen from behind in the foreground, leather tents and standards behind him, overcast daylight", "e", [
  "Marcus knew this from the hardest year of his reign.",
  "The historian Cassius Dio records that one of his best generals, Avidius Cassius, declared himself emperor in the east.",
  "Marcus spoke to his soldiers, and told them there was one thing he was afraid of.",
  "That Cassius might die before he had the chance to forgive him."]),
 ("a lone Roman cavalry messenger in a brown cloak galloping on a dark horse along a dusty road through dry golden hills, seen from the side, dust rising behind the hooves, hot afternoon light", "r", [
  "And that is exactly what happened.",
  "A few months into the revolt, Cassius was killed by one of his own officers. The two men never met again."]),
 (f"{EMP} standing inside a leather command tent with his face turned away and his eyes closed, one hand raised in quiet refusal, a grieved, dignified expression, soft daylight through the tent opening", "e", [
  "When the head was brought to Marcus, Dio says that he would not look at it, and ordered it to be buried."]),
 (f"{EMP} sitting alone at a wooden table at night with his hands folded on a closed scroll, a {LAMP} beside him, a sorrowful but peaceful face, rough tent wall behind", "e", [
  "There was no confession. There was no meeting. There was never an apology.",
  "And he forgave him anyway, alone.",
  "He had already written down how that is done."]),
 (f"close portrait of {EMP} looking slightly off-frame with gentle, forgiving, tired eyes, soft warm evening light on his face, a blurred stone colonnade behind him", "e", [
  "M|It is peculiar to man to love even those who do wrong. And this happens if, when they do wrong, it occurs to you that they are kinsmen, and that they do wrong through ignorance and unintentionally. [7.22]",
  "M|And that soon both of you will die; and above all, that the wrongdoer has done you no harm, for he has not made your ruling faculty worse than it was before. [7.22]"]),
 ("red and gold autumn leaves drifting slowly on the dark surface of a quiet forest stream, soft sunlight through the trees" + NOP, "n", [
  "Soon both of you will die. Marcus did not mean that as a threat. He meant it as a sense of proportion.",
  "And your ruling faculty, the part of you that chooses, is exactly as good as it was before they ever touched your life.",
  "+|Nothing they did reached that part. And nothing they failed to say can reach it either."]),
 (f"{E} sitting at a kitchen table in warm lamplight writing a long letter by hand on plain paper with a pen, a concentrated, emotional face, a cup of coffee beside him", "m", [
  "So today, write the letter that you will never send.",
  "Say what happened. Say what it cost you. Leave nothing polite in it.",
  "Then write one last line: I am not waiting anymore."]),
 (f"{E} standing on a back porch in fresh morning light, holding a folded sheet of paper in one hand and looking out over a frosty yard with a calm, released, lighter face", "m", [
  "Fold it, and put it somewhere you will not look.",
  "+|You do not need them in the room for this. You never did.",
  "Forgiveness is not a prize that they earn. It is a door that you stop guarding."]),

 # ── recap + close (under 20 s after the recap)
 (f"{A} sitting in a wooden chair on a sunny front porch wrapped in a blanket with a mug of tea, relaxed and content, no phone in sight, a peaceful face", "m", [
  "So, five things. Stop writing their apology. See what it would cost them. Leave the wrong where it happened.",
  "Settle your own side. And forgive without the meeting."]),
 (f"{EMP} walking alone through a field of tall golden grass at sunrise, his red cloak moving in the wind, a free, steady, kind face, low golden light", "e", [
  "M|Does another do me wrong? Let him look to it. He has his own disposition, his own activity. [5.25]"]),
 (f"{A} laughing warmly with two women friends of her own age around a kitchen table with a birthday cake and lit candles, bright cheerful afternoon light", "m", [
  "The phone may stay quiet on your next birthday, too. But you will not be standing by the door."]),
]

# Thumbnail candidates (always new scenes; composition differs from enlf01: emperor large on the right, words left, lower-right corner clean)
THV_TAIL = (" Ancient Roman setting only: stone, wood, clay, bronze, wool. No modern objects, no glass. Photorealistic cinematic film still, shallow depth of field. "
            "Composition for a horizontal 16:9 frame: the man is on the right side, head and shoulders large, his face filling the right 40 percent of the frame with eyes in the upper third; "
            "the left half of the frame is a dark, soft, out-of-focus background with empty space. High contrast, dramatic rim light on his face. No text, no letters, no logos.")
THUMBS = {
 f"{PFX}te_1": ("He looks down and to the side with sad, patient, waiting eyes and closed lips, as if listening for footsteps that do not come, "
                "a dark empty stone doorway far behind him with deep emerald-green shadows and one shaft of pale gold daylight." + THV_TAIL),
 f"{PFX}te_2": ("He looks straight at the camera with firm, clear, finished eyes and the smallest calm smile, a man who has stopped waiting, "
                "behind him a dark stone hall glowing with deep violet dusk light and warm gold candle points." + THV_TAIL),
 f"{PFX}te_3": ("He turns his head away from the camera in profile with his eyes closed and his chin level, a dignified, grieving but peaceful face, "
                "pale misty grey-white morning light behind him over dark pine hills, cold silver tones with a warm gold edge on his cheek." + THV_TAIL),
 f"{PFX}te_4": ("He holds a small rolled sealed letter against his chest with one hand and looks at the camera with gentle, forgiving, serious eyes, "
                "a dark emerald-green cypress garden at dusk behind him with soft gold light." + THV_TAIL),
 f"{PFX}te_5": ("He looks at the camera with raised eyebrows and a direct, questioning, challenging look, lips slightly parted as if about to speak a hard truth, "
                "behind him a dark wall of deep burgundy-brown shadow with one bright gold oil-lamp glow." + THV_TAIL),
 f"{PFX}te_6": ("He looks upward and away into the distance with hopeful, released, clear eyes and a faint smile, "
                "behind him a dark teal sea horizon at dawn with a thin line of bright gold light." + THV_TAIL),
}

REDO = {   # 12/30 grid check: s_26 tools were still hanging (line says they are gone) · s_39 the mirror looked like a glass magnifier · s_31 the staff looked like a modern cane
 "enlf02s_26": "a completely bare wooden workbench in an old home garage, the wall above it is an empty pegboard with nothing hanging on it, only bare metal hooks and faint dusty outlines, one forgotten work glove on the bench, afternoon light through a small window" + NOP,
 "enlf02s_39": "a round solid polished bronze disc with a short bronze handle, an ancient Roman metal hand mirror with a dull golden shine, lying on a folded linen cloth on a rough wooden table, solid metal with no glass and no lens, plain stone wall behind" + NOP,
 "enlf02s_31": "an old Greek teacher about 70 with a long grey beard and a bald head, in a plain rough brown cloak, sitting on a stone bench in a simple sunlit courtyard, speaking with one hand raised, kind sharp eyes, a long straight rough tree-branch staff leaning against the wall beside him",
}
SRC_RE = re.compile(r"\s*\[([^\]]+)\]\s*$")


def prompt_of(scene, kind):
    if kind == "e": return EMP_ID + " " + scene + ". " + ROMAN
    return scene + ". " + {"r": ROMAN, "n": NATURE, "m": MODERN}[kind]


def rows():
    out = []; n = 0; na = 0
    for g, (scene, kind, lines) in enumerate(G, 1):
        if kind == "c": img = scene
        else:
            img = f"{PFX}{'e' if kind == 'e' else 's'}_{g:02d}"
            if img in REDO: img, scene = PFX + "r_" + img.split("_", 1)[1], REDO[img]
        for t in lines:
            add = t.startswith("+|"); t = t[2:] if add else t   # "+|" = line added after the first recording (12/30: first cut ran 11:25, under 12 min) — own key a01…, so d-keys keep their recordings
            if add: na += 1; k, kn = f"a{na:02d}", 900 + na
            else: n += 1; k, kn = f"d{n:03d}", n
            emp = t.startswith("M|"); t = t[2:] if emp else t
            m = SRC_RE.search(t); src = m.group(1) if m else None
            out.append({"k": k, "n": kn, "g": g, "img": img, "scene": scene, "kind": kind, "emp": emp,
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
FIX = {}
SKIP = set()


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
                       "tempo": M_TEMPO if r["emp"] else N_TEMPO, **({"take": RETAKE[r["k"]]} if rt and "add" not in sys.argv else {})})
        json.dump({"requested": "2026-12-30T16:20", "note": "enlf02 EN long-form list type · narrator Ron 1.0 · Marcus Robert 0.92", "tag": TAG, "keep": True,
                   "lang": "eng", "model": "ssfm-v30", "emotion": "tonedown", "tempo": 1.0, "voices": [v for v in VV if (v["name"].startswith("a") if "add" in sys.argv else (not RETAKE or v["name"] in RETAKE))]},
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
