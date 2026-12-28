"""엔화 전망 편(L261229-yen) 사진 요청 → illust/L261229y-real.json (한 톤: 차가운 청회색 + 따뜻한 호박색, 약간 밝게)"""
import json, os
HJ = os.environ.get('HJ', '/home/claude/haeja')
ST = ("Cinematic film still, photorealistic documentary photography, anamorphic widescreen, cool slate blue and warm amber color grade, "
      "well exposed and slightly bright, shallow depth of field, fine film grain. Absolutely no text, no letters, no numbers, no logos, "
      "no readable signs or screens, no watermark, no recognizable faces. Scene: ")
P = {
 # 훅
 "hk_board": "A currency exchange booth window on a Seoul shopping street at dusk, a softly glowing blurred rate board behind the glass, a customer seen from behind at the counter.",
 "hk_low19": "An old dusty bank ledger book lying open on a wooden desk beside a vintage desk lamp, a few Japanese coins on the page, soft window light.",
 "hk_bank_teller": "A Korean bank branch counter seen from behind a customer's shoulder, a teller's hands sliding an envelope of foreign banknotes across the counter.",
 "hk_buy_more": "Close-up of hands placing a thick bundle of Japanese banknotes, slightly out of focus, into a small home safe on a shelf.",
 "hk_old_seoul": "A busy downtown Seoul street in 2007 at dusk, office workers in winter coats seen from behind, older cars, grainy mid-2000s film look.",
 "hk_viewer": "A middle-aged person seen from behind sitting at a living room table at night, a laptop and a smartphone glowing softly, a cup of tea.",
 "hk_three": "Three plain paper folders laid side by side on a dark wooden desk under a warm desk lamp, a pen resting beside them.",
 # 1장
 "c1_myeongdong": "A row of small currency exchange shops on a crowded Seoul shopping street in winter evening, shoppers in padded coats seen from behind.",
 "c1_bank_hall": "A bright modern Korean bank branch lobby with customers waiting on chairs seen from behind, tellers working behind glass.",
 "c1_phone_bank": "Close-up of a hand holding a smartphone showing a blurred banking screen, a coffee cup and reading glasses on the table.",
 "c1_safe_notes": "Stacks of Japanese banknotes, out of focus, inside an open bank safe deposit box held by gloved hands.",
 "c1_etf_screen": "A home desk with a monitor showing a blurred falling chart in red, a person seen from behind resting their chin on one hand.",
 "c1_airport": "Korean travelers with suitcases walking toward departure gates in a bright airport terminal, seen from behind, morning light through tall windows.",
 "c1_kyoto": "Tourists seen from behind walking down a narrow old Kyoto street with wooden houses and paper lanterns at dusk.",
 "c1_boj_ext": "A grand grey stone neoclassical central bank building in Tokyo on a clear winter morning, a few people in dark coats walking past, seen from far.",
 # 2장
 "c2_press_room": "An empty Japanese central bank press conference room, a long table with microphones in front of a deep blue curtain, rows of empty chairs.",
 "c2_tokyo_dusk": "Wide view of the Tokyo skyline at dusk with office tower lights coming on, cool blue sky and a thin amber horizon.",
 "c2_coin_gap": "Two stacks of coins on a dark table, one very tall and one short, lit from the side by a warm lamp.",
 "c2_fed": "A white marble neoclassical central bank building in Washington at dawn, empty steps, cold blue light.",
 "c2_diet": "The stepped granite tower of a Japanese parliament building under a grey winter sky, bare trees in front.",
 "c2_budget": "Tall stacks of budget binders on a long meeting table in a Japanese government office, officials in dark suits seen from behind.",
 "c2_dealing": "A foreign exchange dealing room at night, traders in white shirts seen from behind facing walls of blurred glowing screens.",
 "c2_ministry_night": "A large Japanese government ministry building at night with many office windows still lit, wet street reflecting the lights.",
 "c2_supermarket": "Shoppers seen from behind pushing baskets past produce shelves in a Japanese supermarket, an elderly woman pausing to look at an item.",
 "c2_empty_podium": "A single empty chair behind a table with one microphone in front of a blue curtain, soft spotlight.",
 # 3장
 "c3_scale": "An antique brass balance scale on a dark desk with a pile of silver coins on one pan and a pile of gold-colored coins on the other, perfectly level.",
 "c3_two_boards": "Two dim glowing rate boards, fully blurred, on opposite walls of an empty bank trading hall at night.",
 "c3_usd_yen": "A US dollar bill and a Japanese banknote, both slightly out of focus, lying side by side on a glass table.",
 "c3_usd_won": "A US dollar bill and a Korean banknote, both slightly out of focus, lying side by side on a wooden table with morning light.",
 "c3_busan_port": "A huge Korean container port at sunrise with rows of gantry cranes loading a large ship, warm light on the water.",
 "c3_chip_fab": "Workers in white cleanroom suits seen from behind walking down a bright yellow-lit semiconductor fabrication corridor.",
 "c3_ship_leaving": "A fully loaded container ship leaving a harbor into open sea at golden hour, seen from a hill above.",
 "c3_yeouido": "The Seoul financial district skyline on a clear bright winter morning with the river in front, sunlight on glass towers.",
 "c3_idle_port": "A quiet Japanese harbor on an overcast day with idle cranes and a few empty container stacks, calm grey water.",
 "c3_long_slide": "A long empty escalator going down in a Tokyo subway station, a single commuter seen from behind far below.",
 # 4장
 "c4_2007_counter": "A Korean bank foreign exchange counter in 2007, customers in winter coats seen from behind waiting in line, mid-2000s interior, grainy film look.",
 "c4_calm_2007": "A sunny Seoul street in late 2007 with shoppers carrying bags seen from behind, relaxed mood, mid-2000s film look.",
 "c4_lehman": "Office workers in suits seen from behind carrying cardboard boxes out of a glass office tower in New York in 2008, grey morning.",
 "c4_floor_2008": "A stock trading floor in 2008 in turmoil, traders seen from behind with hands on their heads facing blurred red screens.",
 "c4_seoul_2008": "Elderly Korean investors seen from behind sitting in a brokerage hall in 2008 looking up at a large blurred red board.",
 "c4_carry": "A businessman seen from behind pulling a suitcase through an empty airport terminal at night, long reflections on the floor.",
 "c4_won_fall": "A crumpled Korean banknote, out of focus, lying on a rain-wet pavement at night with city lights reflected around it.",
 "c4_factory_owner": "A small factory owner seen from behind at a cluttered office desk at night in 2008 holding his head, loan papers spread out, machines visible through a window.",
 "c4_2006_buyer": "A man in a 2006-style suit seen from behind receiving a thick envelope at a bank exchange counter, grainy mid-2000s film look.",
 "c4_hourglass": "An hourglass with sand running on a desk beside a closed bank passbook and a pair of reading glasses, soft side light.",
 "c4_waiting_window": "A person seen from behind standing at an apartment window on a grey day looking out over a city, a closed passbook on the windowsill.",
 # 5장
 "c5_archive": "Long shelves of old bound ledgers and data binders in a quiet archive room, a single reading lamp on a table.",
 "c5_analyst": "An analyst's desk at night covered with printed line charts, fully blurred, a calculator and a ruler, a hand holding a pencil.",
 "c5_seoul_1997": "People in 1997 Seoul seen from behind crowding in front of an electronics shop window watching televisions, winter coats, grainy 1990s film look.",
 "c5_queue_1997": "A long queue of people seen from behind outside a Korean bank in December 1997, cold breath in the air, grainy 1990s film look.",
 "c5_shanghai_2015": "Retail investors seen from behind sitting in a Shanghai brokerage hall in 2015 staring up at a huge blurred board of green and red lights.",
 "c5_london_2016": "The River Thames and the Houses of Parliament in London on a grey misty morning in 2016, a few commuters seen from behind on a bridge.",
 "c5_storm": "Dark storm clouds gathering over a rough sea with a small lighthouse on a rocky point, a beam of light cutting through.",
 "c5_umbrella": "A lone person with a black umbrella seen from behind walking through heavy rain in a financial district between tall towers.",
 "c5_shelter": "A crowd of people seen from behind sheltering under a wide station roof during a downpour, warm lights overhead.",
 # 6장·마무리
 "c6_two_env": "Two envelopes on a wooden table, one next to a passport and a small travel wallet, the other next to a bank passbook, morning light.",
 "c6_suitcase": "An open suitcase being packed on a bed with folded clothes, a passport and a small coin purse, soft daylight.",
 "c6_monitors": "A tidy desk with three small monitors showing fully blurred charts, a notebook and a pen, early morning light.",
 "c6_fed_room": "A large empty central bank boardroom with an oval wooden table, leather chairs and a chandelier, cool morning light.",
 "c6_boj_gate": "The heavy stone entrance of a Japanese central bank building in winter, a guard seen from behind, bare trees.",
 "c6_night_trader": "A trader seen from behind alone in a dark office at night watching one blurred screen, city lights through the window.",
 "c6_forecast_papers": "Several printed research reports with blurred covers fanned out on a meeting table, a hand turning one page.",
 "e_booth_dawn": "A closed currency exchange booth with its shutter down on an empty Seoul street at dawn, first sunlight touching the pavement.",
 "e_two_notes": "A Japanese banknote and a Korean banknote, both out of focus, side by side on a wooden table next to a cup of coffee.",
 "e_morning_window": "A person seen from behind at a high apartment window on a clear winter morning holding a cup, the Seoul skyline and river below.",
 # 썸네일
 "th_yen_stack": "Dramatic close-up of thick stacks of Japanese banknotes, slightly out of focus, on a dark table with warm side light, right half of frame, dark empty space on the left.",
 "th_board_glow": "A currency exchange booth at night with a glowing fully blurred rate board on the right side of the frame, dark empty space on the left, light rain.",
 "th_boj_dark": "A grand stone central bank building in Tokyo at blue hour on the right side of the frame, dramatic sky, dark empty space on the left.",
}
jobs = [{"id": f"il_L261229y_{k}", "raw_prompt": True, "space": False, "hero": False, "body": {"prompt": ST + v}} for k, v in P.items()]
json.dump(jobs, open(HJ + '/scripts/youtube/long/illust/L261229y-real.json', 'w'), ensure_ascii=False, indent=1)
print(len(jobs))
