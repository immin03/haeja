"""피터 린치 편(L270103-lynch) 사진 요청 → illust/L270103p-real.json (한 톤: 따뜻한 호박색 + 짙은 녹색, 옛 필름 느낌, 약간 밝게)"""
import json, os
HJ = os.environ.get('HJ', '/home/claude/haeja')
ST = ("Cinematic film still, photorealistic documentary photography, anamorphic widescreen, warm amber and deep forest green color grade, "
      "well exposed and slightly bright, shallow depth of field, fine film grain. Absolutely no text, no letters, no numbers, no logos, "
      "no readable signs or screens, no watermark, no recognizable faces. Scene: ")
P = {
 # 훅
 "hk_fund_office": "A 1980s Boston fund manager's office, a desk piled with company annual reports with blank covers and yellow legal pads, a man in a white shirt seen from behind talking on a desk phone.",
 "hk_empty_desk": "A cleared office desk in 1990 with a single cardboard box on it and an empty leather chair, morning light through tall windows, a city skyline outside.",
 "hk_pad_phone": "A yellow legal pad, a black landline telephone and a stack of annual reports with blank covers on a dark wooden desk under a warm lamp.",
 "hk_boston_dusk": "Wide view of the Boston skyline across the river at dusk in the 1980s, office lights coming on, amber horizon.",
 # 1장
 "c1_newton_house": "A modest wooden New England house on a quiet street in winter in the 1950s, a young boy seen from behind sitting on the porch steps.",
 "c1_hospital": "An empty wooden bench in a quiet 1950s hospital corridor, soft daylight from a window at the far end.",
 "c1_mother_work": "A woman in a 1950s coat seen from behind walking to work on an early morning suburban street, breath visible in the cold.",
 "c1_caddie_boy": "An eleven-year-old boy seen from behind carrying a heavy leather golf bag across a dewy fairway at sunrise in the 1950s.",
 "c1_golfers_talk": "Businessmen in 1950s golf clothes seen from behind talking on a putting green, a young caddie standing a few steps away holding the flag.",
 "c1_newspaper": "A boy's hand running a finger down a fully blurred newspaper page on a kitchen table in the 1950s, a glass of milk beside it.",
 "c1_clubhouse": "A grand New England country club clubhouse in the early 1960s with leather golf bags lined up on a rack outside, late afternoon sun.",
 "c1_office_1966": "A 1960s Boston investment office, analysts in white shirts seen from behind at rows of wooden desks with paper ledgers and rotary phones.",
 "c1_cargo_plane": "A 1960s propeller cargo plane being loaded with crates on an airfield at dawn, ground crew seen from far.",
 "c1_campus": "An ivy-covered stone university building in autumn in the 1960s, students with books seen from behind walking up the steps.",
 "c1_korea": "A young US Army officer seen from behind standing beside a jeep, looking over a Korean valley with rice paddies, low hills and a village, late 1960s.",
 "c1_return": "A young man in a 1969 suit seen from behind walking into the lobby of a Boston office building carrying a briefcase, morning light.",
 # 2장
 "c2_small_fund": "A small cluttered office in 1977 with one desk, a typewriter and stacks of paper, a single window, a man seen from behind reading.",
 "c2_mall": "A busy American shopping mall in the early 1980s with shoppers carrying bags seen from behind, a fountain in the middle.",
 "c2_hosiery": "A woman's hand reaching for a white egg-shaped plastic package on a display rack in a 1970s supermarket aisle.",
 "c2_donuts": "Customers seen from behind lined up at a donut shop counter on a 1980s morning, trays of fresh donuts behind glass.",
 "c2_minivan": "A boxy 1984 minivan parked in a suburban driveway, a family seen from behind loading grocery bags into the back.",
 "c2_baseball": "A baseball batter seen from behind home plate swinging under stadium lights at night, the crowd blurred.",
 "c2_reports": "Towering stacks of company annual reports with blank covers on an office floor, a man in shirtsleeves seen from behind reading one, 1980s.",
 "c2_legal_pad": "Close-up of a hand writing illegible scribbles on a yellow legal pad beside a desk phone and a cup of coffee, 1980s.",
 "c2_factory_visit": "A man in a suit seen from behind walking through a factory floor beside a plant manager, machines on both sides, 1980s.",
 # 3장
 "c3_ireland": "A links golf course on the west coast of Ireland in 1987, green dunes above a grey Atlantic sea, two golfers seen from behind walking.",
 "c3_hotel_phone": "A man in a sweater seen from behind holding a hotel room telephone by a window, a rainy Irish coastline outside, 1987.",
 "c3_floor_1987": "A stock exchange trading floor in October 1987 in chaos, traders in colored jackets seen from behind, paper slips covering the floor.",
 "c3_trader_head": "An exhausted trader seen from behind with his head in his hands in front of rows of blurred green monitors, 1987.",
 "c3_newsstand": "People in coats seen from behind crowding a New York newsstand in October 1987, stacks of newspapers with fully blurred front pages.",
 "c3_sixth_hole": "A lone golfer seen from behind putting on a windswept Irish green, the flag bending in the wind, dark clouds over the sea.",
 "c3_history_book": "An old thick book of hand-drawn market charts, fully blurred, open on a desk beside a cup of coffee, calm morning light.",
 "c3_clearing": "A storm clearing over a seaside golf course, sunlight breaking through dark clouds onto the wet fairway.",
 # 4장
 "c4_tower_1990": "A Boston financial district office tower on a clear spring morning in 1990, people in suits seen from behind crossing the plaza.",
 "c4_mailroom": "A large mailroom in the 1980s with canvas sacks full of envelopes and clerks seen from behind sorting them into pigeonholes.",
 "c4_saturday": "A dark empty office floor early on a Saturday morning in 1989 with one desk lamp on, a man seen from behind working alone.",
 "c4_photo_frame": "The back of a picture frame and a desk calendar on an office desk beside a stack of reports, soft window light.",
 "c4_box_leave": "A man in a suit seen from behind carrying a cardboard box through a bright office lobby toward revolving doors, 1990.",
 "c4_daughters": "A father seen from behind walking with three daughters of different ages along a leafy New England street in autumn.",
 "c4_home_phone": "A stack of unopened letters and a ringing beige telephone on a home study desk, a garden visible through the window.",
 # 5장
 "c5_studio": "A podcast studio with two microphones on a wooden table and two empty chairs, warm lamps, bookshelves behind.",
 "c5_datacenter": "Long rows of server racks in a modern data center with cool white lights, a technician seen from far at the end of the aisle.",
 "c5_chip": "Extreme close-up of a large computer chip on a green circuit board, gold pins catching the light.",
 "c5_red_desk": "A modern trading desk in 2026 with several monitors showing fully blurred falling charts, a trader seen from behind leaning back.",
 "c5_investor_home": "A middle-aged Korean man seen from behind on a sofa at night looking at a smartphone with a fully blurred chart, a dim living room.",
 "c5_child": "An adult and a ten-year-old child seen from behind at a kitchen table, the adult drawing a simple picture on a sheet of paper, warm light.",
 "c5_timer": "A small sand hourglass beside an open notebook and a pen on a wooden desk, soft side light.",
 # 마무리
 "e_fairway": "An empty golf fairway at dawn with a single old leather golf bag standing on the grass, mist and golden light.",
 "e_old_walk": "An elderly man in a cardigan seen from behind walking along a golf course path in autumn, trees in red and gold.",
 "e_notebook": "An open notebook with a pen on a desk by a window on a bright morning, a cup of coffee, a city below.",
 "e_list": "A person seen from behind at a home desk looking at a short handwritten list on paper, fully blurred, a pen in hand.",
 # 썸네일 예비
 "th_golf_bag": "A vintage leather golf bag on the right side of the frame on a fairway at dusk, dramatic sky, dark empty space on the left.",
 # 2차(1/2): 글자·얼굴이 나온 7장 교체 + 추가
 "c1_golfers2": "Four businessmen in 1950s golf clothes all seen strictly from behind walking down a fairway, a young caddie boy following behind them carrying a leather bag, morning light.",
 "c2_factory2": "Two men in suits seen strictly from behind walking away down a long factory floor between machines, 1980s, soft daylight from high windows.",
 "c3_floor2": "A 1987 stock exchange trading floor seen from a high balcony, a dense crowd of traders in colored jackets seen from above and behind, paper slips covering the floor, no screens or boards in frame.",
 "c2_reports2": "Towering stacks of plain white paper documents on an office floor and desk, a man in shirtsleeves seen from behind reading by a window, 1980s.",
 "c4_frame2": "A desk calendar with blank pages, a fountain pen and a stack of plain paper on a dark office desk, soft window light, an empty chair behind.",
 "c3_newsstand2": "People in coats seen strictly from behind walking quickly down a rainy New York street in October 1987, yellow taxis, steam rising from the pavement.",
 "c1_office2": "An empty 1960s Boston investment office early in the morning, rows of wooden desks with paper ledgers and black rotary phones, sunlight through tall windows.",
 "c1_waiting": "Young men in 1960s suits seen strictly from behind sitting on a row of chairs in a marble office corridor waiting for an interview.",
 "c1_army_kit": "A folded olive army uniform, an officer's cap and a duffel bag on a neatly made bunk in a 1960s barracks, window light.",
 "c2_boston_1977": "A Boston downtown street in 1977 with boxy cars and brick buildings, pedestrians seen from far, overcast light.",
 "c2_houses": "A row of modest American suburban houses with lawns in the 1980s on a sunny day, a for-sale post with a blank board in one yard.",
 "c2_plane_read": "A man in a suit seen from behind in an airplane window seat in the 1980s reading a stack of plain paper documents, clouds outside.",
 "c2_big_office": "A large busy 1989 investment office floor seen from behind the last row, many analysts at desks with phones, all seen from behind.",
 "c3_airport": "A couple with suitcases seen from behind walking through a small Irish airport terminal at dawn in 1987, grey light.",
 "c3_calendar": "A wall calendar with blank boxes and a cup of coffee on a desk, a hand crossing out one box with a red pencil.",
 "c4_crowd": "A huge crowd of ordinary Americans seen from behind on a town main street during a 1980s parade, warm afternoon light.",
 "c4_couple_letter": "An elderly couple seen from behind at a kitchen table opening an envelope together, 1980s, morning light.",
 "c4_bookshelf": "A well-worn hardcover book with a blank cover lying on a wooden table beside reading glasses and a cup of tea, bookshelf behind.",
 "c5_phone_chart": "A smartphone lying on a wooden table showing a fully blurred red line chart, a cup of coffee beside it, dim evening light.",
 "c5_old_hands": "Close-up of an elderly man's hands holding a yellow legal pad and a pen beside an old desk telephone, warm lamp light.",
 "c5_half": "A tall glass jar of coins on a table, exactly half empty, with a few coins scattered beside it, soft side light.",
 "e_caddie_sunset": "Silhouette of a boy seen from behind carrying a golf bag over his shoulder walking toward a low sun on a fairway.",
 "e_boston_morning": "The Boston skyline across the river on a clear winter morning, bright sunlight on the towers, calm water.",
 # 3차(1/2): 사진 한 장 7초 넘김 방지용 추가
 "c2_podium": "An empty wooden podium with several microphones in a 1990s press club room, rows of empty chairs, a dark blue curtain behind.",
 "c2_houses2": "A row of modest American suburban houses with lawns and mailboxes in the 1980s on a sunny day, no signs anywhere.",
 "c2_plane2": "View from directly behind an airplane seat in the 1980s, only the back of a man's head by the window, clouds outside, a stack of plain papers on the tray table.",
 "c3_floor3": "Paper slips and torn tickets covering the floor of an empty stock exchange at night in 1987, a lone janitor seen from behind sweeping, no screens in frame.",
 "hk_revolving": "A man in a dark suit seen strictly from behind walking out through glass doors into bright daylight from a quiet marble office lobby, 1990.",
 "c4_letters2": "Close-up of an elderly person's hands opening a plain envelope at a kitchen table, a cup of coffee, morning light, 1980s.",
 "c2_mainstreet": "A busy small-town American main street in the early 1980s with shoppers seen strictly from behind, plain shop awnings with no lettering.",
 "c1_intern_desk": "A young man in a 1966 summer suit seen strictly from behind sitting at a small wooden desk with a rotary phone and paper ledgers, tall window light.",
 "c1_paperboy": "A boy on a bicycle seen from behind delivering rolled newspapers on a dark suburban street before dawn in the 1950s, a streetlamp glowing.",
 "c3_plane_home": "A 1980s jet airliner taking off from a small airport on a grey rainy morning, green hills behind.",
}
jobs = [{"id": f"il_L270103p_{k}", "raw_prompt": True, "space": False, "hero": False, "body": {"prompt": ST + v}} for k, v in P.items()]
json.dump(jobs, open(HJ + '/scripts/youtube/long/illust/L270103p-real.json', 'w'), ensure_ascii=False, indent=1)
print(len(jobs))
