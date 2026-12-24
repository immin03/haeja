"""머스크 노후 편(L261226-musk-retire) 사진 요청 → illust/L261226x-real.json (한 톤: 따뜻한 텅스텐 + 짙은 남색, 약간 밝게)"""
import json, os
HJ = os.environ.get('HJ', '/home/claude/haeja')
ST = ("Cinematic film still, photorealistic documentary photography, anamorphic widescreen, warm tungsten and deep navy color grade, "
      "well exposed and slightly bright, shallow depth of field, fine film grain. Absolutely no text, no letters, no numbers, no logos, "
      "no readable signs or screens, no watermark, no recognizable faces. Scene: ")
P = {
 # 훅
 "bankbook_table": "Close-up of a middle-aged Korean person's hands holding a closed bank passbook at a small kitchen table in a Seoul apartment, a cup of barley tea, soft evening light.",
 "transfer_phone": "A hand holding a smartphone over a desk at night, the screen an abstract blurred glow, a paper calendar and reading glasses beside it.",
 "apartment_dusk": "Rows of Korean apartment towers at dusk with hundreds of lit windows, a quiet street below.",
 "coin_jar": "A large glass jar half filled with coins and folded bills on a wooden shelf, warm lamp light, family photos out of focus behind.",
 # 1장
 "podcast_empty": "An empty podcast set inside a vast modern factory, three chairs and three microphones on stands, industrial lights overhead.",
 "tax_office": "A government office counter with stacks of paper folders and a rubber stamp, clerks seen from behind, daylight through blinds.",
 "robot_warehouse": "An enormous automated warehouse, humanoid robots carrying boxes along endless full shelves, no people, bright clean light.",
 "full_shelves": "A supermarket aisle with shelves overflowing with fresh food and goods, no people, generous warm light.",
 "garden_veg": "An older man kneeling in a backyard vegetable garden picking tomatoes on a sunny afternoon, seen from behind.",
 "surgery_robot": "A surgical robot with precise white arms in a spotless operating room, no people, cool clean light.",
 "empty_office": "A large open-plan office at midday with every desk empty and chairs pushed in, sunlight across the floor.",
 # 2장
 "headline_phones": "Dozens of smartphones lighting up on cafe tables and in commuters' hands across a city, abstract glowing screens, seen from above.",
 "rough_road": "A cracked uneven mountain road in a storm at dusk with a single car's headlights far ahead and bright clear sky beyond the ridge.",
 "street_unrest": "A wide city avenue at night with a large crowd seen from far behind holding blank placards, street lamps and haze, calm documentary tone.",
 "bridge_fog": "A long suspension bridge disappearing into thick fog at dawn, the far end glowing with sunlight.",
 # 3장 1930
 "london_1930": "A foggy London street in 1930, men in long coats and hats walking away from the camera, a double-decker bus, gas lamps.",
 "queue_1930": "A long line of unemployed men in worn coats and flat caps waiting outside a brick building in 1930, seen from behind, grey winter light.",
 "desk_1930": "A 1930s economist's study, a black typewriter with a blank page, a fountain pen, round spectacles and stacked books on an oak desk by a window.",
 "manuscript": "A hand in a tweed sleeve writing with a fountain pen on loose paper under a brass desk lamp, the handwriting out of focus.",
 "factory_1930": "A 1930s factory floor with long rows of belt-driven machines and workers in caps seen from behind, shafts of light through high windows.",
 "leisure_lawn": "People in 1930s clothes relaxing on a wide park lawn on a sunny weekday, deck chairs and a picnic, seen from behind.",
 "night_office": "A modern glass office tower at night with many floors still lit, workers at desks seen small through the windows.",
 "commute_crowd": "A packed subway platform at morning rush hour in a big city, commuters seen from behind waiting for a train.",
 "robotaxi_night": "A driverless white car with an empty driver's seat stopped at a crossing on a rainy city street at night, reflections on wet asphalt.",
 "clock_tower": "A large old clock tower against a pale sky seen from below, pigeons flying past, the clock face softly out of focus.",
 # 4장 한국
 "office_box": "A man in his fifties in a suit carrying a cardboard box of belongings out of an office lobby, seen from behind, afternoon light.",
 "elder_guard": "An elderly apartment security guard in uniform sweeping fallen leaves at an apartment entrance in Korea at dawn, seen from behind.",
 "elder_delivery": "A grey-haired man pushing a hand cart stacked with parcels along a narrow Seoul alley in the morning, seen from behind.",
 "bills_table": "Utility bills, a calculator and a small stack of banknotes spread on a low table in a Korean living room, an older couple's hands sorting them.",
 "market_basket": "An older woman's hands choosing vegetables at a traditional Korean market stall, a small half-filled basket, warm morning light.",
 "hospital_wait": "An older couple sitting side by side in a hospital waiting area in Korea, seen from behind, soft daylight from tall windows.",
 "bus_dawn": "Older commuters in winter jackets boarding a city bus before sunrise in Seoul, breath visible in the cold, seen from behind.",
 "calendar_desk": "A plain desk calendar with blank pages beside a retirement gift clock and a framed blurry family photo on a tidy home desk.",
 "empty_wallet": "An open worn leather wallet with a single banknote on a bedside table, an alarm clock softly out of focus.",
 # 5장·마무리
 "two_paths": "A country road splitting in two in early morning mist, one branch sunlit and one in shadow, a lone walker seen from behind at the fork.",
 "couple_walk": "A retired couple walking arm in arm along a riverside park path in Seoul on a clear autumn morning, seen from behind.",
 "mega_factory": "A gigantic modern car factory building under a wide Texas sunset sky, tiny cars in the parking lot, no signs.",
 "meeting_hall": "A huge shareholder meeting hall seen from the back rows, an empty lit stage far ahead, the audience as dark silhouettes.",
 "vault_door": "A massive round steel bank vault door standing half open in a marble hall, warm light spilling from inside.",
 "savings_hands": "Close-up of two older hands placing a bank passbook into a drawer and closing it gently, morning window light.",
 "sunrise_river": "Sunrise over the Han River in Seoul with bridges and apartment towers in silhouette, calm water, a few early walkers far away.",
 "window_morning": "A quiet living room in a Korean apartment in the morning, a kettle steaming, sunlight across a wooden floor, a folded newspaper with blurred print.",
}
jobs = [{"id": f"il_L261226x_{k}", "raw_prompt": True, "space": False, "hero": False, "body": {"prompt": ST + v}} for k, v in P.items()]
json.dump(jobs, open(HJ + '/scripts/youtube/long/illust/L261226x-real.json', 'w'), ensure_ascii=False, indent=1)
print(len(jobs))
