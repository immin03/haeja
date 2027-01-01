"""The Emperor's Diary (EN) long-form enlf03 — sleep type (E), about 50-55 minutes.
"Let Go of What They Did TODAY (Sleep) | Marcus Aurelius"   (2027-01-01 run, publish 2027-01-03 02:00Z = US Eastern Sat 21:00)
English original for a US audience. Narrator Ron (slow), Marcus's own quoted words Robert (slower) — voices_en.json.
Quotes: Meditations, George Long (scripts/side/emperor/meditations_long.json), lightly modernised. Lead book 4:
 4.3 4.11 4.18 4.24 4.25 4.26 4.43 4.49 · 3.10 5.2 5.23 6.11 6.39 6.48 6.52 7.8 7.28 7.47 7.54 8.36 8.47 8.51 9.6 9.13 9.20 9.38 10.5 12.22 12.26
 No overlap with enlf01 (4.7 9.27 9.42 11.18 12.4 11.13 6.20 6.6 7.15 8.59) or enlf02 (8.4 12.16 7.26 2.1 7.29 9.4 10.30 7.22 5.25; lead book 7).
No recorded anecdotes are claimed: the camp on the Danube is "picture…" level; everyday scenes are "maybe…" level, second person.
Straight into the text (no intro). First 4 lines: 4 images in about 20 s; after that every scene fades slowly through black, long pauses, music very low.
The emperor (e) and modern people (m) never share a frame. No bars (spec "bar": 0), logo text only.
Reuse (kind u): Roman-night / nature-night scenes made for an earlier sleep long-form (lf6*), body only, never in the first minute or thumbnails.

From the repository root:
  python3 scripts/side/ed_long/en/enlf03.py gen [img|voice|redo]  → scripts/side/gen/EDLEN270101-enlf03{e,s}.json + voices_req.json (tag enlf03)
  python3 scripts/side/ed_long/en/enlf03.py spec                  → scripts/side/ed_long/en/spec_enlf03.json
  python3 scripts/side/ed_long/en/enlf03.py est                   → line / word count and a length estimate
"""
import glob, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
TAG = PFX = "enlf03"; DAY = "270101"
V = json.load(open(os.path.join(HERE, "voices_en.json")))["roles"]
N_TEMPO, M_TEMPO = 0.86, 0.82         # sleep type: slow narrator, Marcus's own words slower still
GAP = float(os.environ.get("ENLF03_GAP", "3.3"))   # long pauses between lines
OPEN_N = 4                            # first 4 lines: one image each, tight
RETAKE = {"s089": 2, "s212": 2, "s273": 2, "s295": 2}   # 1/1 piece check: dragging sound (s089 0.70 s, s212 0.65 s), held middle (s273 1.76 s), held ending (s295 1.38 s) → new takes
TITLE = "Let Go of What They Did TODAY (Sleep) | Marcus Aurelius"
THESIS = ("What people did today is finished and stays where it happened; the only part that came home with you is your opinion of it, "
          "and an opinion can be set down for the night — so retire into the little territory of your own mind, and be quiet at last.")

NIGHT = ("Photorealistic cinematic film still of a peaceful evening or night scene that is still softly bright and warm: glowing amber lamplight "
         "and gentle warm moonlight, details clearly visible, honey and cream tones, calm and cozy, not dark, not gloomy, low contrast, "
         "shallow depth of field, 35mm film look with subtle grain, horizontal 16:9.")
ROMAN = NIGHT + (" Ancient Roman setting only: stone, wood, clay, bronze, wool. No modern objects, no modern furniture, no glass, "
                 "no text, no letters, no readable writing, no logos.")
MODERN = NIGHT + " Present-day United States, an ordinary comfortable home at night, clear face. No ancient or Roman elements, no text, no readable screens, no logos."
NATURE = NIGHT + " Timeless natural landscape. No buildings, no modern objects, no people, no text, no logos."
EMP_REF = "social/side/gen/ref_emp_face.jpeg"
EMP_ID = ("The man is exactly the person in the reference image: the same face, the same curly grey hair and grey curly beard, "
          "brown tunic and red cloak with a round bronze brooch. Keep his face identical to the reference.")
EMP = "the same man as the reference image (Roman emperor Marcus Aurelius)"
NOP = " Empty scene with no people at all."
LAMP = "small flat open terracotta oil lamp shaped like a shallow saucer with one tiny flame at its spout, no chimney, no lantern, no glass"
A = "a white American woman about 58 with shoulder-length grey-blonde hair, in a soft oatmeal-colored sweater"

# (scene, kind, [lines...])  kind: e emperor (grok + ref) / r Roman night / n nature night / m modern US night / u reuse an existing image id
# "M|" = Marcus's own words (Robert). A trailing [book.section] is the on-screen source label. One line = one recording.
G = [
 # ── 0 s: a life scene, then what the hour is (4 images in about 20 s)
 (f"{A} lying awake in bed at night on her back, eyes open, looking at the ceiling with a tired, troubled, thinking face, a warm bedside lamp glowing beside her, soft cream bedding", "m", [
  "The house is finally quiet, but the thing they said today is still talking."]),
 ("a smartphone lying face down on a wooden nightstand beside a glowing warm bedside lamp, a pair of reading glasses and a glass of water, a rumpled bed edge in the soft background, late at night" + NOP, "m", [
  "You have answered it nine different ways, and it is almost midnight."]),
 (f"{A} sitting on the edge of her bed at night in warm lamplight, her eyes closed, letting out a slow breath, her shoulders lowering, a face beginning to relax", "m", [
  "For the next hour, you do not have to answer it at all."]),
 (f"{EMP} sitting beside a {LAMP} on a rough wooden table inside a leather army tent at night, an unrolled papyrus scroll under his hand, looking toward the camera with a calm, kind, tired face", "e", [
  "We will set down what people did today, one piece at a time, with the night notes of Marcus Aurelius."]),

 # ── A. settle
 ("lf6s_02", "u", [
  "Let your shoulders come down from your ears.",
  "Let your jaw loosen, and let your tongue rest.",
  "Let your hands open, wherever they are lying.",
  "Breathe in slowly, through your nose.",
  "And let it go, a little longer than it came.",
  "Once more. Breathe in, slowly.",
  "And let it all the way out."]),
 ("a wide calm meadow at late dusk under a soft peach and lavender sky, tall grass barely moving, a thin low mist, the first few stars appearing" + NOP, "n", [
  "There is nothing you need to do well tonight.",
  "You do not need to follow every word.",
  "If you drift away and come back, that is fine.",
  "If you fall asleep halfway through, that is fine too.",
  "Nothing here will be on a test.",
  "You only have to lie here, and let a voice go by."]),

 # ── B. the retreat [4.3]
 ("lf6m_12", "u", [
  "Picture an army camp, far in the north, beside a cold river called the Danube.",
  "The noise of the day is over. The reports, the complaints, the arguments.",
  "The fires are burning low, and the tents are quiet.",
  "In one of them, a small lamp is still awake."]),
 (f"{EMP} writing slowly on a papyrus scroll with a thin reed pen at a rough wooden camp table inside a leather tent at night, a {LAMP} beside his hand, a peaceful, concentrated face", "e", [
  "A tired man sits beside it, and writes a few lines to himself.",
  "He is not writing for anyone else. He is trying to settle his own mind.",
  "This is one of the things he wrote.",
  "M|People look for getaways: country houses, seashores, and mountains. You, too, often desire such things. [4.3]",
  "M|But you have the power to retreat into yourself whenever you choose. [4.3]",
  "M|Nowhere can a person find more peace, or more freedom from trouble, than within their own soul. [4.3]",
  "There was no seashore to escape to from that camp.",
  "So he learned to go somewhere that needed no road."]),
 ("lf6n_04", "u", [
  "You do not have to drive anywhere tonight.",
  "You do not need the ocean, or a cabin in the mountains.",
  "The quiet place he is talking about is behind your own closed eyes.",
  "It has been there all day, waiting under the noise.",
  "Nobody who bothered you today has a key to it.",
  "They were never inside it. They only stood at the gate, and made noise."]),
 ("lf6s_13", "u", [
  "M|Tranquility is nothing more than a good ordering of the mind. [4.3]",
  "M|So constantly give yourself this retreat, and renew yourself. [4.3]",
  "A good ordering. Not an empty mind.",
  "Only a mind with things put back where they belong.",
  "So tonight, we will put a few things back where they belong."]),

 # ── C. the words [4.3][8.47]
 (f"{EMP} seated on a wooden bench in a softly lamplit stone room at night, looking up from a scroll on his knees with a calm, attentive, listening face, one hand resting open on the page", "e", [
  "Start with the words. The sentence somebody said to you today.",
  "Maybe it was a joke with a small hook in it.",
  "Maybe it was a tone of voice, from someone who should know better.",
  "Maybe it was only a look, across a room.",
  "You can probably still hear it exactly.",
  "Notice something about it, though. It is not being said now.",
  "The room where it was said is dark and empty.",
  "The person who said it is somewhere else, thinking about something else.",
  "The only place it is still being said is inside your own head."]),
 ("lf6n_36", "u", [
  "Marcus kept two thoughts ready for nights like this. Here is the first.",
  "M|Things do not touch the soul, for they are external and remain unmoving; but our disturbances come only from the opinion which is within. [4.3]",
  "The words stayed where they were spoken. They did not follow you home.",
  "What followed you home was your opinion of them.",
  "That they mean you are small. That everyone noticed. That something has to be done.",
  "And an opinion is a thing you are holding. It is not a thing that is holding you."]),
 ("lf6s_10", "u", [
  "M|If you are pained by any external thing, it is not this thing that disturbs you, but your own judgment about it. [8.47]",
  "M|And it is in your power to wipe out this judgment now. [8.47]",
  "He does not say the thing was pleasant. He does not say it was fair.",
  "He only says where the pain is coming from tonight.",
  "And that is good news, because tonight is the only place you can reach.",
  "You cannot unsay their sentence. You can stop repeating it for them.",
  "So let it be said one last time, if it has to be.",
  "And then, let the room go quiet."]),

 # ── D. the person [4.26][9.38]
 (f"{EMP} walking slowly along a moonlit stone colonnade at night with his hands clasped behind his back, seen from the front, a thoughtful, unhurried, gentle face, small oil flames glowing in wall niches", "e", [
  "Now the person. The one who did it.",
  "Maybe someone took credit for your work today.",
  "Maybe someone cut you off, in traffic, or in the middle of a sentence.",
  "Maybe someone you love was short with you, and did not even notice.",
  "Part of you is still in a courtroom, building the case against them.",
  "You have the evidence. You have the witnesses. You have the closing speech.",
  "But the court is closed for the night. The judge has gone home."]),
 ("lf6n_48", "u", [
  "Here is what Marcus told himself, when his own case would not rest.",
  "M|Do not disturb yourself. Make yourself all simplicity. [4.26]",
  "M|Does anyone do wrong? It is to himself that he does the wrong. [4.26]",
  "Whatever they did today, they are the one who has to be the person who did it.",
  "They take that home with them. You do not have to carry it as well."]),
 ("lf6s_17", "u", [
  "And in another place, he adds one small, honest sentence.",
  "M|If any man has done wrong, the harm is his own. But perhaps he has not done wrong. [9.38]",
  "Perhaps. It is such a gentle word.",
  "Perhaps they were tired. Perhaps they were frightened of something you could not see.",
  "Perhaps they heard a different conversation than the one you were having.",
  "You do not have to decide tonight. That is the whole relief of the word.",
  "The case can stay open on the desk, and you can still lie down."]),

 # ── breath 1
 ("lf6s_05", "u", [
  "Come back to your breath for a moment.",
  "You do not have to change it. Only notice it.",
  "The air comes in, cool. It goes out, a little warmer.",
  "Like a small tide, in a very quiet harbor.",
  "Nobody is asking you for anything right now.",
  "In, and slowly out again."]),

 # ── E. leave it there [9.20][4.11]
 ("a large dim ancient Roman stone hall at night, completely empty, a single dark wool cloak lying dropped on the stone floor in a soft pool of warm light from small oil flames in wall niches, long quiet shadows" + NOP, "r", [
  "M|It is your duty to leave another man's wrongful act there where it is. [9.20]",
  "There where it is. It has a place, and the place is not your bedroom.",
  "It happened in an office, or a kitchen, or a parking lot.",
  "Picture that place now, with the lights off.",
  "The chairs are pushed in. The floor is empty. Nobody is there.",
  "What happened there is lying on the floor, like a coat that somebody dropped."]),
 (f"{EMP} standing in the open doorway of a stone house at night, one hand on the wooden door, glancing back over his shoulder toward the camera with a calm, settled, finished face, warm lamplight inside, soft moonlight outside", "e", [
  "You do not have to go back and pick it up.",
  "You do not have to fold it, or clean it, or return it to its owner.",
  "You can leave it there, and close the door softly, and walk away.",
  "It will still be theirs in the morning."]),
 ("lf6n_23", "u", [
  "There is one more thing that tends to come home with us.",
  "Not what they did, but how they see us.",
  "We start to look at ourselves through their eyes.",
  "M|Do not have such an opinion of things as he has who does you wrong, or such as he wishes you to have, but look at them as they are in truth. [4.11]",
  "Someone treated you as if you did not matter.",
  "That was their opinion, for one moment, on one day.",
  "You are not required to adopt it."]),
 ("lf6s_35", "u", [
  "Look at things as they are in truth.",
  "In truth, you got up this morning, and did what the day asked.",
  "In truth, there are people who are glad that you exist.",
  "In truth, you are the same person you were before they opened their mouth.",
  "Their opinion is weather. It passed over. You are the ground."]),

 # ── F. the neighbor [4.18]
 (f"close view of {EMP} writing on a papyrus scroll with a thin reed pen by the warm light of a {LAMP}, his face lowered in quiet concentration, a plain rough stone wall behind him", "e", [
  "Most of what tired you today was not your own work.",
  "It was watching. What did she mean by that. Why did he not answer. What are they saying now.",
  "It is tiring to keep watch over other people's minds.",
  "It is a second job, and nobody pays you for it.",
  "M|How much trouble he avoids who does not look to see what his neighbor says or does or thinks, but only to what he does himself, that it may be just and pure. [4.18]",
  "How much trouble. You can almost hear him sigh."]),
 ("lf6n_18", "u", [
  "Tonight, you are off duty.",
  "You do not need to know what anyone thinks of you at this hour.",
  "Most of them are asleep. The rest are worrying about what someone thinks of them.",
  "Their thoughts are their own small rooms, with the doors closed. Let them stay closed.",
  "The only thing left on your list is very short.",
  "To lie here, and breathe, and mean no harm to anyone.",
  "That is just, and that is pure, and that is enough for one night."]),

 # ── G. the rehearsed argument [6.52][5.2]
 ("lf6s_26", "u", [
  "Maybe there is a conversation you keep practicing.",
  "The one where you finally say it perfectly, and they finally understand.",
  "You have given that speech many times today. They have not heard it once.",
  "It feels like doing something. It is really a wheel, turning in the dark.",
  "M|It is in our power to have no opinion about a thing, and not to be disturbed in our soul; for things themselves have no natural power to form our judgments. [6.52]",
  "No opinion. Just for tonight."]),
 (f"{EMP} sitting on a stone bench in a quiet walled garden at night with his eyes closed and his hands folded loosely in his lap, a serene, resting face, a {LAMP} on the bench beside him, warm moonlight on the leaves", "e", [
  "You are allowed to not have a position on what happened.",
  "You are allowed to not know what you will say tomorrow.",
  "The thing itself is not asking you for a verdict. It is only a thing that happened.",
  "M|How easy it is to repel and to wipe away every impression which is troublesome or unsuitable, and immediately to be in all tranquility. [5.2]",
  "He says easy. Most nights, it does not feel easy.",
  "But think about how a thought actually leaves.",
  "You do not push it out. You simply do not pick it up again."]),
 ("a closed heavy wooden door in a plain stone wall of an ancient Roman house at night, seen from inside a quiet room, a warm line of light along the floor, a folded wool blanket on a wooden stool beside the door" + NOP, "r", [
  "It comes to the door. You notice it. You leave the door closed.",
  "It will probably knock again. That is all right.",
  "Each time, you just do not get up.",
  "After a while, the knocking gets softer, and farther apart."]),

 # ── H. return [6.11][7.28]
 ("a small ancient wooden lyre with gut strings resting on a wool cloth on a wooden stool in a softly lamplit stone room at night, warm light on the curved wood, plain plaster wall behind" + NOP, "r", [
  "If you got upset today, that is not a failure.",
  "Marcus did not expect to stay calm through everything. He expected to be knocked off balance.",
  "What he practiced was the coming back.",
  "M|When you have been compelled by circumstances to be disturbed in a manner, quickly return to yourself, and do not continue out of tune longer than the compulsion lasts. [6.11]",
  "M|For you will have more mastery over the harmony by continually recurring to it. [6.11]",
  "Out of tune. He is thinking of an instrument.",
  "A string gets pulled too tight during the day. Nobody blames the string.",
  "You only loosen it again, gently, until it sounds like itself."]),
 ("lf6s_40", "u", [
  "The thing that pulled at you is over. It ended hours ago.",
  "You do not have to stay out of tune any longer than it lasted.",
  "So come back. You have done this before. You know the way.",
  "M|Retire into yourself. The rational principle which rules has this nature, that it is content with itself when it does what is just, and so secures tranquility. [7.28]",
  "Content with itself. Not with how the day went. Not with what other people did.",
  "Only with this: that as far as you could manage, you tried to do right.",
  "If you fell short somewhere, tomorrow is a place where that can be mended.",
  "Tonight, there is nothing to mend. Tonight, you only come home."]),

 # ── body
 ("lf6s_46", "u", [
  "Let that settle, and come down into your body.",
  "Feel your feet, at the far end of the bed. Let them be heavy.",
  "Let your legs be heavy, as if the mattress were holding them for you.",
  "Let your back spread out, and your stomach soften.",
  "Let your chest rise and fall without any help from you.",
  "Let your arms grow heavy, all the way down to the fingertips.",
  "Let the small muscles around your eyes let go.",
  "Your forehead is smooth. There is nothing left to frown at.",
  "The bed is holding all of you now. You do not have to hold anything."]),

 # ── I. promontory, waveless bay [4.49][12.22]
 ("a rugged natural rocky headland standing out into the sea at dusk, white waves breaking softly against its base and falling back, warm gold and rose sky, only rock, water and sky, nothing built, no lighthouse, no tower, no lights" + NOP, "n", [
  "Think of a piece of coast you have seen, or one you can imagine.",
  "A point of rock, standing out into the sea.",
  "All day long, the waves come in against it. Some of them are big.",
  "They strike, and they rise up white, and they fall back.",
  "The rock does not argue with them. It does not chase them out to sea.",
  "It does not take any of them personally.",
  "M|Be like the promontory against which the waves continually break, but it stands firm and tames the fury of the water around it. [4.49]"]),
 ("lf6m_19", "u", [
  "Today, some waves came in against you.",
  "A hard word. A cold shoulder. A door closed a little too loudly.",
  "They rose, and they fell back. And you are still here.",
  "You did not have to defeat them. You only had to remain.",
  "And look. You have remained."]),
 (f"{EMP} standing on a quiet stone quay beside perfectly calm harbor water at dusk, his red cloak hanging still, looking out over the flat water with a relieved, peaceful face, soft rose and gold light", "e", [
  "And now the tide is going out.",
  "Marcus had another picture of the sea, for the end of the day.",
  "M|Consider that everything is opinion, and opinion is in your power. [12.22]",
  "M|Take away then, when you choose, your opinion, and like a mariner who has doubled the promontory, you will find calm, everything stable, and a waveless bay. [12.22]"]),
 ("lf6s_49", "u", [
  "A sailor comes around the headland, out of the wind.",
  "Behind the rock, the water is suddenly flat.",
  "The storm is still out there somewhere. But it is not in here.",
  "The boat slows down. The sail hangs loose. The ropes stop creaking.",
  "Let yourself come around that point now.",
  "Let the wind drop behind you.",
  "Here is the waveless bay. You can put down the oars."]),

 # ── J. the spring [8.51]
 ("a small natural spring of perfectly clear water welling up among mossy rocks and ferns at dusk, ripples spreading gently over clean pebbles, warm golden light through the leaves" + NOP, "n", [
  "One more picture, and it is a small one.",
  "A spring of clear water, coming up out of the ground.",
  "M|If a man should stand by a clear, pure spring, and curse it, the spring never ceases sending up drinkable water. [8.51]",
  "M|And if he should cast clay into it, or filth, it will speedily disperse them and wash them out, and will not be at all polluted. [8.51]",
  "Somebody stood at the edge of your day, and said something unkind.",
  "Maybe they threw in a handful of mud.",
  "For a little while, the water was cloudy. That is only natural."]),
 ("lf6s_41", "u", [
  "But a spring does not hold on to what is thrown into it.",
  "It does not need to be cleaned. It only needs to keep being a spring.",
  "Fresh water keeps rising from underneath, and the mud is carried off downstream.",
  "By morning, you would not know that anyone had been there.",
  "You do not have to scrub this day out of yourself.",
  "Just lie still, and let the clear water keep coming up.",
  "M|How then shall you possess a perpetual fountain, and not a mere well? By forming yourself hourly to freedom joined with contentment, simplicity and modesty. [8.51]"]),

 # ── K. the river of time [4.43][5.23]
 ("lf6s_24", "u", [
  "Now let the whole day begin to move away from you.",
  "M|Time is like a river made up of the events which happen, and a violent stream; for as soon as a thing has been seen, it is carried away, and another comes in its place, and this will be carried away too. [4.43]",
  "This morning is already far downstream.",
  "The thing that happened at noon has gone around the bend.",
  "Even this evening is drifting, slowly, out of sight."]),
 (f"{EMP} sitting on a grassy riverbank at dusk with his arms resting on his knees, watching the slow water with a soft, patient, untroubled face, reeds beside him, warm rose light on the river", "e", [
  "You are sitting on the bank. You do not have to wade in after any of it.",
  "Watch the unkind word float past, like a leaf.",
  "Watch the awkward silence float past.",
  "Watch your own sharp reply float past, if there was one. You can let that go too.",
  "M|Often think of the rapidity with which things pass by and disappear, both the things which are and the things which are produced. [5.23]",
  "M|For substance is like a river in a continual flow, and the activities of things are in constant change, and there is hardly anything which stands still. [5.23]"]),
 ("lf6s_07", "u", [
  "Hardly anything stands still. That can sound sad. Tonight, it is a kindness.",
  "It means that today's trouble is not a wall. It is water.",
  "A month from now, you may have to work to remember what it was.",
  "A year from now, it may be one small bend in a long river.",
  "M|The universe is transformation: life is opinion. [4.3]",
  "It is already changing into something else. Let it."]),

 # ── L. tomorrow [7.8][8.36]
 ("lf6s_47", "u", [
  "Maybe it is not today that is keeping you up. Maybe it is tomorrow.",
  "You will have to see that person again.",
  "Sit across from them. Pass them in the hallway. Answer the phone when they call.",
  "And your mind wants to go there now, and fight it in advance.",
  "M|Let not future things disturb you, for you will come to them, if it shall be necessary, having with you the same reason which now you use for present things. [7.8]"]),
 (f"{EMP} sitting on the edge of a simple wooden camp bed inside a leather tent at night, a wool blanket over his knees, looking at the small flame of a {LAMP} on a stool with a calm, unworried face", "e", [
  "You will come to them. Not tonight. When it is time.",
  "And you will not arrive empty-handed.",
  "The same good sense that carried you through today will be there in the morning.",
  "It does not need to be used up tonight, in the dark, on a meeting that has not happened.",
  "Tomorrow's version of you will handle tomorrow.",
  "That person will know more than you know now.",
  "M|Do not disturb yourself by thinking of the whole of your life. [8.36]",
  "M|Remember that neither the future nor the past pains you, but only the present. [8.36]"]),
 ("lf6n_44", "u", [
  "Only the present. And look at what the present actually is.",
  "A bed. A pillow. A blanket. A quiet room.",
  "Air, coming in, and going out.",
  "There is no difficult person in this room.",
  "There is no meeting in this room. There is no argument.",
  "There is only this breath, and then the next one.",
  "This much, you can carry. This much, anyone can carry."]),

 # ── M. few things [4.24]
 ("lf6n_09", "u", [
  "M|Occupy yourself with few things, says the philosopher, if you would be tranquil. [4.24]",
  "M|For the greatest part of what we say and do being unnecessary, if a person takes this away, he will have more leisure and less uneasiness. [4.24]",
  "He gave himself one question to ask.",
  "M|Is this one of the unnecessary things? [4.24]",
  "Going over what they said, one more time. Is this one of the unnecessary things?",
  "Planning what you should have answered. Is this one of the unnecessary things?",
  "Guessing what they are telling other people. Is this one of the unnecessary things?"]),
 ("a rough wooden table in a softly lamplit ancient Roman room at night with a small leather pouch, a few bronze coins, an iron key and a folded scrap of papyrus laid out in a row, a small clay oil flame glowing at the edge, plain stone wall behind" + NOP, "r", [
  "You do not have to argue with these thoughts.",
  "Only ask the question, and let them answer for themselves.",
  "M|A person should take away not only unnecessary acts, but also unnecessary thoughts. [4.24]",
  "Imagine setting them down one at a time, like things emptied out of your pockets at the end of the day.",
  "Keys. Coins. A folded receipt. A remark from this afternoon.",
  "They can all sit on the dresser until morning.",
  "Anything that truly matters will still be there when you wake.",
  "Most of it, you will not even want to pick up again."]),

 # ── breath 2
 ("lf6s_38", "u", [
  "Rest here for a few breaths.",
  "Nothing needs to be understood.",
  "If your mind has wandered off, you do not need to fetch it.",
  "It knows where the bed is. It will come back on its own.",
  "In, slowly. And out, slower still."]),

 # ── N. the good people [6.48][6.39]
 (f"{EMP} sitting beside a low bronze brazier of glowing embers in a stone room at night, warming his open hands, a warm, fond, grateful half smile as if remembering someone dear", "e", [
  "A hard moment with one person can hide a whole day of decent ones.",
  "So before the day closes, look for the others.",
  "M|When you wish to delight yourself, think of the virtues of those who live with you; for instance, the activity of one, and the modesty of another, and the liberality of a third. [6.48]",
  "Someone held a door for you today, or let you into the lane.",
  "Someone asked how you were, and waited for the answer.",
  "Someone did their job carefully, where you could not see it, and your day went more smoothly because of them."]),
 ("lf6s_31", "u", [
  "Think of one person who has been steadily kind to you, over many years.",
  "Let their face come to mind. You do not have to do anything about it.",
  "Think of one person who works hard, and never makes a show of it.",
  "Think of one person who is generous in small ways, almost in secret.",
  "M|For nothing delights so much as the examples of the virtues, when they are exhibited in the morals of those who live with us. [6.48]",
  "The difficult ones are loud. The good ones are quiet, so they have to be remembered on purpose.",
  "There are more of them than it seemed this afternoon."]),
 ("lf6n_30", "u", [
  "M|Adapt yourself to the things with which your lot has been cast; and the men among whom you have received your portion, love them, but do it truly, sincerely. [6.39]",
  "The people in your life are not a mistake in the delivery.",
  "They are your portion. The easy ones, and the ones who test you.",
  "You do not have to solve any of them tonight.",
  "You can simply wish them a quiet night, too.",
  "Even the one from today. Perhaps, especially, the one from today.",
  "They are lying down somewhere as well, tired, under the same dark sky."]),

 # ── O. stars [7.47][3.10][12.26]
 (f"{EMP} standing on a stone terrace at night with his head tilted back, looking up at a sky full of stars with a quiet, wondering, peaceful face, warm light from a doorway on one side of his face", "e", [
  "M|Look round at the courses of the stars, as if you were going along with them. [7.47]",
  "M|For such thoughts purge away the filth of the earthly life. [7.47]",
  "Imagine the roof above you gone, and the sky open.",
  "The same stars that stood over that tent by the river are standing over your house.",
  "They moved all day behind the daylight, and did not hurry.",
  "Nothing that was said today reached them."]),
 ("lf6s_29", "u", [
  "From up there, your town is a few warm lights.",
  "Your street is one thin line. Your house is one small glow.",
  "And inside it, one person is lying down, and letting go of a day.",
  "M|Every person lives only this present moment, which is an indivisible point, and all the rest of their life is either past or uncertain. [3.10]",
  "M|Short then is the time every person lives, and small the corner of the earth where they live. [3.10]",
  "A small corner. It is not an insult. It is a relief.",
  "What happened today happened in a very small corner, on a very short afternoon.",
  "It does not have to fill the sky."]),
 ("a vast clear night sky thick with stars over low rolling hills, a soft warm glow along the horizon, one faint thin cloud, deep calm" + NOP, "n", [
  "M|When you are troubled about anything, you have forgotten this, that all things happen according to the universal nature; and forgotten this, that a man's wrongful act is nothing to you. [12.26]",
  "Nothing to you. Not because you do not care about right and wrong.",
  "Because their act belongs to them, and your night belongs to you.",
  "M|And lastly, you have forgotten that every man lives the present time only, and loses only this. [12.26]",
  "The present time only. This breath. This pillow. This quiet."]),

 # ── R. what you did right [4.25]
 (f"{EMP} standing at the open flap of a leather tent at night, drawing his red cloak around his shoulders and looking up at a bright full moon with a contented, modest, restful face", "e", [
  "There is something else about today that is easy to miss.",
  "In the middle of all of it, you did some things right.",
  "You held your tongue once, when it would have been easy not to.",
  "You finished something. You showed up for someone. You kept a small promise.",
  "Nobody applauded. These things do not get applause.",
  "M|Try how the life of the good man suits you, the life of him who is satisfied with his portion out of the whole, and satisfied with his own just acts and benevolent disposition. [4.25]",
  "Satisfied with his own just acts. Try how that suits you, just for tonight.",
  "Not proud. Not finished. Only satisfied, the way you are after an honest day of work.",
  "You are allowed to be on your own side as you fall asleep."]),

 # ── P. cast out trouble [9.13][9.6][10.5]
 (f"{EMP} rolling up a papyrus scroll with both hands at a wooden camp table inside a leather tent at night, a {LAMP} burning low beside him, a relieved, lighter, finished face, his reed pen laid down", "e", [
  "At the end of one long day, Marcus wrote a single line that sounds almost surprised.",
  "M|Today I have got out of all trouble, or rather I have cast out all trouble, for it was not outside, but within and in my opinions. [9.13]",
  "He thought he had escaped something. Then he corrected himself.",
  "The trouble had not been out there, among the people.",
  "It had been in here, in what he was telling himself about them."]),
 ("a pair of worn ancient Roman leather sandals set neatly side by side on the ground just outside the closed flap of a leather army tent at night, warm light glowing through the seam of the flap, soft moonlight on the grass" + NOP, "r", [
  "And what is in here can be set outside the door, like a pair of muddy boots.",
  "You can do that now. Whatever is left of today, put it outside the door.",
  "It will not be stolen. Nobody else wants it.",
  "M|Your present opinion founded on understanding, and your present conduct directed to social good, and your present disposition of contentment with everything which happens; that is enough. [9.6]",
  "That is enough. Hear him say it to you.",
  "You understood what you could. You did what good you could. You accepted what you could.",
  "Nobody gets a perfect day among other people. He did not, either."]),
 ("lf6n_50", "u", [
  "M|Whatever may happen to you, it was prepared for you from all eternity; and the implication of causes was from eternity spinning the thread of your being, and of that which is incident to it. [10.5]",
  "Even this day, with its rough places, is part of the thread.",
  "It did not break. It is still being spun, quietly, while you rest.",
  "You do not have to hold the thread. It is holding you."]),

 # ── Q. be quiet at last [4.3][7.54]
 (f"close portrait of {EMP} with his eyes gently closed and his head slightly bowed, a deeply peaceful, settled face, warm amber lamplight on one cheek, a soft blurred dark stone wall behind him", "e", [
  "We are almost at the end of the page.",
  "Go back once more to that first note, the one about the retreat.",
  "Near the end of it, he asks himself a question, and answers it.",
  "M|What are you discontented with? The badness of people? [4.3]",
  "M|Recall to your mind this conclusion: that rational beings exist for one another, and that to endure is a part of justice, and that people do wrong unintentionally. [4.3]",
  "M|And be quiet at last. [4.3]"]),
 ("lf6s_52", "u", [
  "Be quiet at last. He writes it again and again, like a hand on a shoulder.",
  "The people were difficult. Be quiet at last.",
  "The day was long. Be quiet at last.",
  "You did not say the perfect thing. Be quiet at last.",
  "M|This then remains: remember to retire into this little territory of your own, and above all do not distract or strain yourself, but be free. [4.3]"]),
 ("a quiet ancient Roman villa bedroom at night, a simple wooden bed with thick cream wool blankets turned down, wooden shutters open to a soft starry sky, a small clay oil flame burning low in a stone wall niche, warm and inviting" + NOP, "r", [
  "This little territory of your own.",
  "It is not large. It is about the size of one breath.",
  "But it is entirely yours, and it was not damaged today.",
  "M|Everywhere and at all times it is in your power piously to acquiesce in your present condition, and to behave justly to those who are about you. [7.54]",
  "Your present condition is simple now.",
  "You are warm. You are lying down. The day is over.",
  "Nothing more is being asked of you."]),
 (f"{EMP} lying asleep on his back on a simple wooden camp bed under a thick cream wool blanket inside a leather tent at night, eyes closed, a deeply peaceful sleeping face, a {LAMP} burning very low on a wooden stool beside him", "e", [
  "Let your breath go slow and low.",
  "Let the words get farther away.",
  "The camp is quiet. The lamp is burning down.",
  "The river keeps moving in the dark, carrying the day away with it."]),
 ("a calm wide river under a bright full moon at night, a long soft path of warm moonlight on the slow water, dark reeds on the near bank, low distant hills, stars above" + NOP, "n", [
  "You were steadier today than you know.",
  "Rest now, in your own quiet country.",
  "Good night, and rest well."]),
]

# Thumbnail candidates (always new scenes). Earlier episodes: navy night + torch / orange sunset / storm blue (enlf01) · violet dusk hall / emerald doorway / silver mist (enlf02).
# This episode: teal moonlit sea / rose-gold candle glow / copper-brown starfield — sleeping or resting faces, none used before.
THV_TAIL = (" Ancient Roman setting only: stone, wood, clay, bronze, wool. No modern objects, no glass. Photorealistic cinematic film still, shallow depth of field. "
            "Composition for a horizontal 16:9 frame: the man is on the right side, head and shoulders large, his face filling the right 40 percent of the frame with eyes in the upper third; "
            "the left half of the frame is a dark, soft, out-of-focus background with empty space. High contrast, soft warm rim light on his face. No text, no letters, no logos.")
THUMBS = {
 f"{PFX}te_1": ("His eyes are gently closed and his face is completely at peace, chin slightly lifted, as if listening to the sea, "
                "behind him a dark deep-teal night sea with a large pale full moon low on the left and a silver moon path on the water." + THV_TAIL),
 f"{PFX}te_2": ("He rests his cheek against his loosely closed hand with his eyes closed, drowsy and content, almost asleep, "
                "behind him a dark room filled with soft out-of-focus rose-gold and pink candle glow points." + THV_TAIL),
 f"{PFX}te_3": ("He looks upward to the left with calm, open, wondering eyes and slightly parted lips, "
                "behind him a dark copper-brown night sky scattered with many small bright gold stars." + THV_TAIL),
 f"{PFX}te_4": ("His eyes are closed and he breathes out slowly with a faint relieved smile, his head tilted slightly back, "
                "behind him a dark deep-teal misty lake at night with one pale moon reflection." + THV_TAIL),
 f"{PFX}te_5": ("He looks straight at the camera with soft, sleepy, kind, half-closed eyes and a very small reassuring smile, "
                "behind him a dark warm rose-gold haze with one single small oil flame glowing far on the left." + THV_TAIL),
 f"{PFX}te_6": ("He lies back with his head on a cream wool pillow, eyes closed, a serene sleeping face seen from a three-quarter angle, "
                "behind him the dark copper-brown inside of a tent with tiny gold points of lamplight." + THV_TAIL),
}

REDO = {   # 1/1 grid check: glass lanterns in e_04 e_08 e_25 · a lighthouse lamp on the headland s_30 · a modern lampshade inside the tent s_53
 "enlf03e_04": f"{EMP} sitting at a rough wooden table inside a plain leather army tent at night, an unrolled papyrus scroll under his hand, looking toward the camera with a calm, kind, tired face. The only light is one small flat open clay oil lamp with one tiny flame on the table in front of him; no lantern anywhere, bare leather tent walls",
 "enlf03e_08": f"{EMP} writing slowly on a papyrus scroll with a thin reed pen at a rough wooden camp table inside a plain leather tent at night, a peaceful, concentrated face. The only light is one small flat open clay oil lamp with one tiny flame beside his hand; no lantern anywhere, bare leather tent walls",
 "enlf03e_25": f"{EMP} sitting on a stone bench in a quiet walled garden at night with his eyes closed and his hands folded loosely in his lap, a serene, resting face, warm moonlight on the leaves. The only flame is one small flat open clay oil lamp with one tiny flame on the bench beside him; no lantern anywhere, a bare stone garden wall behind him",
 "enlf03s_30": "a bare rugged natural rocky headland standing out into the sea at dusk, white waves breaking softly against its base and falling back, warm gold and rose sky, only bare rock, water and sky, the top of the rock is empty and dark, nothing built, no lighthouse, no tower, no lamp, no fire, no lights anywhere" + NOP,
 "enlf03s_53": "a pair of worn ancient Roman leather sandals set neatly side by side on trampled grass in front of the tightly closed leather door flap of a dark brown Roman army tent at night, a thin line of warm firelight showing under the edge of the flap, soft moonlight on the grass, no lamp visible, no lantern, no lampshade" + NOP,
}
REDO_T = {}
FIX = {"lf6s_02": "enlf03s_06", "enlf03s_06": "lf6s_02"}   # the first minute shows new images only: the new dusk meadow takes 0:26–1:16, the reused lake comes after it
SRC_RE = re.compile(r"\s*\[([^\]]+)\]\s*$")


def prompt_of(scene, kind):
    if kind == "e": return EMP_ID + " " + scene + ". " + ROMAN
    return scene + ". " + {"r": ROMAN, "n": NATURE, "m": MODERN}[kind]


def rows():
    out = []; n = 0
    for g, (scene, kind, lines) in enumerate(G, 1):
        if kind == "u": img = scene
        else:
            img = f"{PFX}{'e' if kind == 'e' else 's'}_{g:02d}"
            if img in REDO: img, scene = PFX + "r_" + img.split("_", 1)[1], REDO[img]
        for t in lines:
            n += 1; emp = t.startswith("M|"); t = t[2:] if emp else t
            m = SRC_RE.search(t); src = m.group(1) if m else None
            out.append({"k": f"s{n:03d}", "n": n, "g": g, "img": img, "scene": scene, "kind": kind, "emp": emp,
                        "text": SRC_RE.sub("", t).strip(), "src": src})
    return out


def jobs():
    E_, S_ = [], []; seen = set()
    for r in rows():
        if r["kind"] == "u" or r["img"] in seen: continue
        seen.add(r["img"]); p = prompt_of(r["scene"], r["kind"])
        if r["kind"] == "e":
            assert len(p) <= 1150, (r["img"], len(p))
            E_.append({"id": r["img"], "kind": "image", "endpoint": "xai/grok-imagine-image-2.0", "ref": [EMP_REF], "body": {"aspect_ratio": "16:9", "prompt": p}})
        else:
            assert len(p) <= 1000, (r["img"], len(p))
            S_.append({"id": r["img"], "kind": "image", "endpoint": "z-image/turbo", "raw_prompt": True, "body": {"prompt": p, "aspect_ratio": "16:9"}})
    T_ = [{"id": REDO_T.get(k, k), "kind": "image", "endpoint": "xai/grok-imagine-image-2.0", "ref": [EMP_REF], "body": {"aspect_ratio": "16:9", "prompt": EMP_ID + " " + v}}
          for k, v in THUMBS.items()]
    return E_, S_, T_


def gen():
    E_, S_, T_ = jobs(); R_ = rows(); gd = os.path.join(ROOT, "scripts/side/gen"); a = sys.argv[2] if len(sys.argv) > 2 else ""
    if a == "redo":
        J = [j for j in E_ + S_ + T_ if j["id"].startswith(PFX + "r_") or j["id"].startswith(PFX + "tr_")]
        json.dump(J, open(os.path.join(gd, f"EDLEN{DAY}-{PFX}{sys.argv[3] if len(sys.argv) > 3 else 'r'}.json"), "w"), ensure_ascii=False, indent=1)
        print("redo images", len(J)); return
    if a in ("", "img"):   # side-gen: at most $3 a run → at most 25 images a file
        json.dump(E_ + T_, open(os.path.join(gd, f"EDLEN{DAY}-{PFX}e.json"), "w"), ensure_ascii=False, indent=1)
        json.dump(S_, open(os.path.join(gd, f"EDLEN{DAY}-{PFX}s.json"), "w"), ensure_ascii=False, indent=1)
        assert len(E_ + T_) <= 25 and len(S_) <= 25
    if a in ("", "voice"):
        VV = []
        for r in R_:
            role = V["M"] if r["emp"] else V["N"]
            VV.append({"name": r["k"], "id": role["voice_id"], "line": r["text"], "emotion": role["emotion"], "intensity": role.get("intensity", 1.0),
                       "tempo": M_TEMPO if r["emp"] else N_TEMPO, **({"take": RETAKE[r["k"]]} if r["k"] in RETAKE else {})})
        json.dump({"requested": "2027-01-01T17:00", "note": "enlf03 EN long-form sleep type · narrator Ron 0.86 · Marcus Robert 0.82", "tag": TAG, "keep": True,
                   "lang": "eng", "model": "ssfm-v30", "emotion": "tonedown", "tempo": 1.0, "voices": [v for v in VV if not RETAKE or v["name"] in RETAKE]},
                  open(os.path.join(ROOT, "scripts/side/voices_req.json"), "w"), ensure_ascii=False, indent=1)
    est(E_, S_, T_, R_)


def est(E_=None, S_=None, T_=None, R_=None):
    if R_ is None: E_, S_, T_ = jobs(); R_ = rows()
    short = [r["text"] for r in R_ if len(r["text"].split()) < 3]
    assert not short, short
    nw = sum(len(r["text"].split()) for r in R_ if not r["emp"]); mw = sum(len(r["text"].split()) for r in R_ if r["emp"])
    ng = len({r["g"] for r in R_}); sp = nw / (3.17 * N_TEMPO) + mw / (2.74 * M_TEMPO)
    tot = sp + GAP * (len(R_) - ng) + ng * 9.5
    reuse = len({r["img"] for r in R_ if r["kind"] == "u"})
    print(f"images: emperor {len(E_)} · scenes {len(S_)} · thumbs {len(T_)} · reused {reuse} · scenes total {ng} · lines {len(R_)} (Marcus {sum(r['emp'] for r in R_)}) · "
          f"words {nw + mw} · speech about {sp / 60:.1f} min · total about {tot / 60:.1f} min at gap {GAP}")
    refs = sorted({r["src"] for r in R_ if r["src"]}, key=lambda x: tuple(map(int, x.split(".")))); print("quotes", len(refs), " ".join(refs))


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
    for k in vf:   # retakes: use the file that really exists
        hit = sorted(glob.glob(os.path.join(ROOT, "social/side/voice_samples", TAG, f"voice_{TAG}_*_{k}.mp3")))
        if hit:
            num = lambda f: int(os.path.basename(f).split("_")[2])
            vf[k] = os.path.basename(min(hit, key=num) if k in RETAKE and len(hit) > 1 else max(hit, key=num))
    subs = {r["k"]: subs_of(r["text"]) for r in R_}
    shots = [{"type": "black", "dur": 0.2, "fixed": True}]
    groups = {}
    for r in R_: groups.setdefault(r["g"], []).append(r)
    j = 0
    for g, rs in sorted(groups.items()):
        op = all(r["n"] <= OPEN_N for r in rs)
        if op:   # first 4 lines: 4 images in about 20 s, soft dissolves, no waiting
            s = {"type": "still", "src": FIX.get(rs[0]["img"], rs[0]["img"]), "voice": [r["k"] for r in rs], "pre": 0.25 if j == 0 else 0.4, "gap": 0.5, "post": 0.6,
                 "move": {"zoom": [1.0, 1.06] if j % 2 == 0 else [1.06, 1.0]}}
            if j > 0: s.update({"tin": "dissolve", "fin": 0.8})
            if rs[-1]["n"] == OPEN_N: s.update({"post": 3.0, "tout": "black", "fout": 2.5})
        else:    # sleep form: every scene comes up slowly from black (2.5 s) and goes back down to black (2.5 s) — also the render chunk boundaries
            s = {"type": "still", "src": FIX.get(rs[0]["img"], rs[0]["img"]), "voice": [r["k"] for r in rs], "pre": 3.0, "gap": GAP, "post": 5.0,
                 "move": {"zoom": [1.0, 1.05] if j % 2 == 0 else [1.05, 1.0]}, "tin": "black", "fin": 2.5, "tout": "black", "fout": 2.5}
        srcs = [r["src"] for r in rs if r["src"]]
        if srcs:
            s["overlays"] = [{"kind": "caption", "text": " · ".join(dict.fromkeys(label(x) for x in srcs)), "at": 1.0, "pos": "top", "left": 150}]
        shots.append(s); j += 1
    shots.append({"type": "black", "dur": 6.0, "fixed": True})
    n = len(shots)
    tracks = ["sad_3.mp3", "cinematic_4.mp3", "sad_1.mp3", "cinematic_5.mp3", "sad_5.mp3", "sad_3.mp3", "cinematic_4.mp3"]   # calm tracks only, very low, changed about every 9 scenes
    step = max(1, (n - 1) // len(tracks) + 1); mus = []
    for i, f in enumerate(tracks):
        a = 1 + i * step
        if a >= n - 1: break
        mus.append({"file": f, "at_shot": a, "offset": 0.0, "start": 0, "until_shot": min(n, a + step), "vol": 0.05, "fin": 6, "fout": 6})
    S = {"root": "../../../..", "gen_dir": "social/side/gen", "sfx_dir": "social/side/ed_long/sfx", "music_dir": "social/side/ed_long/music", "out_dir": "_long",
         "intro": {"logo": "docs/emperor/profile_final.png"}, "monologue_fx": "highpass=f=70,", "narr_fx": "", "voice_gain": {"mono": 3.8, "narr": 1.2, "cast": 1.2},
         "cap_scale": 1.5, "bar": 0, "grain": 2.0, "crf": 21, "corner_logo": "scripts/side/ed_long/en/corner_logo_en.png",
         "lang": "en", "id": TAG, "voice_dir": f"social/side/voice_samples/{TAG}", "voice_files": vf, "subs": subs,
         "monologue_voices": [r["k"] for r in R_ if r["emp"]], "music": mus, "shots": shots, "cast_voices": []}
    bad = [x for x in json.dumps(S, ensure_ascii=False).split('"') if re.search(r"[\u3131-\uD7A3]", x)]
    assert not bad, bad
    json.dump(S, open(os.path.join(HERE, f"spec_{TAG}.json"), "w"), ensure_ascii=False, indent=1)
    print("shots", n)


if __name__ == "__main__":
    {"gen": gen, "spec": spec, "est": est}[sys.argv[1]]()
