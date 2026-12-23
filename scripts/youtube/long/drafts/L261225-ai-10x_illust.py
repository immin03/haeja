"""AI 10배 외친 3명 편(L261225-ai-10x) 사진 요청 → illust/L261225x-real.json (한 톤: 따뜻한 텅스텐 + 짙은 남색, 약간 밝게)"""
import json, os
HJ = os.environ.get('HJ', '/home/claude/haeja')
ST = ("Cinematic film still, photorealistic documentary photography, anamorphic widescreen, warm tungsten and deep navy color grade, "
      "well exposed and slightly bright, shallow depth of field, fine film grain. Absolutely no text, no letters, no numbers, no logos, "
      "no readable signs or screens, no watermark, no recognizable faces. Scene: ")
P = {
 # 훅
 "post_phone": "A hand holding a smartphone in a dark room, the screen glowing with an abstract long article of blurred lines, dozens of other phones glowing in the background.",
 "letter_stack": "A very thick stack of printed pages bound with a black clip on a wooden desk, a fountain pen beside it, morning window light.",
 "phone_feed": "A smartphone lying on a bed at night showing a blurred grid of video thumbnails, anxious blue light on rumpled sheets.",
 "night_worker": "Back view of a young office worker alone at a desk late at night, laptop glow, city lights through the window, tired posture.",
 "trading_red": "A hedge fund trading desk at night with six monitors glowing deep red with abstract falling line shapes, empty chair.",
 "memory_chip": "Extreme close-up of rows of memory chips on a green circuit board, golden contacts catching warm light.",
 # 1장 잭 클라크
 "newsroom": "A news reporter's desk in a busy newsroom, a notebook, a voice recorder and a press badge turned face down, blurred colleagues behind.",
 "startup_table": "A small startup office in San Francisco, seven empty chairs around a plain white table, whiteboards wiped clean, afternoon sun.",
 "listing_day": "A stock exchange opening ceremony, confetti falling over a podium, crowd seen from behind raising phones, bright celebratory light.",
 "market_wall": "A huge curved video wall in a stock exchange hall glowing green with abstract rising shapes, tiny silhouettes of people below.",
 "self_build": "A precise industrial robot arm in a clean lab assembling a smaller identical robot arm on a workbench, cool light.",
 "chip_blueprint": "A glowing abstract chip layout projected on a dark glass wall in an empty engineering lab, no people.",
 "pledge_pen": "Close-up of a hand signing a formal document with a fountain pen on a dark wood table, the writing out of focus.",
 "prospectus": "A thick corporate prospectus booklet with a plain blank cover on a lawyer's desk beside reading glasses.",
 "phones_dark": "Hundreds of smartphones lighting up one after another across a dark city at night, seen from above.",
 # 2장 엘라드 길
 "kitchen_laptop": "A laptop open on a kitchen table late at night, a cold cup of coffee, a single pendant lamp, the screen showing blurred lines.",
 "office_park": "A low modern venture capital office building among oak trees on a quiet California road, golden hour.",
 "reply_glow": "A smartphone on a nightstand lighting up with a notification glow in a dark bedroom.",
 "subway_phones": "Commuters in a Seoul subway car all looking down at glowing phones, faces turned away or blurred, morning rush.",
 "term_sheet": "Two hands exchanging a thin folder across a glass meeting table in a venture capital office, bright window behind.",
 "coffee_dawn": "A tired investor's desk at dawn, three empty coffee cups, a laptop, pale blue light coming through blinds.",
 # 3장 1999년
 "crt_1999": "A beige 1990s desktop computer with a bulky CRT monitor on an office desk, floppy disks beside it, fluorescent light.",
 "plane_night": "A passenger airliner parked at an airport gate at night seen through a terminal window, a lone traveler's silhouette.",
 "atm_queue": "A long line of people in 1990s winter coats waiting at a bank cash machine on a city street at dusk, seen from behind.",
 "situation_room": "A 1999 government emergency situation room, rows of bulky CRT monitors, officials in suits seen from behind watching a wall clock near midnight.",
 "sunrise_2000": "A calm city skyline at sunrise on a clear winter morning, empty streets, confetti left on the ground.",
 "coders_1999": "Exhausted programmers in a 1999 office at night, bulky CRT monitors, paper printouts and pizza boxes, seen from behind.",
 "survival_store": "A 1999 hardware store aisle stacked with portable generators, canned food, water jugs and lanterns, shoppers seen from behind.",
 "basement_cans": "Dusty shelves of old canned food and water barrels in a suburban basement, a single bare bulb.",
 # 4장 아셴브레너
 "grad_caps": "Graduation caps thrown in the air in front of an ivy covered university library, students seen from behind, bright day.",
 "research_office": "A quiet AI research office in San Francisco at night, whiteboards covered in erased smudges, one desk lamp on.",
 "essay_pages": "A long printed essay spread out across a floor, pages in neat rows, a young man's shoes at the edge of the frame.",
 "fund_office": "A small new hedge fund office with only four desks, large monitors, a view of the San Francisco bay, afternoon light.",
 "red_july": "A summer evening in a glass office, every monitor glowing red with abstract falling shapes, a jacket left on a chair.",
 "wafer": "A technician in a white cleanroom suit holding up a shiny silicon wafer reflecting rainbow light, face hidden by mask and goggles.",
 "fab_night": "A giant semiconductor factory at night seen from outside, steam rising, rows of lit windows, Korean industrial landscape.",
 "ssd_rows": "Rows of server racks filled with memory modules, amber status lights, in a narrow data center aisle.",
 "margin_phone": "A desk phone ringing on an empty trading desk at night, red light blinking, monitors dimmed.",
 "floor_empty": "A large empty trading floor after hours, rows of dark monitors, one cleaner's cart in the distance.",
 "server_growth": "A vast new data center hall under construction, endless rows of server racks being installed, workers tiny in the distance.",
 "desk_dawn": "An empty desk at dawn in a glass tower, a single monitor still on, the sun rising over the bay.",
 "letter_window": "A thick printed letter lying on a windowsill in the rain, city lights blurred behind the glass.",
 "account_red": "A person on a sofa at night holding a phone showing an abstract red falling line, the face out of frame.",
 # 5장·마무리
 "cut_paper": "A newspaper page cut in half with scissors on a desk, one half pinned to a board, the other half left in shadow.",
 "game_studio": "A game development studio in China at night, artists seen from behind drawing misty mountain landscapes on large tablets.",
 "typing_night": "Hands typing a long message on a phone at night by a window, warm lamp light.",
 "factory_walk": "A man in plain clothes walking down a busy factory floor talking with workers, seen from behind, daylight from high windows.",
 "friends_table": "Friends talking and laughing around a dinner table, seen from behind and out of focus, phones turned face down.",
 "xmas_city": "A quiet snowy city street at night with warm Christmas lights in the windows, no people, calm.",
 "lamp_off": "A bedside lamp being switched off by a hand, a phone turned face down on the nightstand, soft darkness.",
}
jobs = [{"id": f"il_L261225x_{k}", "raw_prompt": True, "space": False, "hero": False, "body": {"prompt": ST + v}} for k, v in P.items()]
json.dump(jobs, open(HJ + '/scripts/youtube/long/illust/L261225x-real.json', 'w'), ensure_ascii=False, indent=1)
print(len(jobs))
