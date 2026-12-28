"""제프리 힌턴 'AI판 체르노빌' 편(L261229-hinton-tmi) 사진 요청 → illust/L261229h-real.json (한 톤: 따뜻한 텅스텐 + 짙은 남색, 약간 밝게)"""
import json, os
HJ = os.environ.get('HJ', '/home/claude/haeja')
ST = ("Cinematic film still, photorealistic documentary photography, anamorphic widescreen, warm tungsten and deep navy color grade, "
      "well exposed and slightly bright, shallow depth of field, fine film grain. Absolutely no text, no letters, no numbers, no logos, "
      "no readable signs or screens, no watermark, no recognizable faces. Scene: ")
P = {
 # 훅 — 전기와 돈이 멈추는 일주일
 "blackout_city": "A huge modern city skyline at night during a total blackout, every tower dark, only car headlights on the streets below and a faint glow on the horizon.",
 "apt_blackout": "Rows of Korean apartment towers at night with every window dark except a few with candlelight, an unlit street below.",
 "atm_dark": "A row of bank cash machines in a dim lobby with blank dark screens, a person seen from behind standing in front of one, cold window light.",
 "card_terminal": "Close-up of a hand holding a payment card over a card terminal with a blank dark screen at a shop counter, the cashier's hands waiting.",
 "store_dark": "A convenience store at night with the power out, shelves lit only by a single flashlight beam, a customer seen from behind at the counter.",
 "bank_queue": "A long line of people in winter coats waiting outside a closed bank branch with its shutters down in the early morning, seen from behind.",
 "wallet_coins": "An open wallet with a few coins and one banknote on a kitchen table next to a dark smartphone and a candle.",
 # 1장 — AI
 "server_hall": "A long dark data center corridor with endless server racks and thousands of small blinking indicator lights, no people.",
 "lab_night": "An empty AI research office at night, rows of monitors glowing with abstract blurred light, an empty chair pulled back from a desk.",
 "cage_open": "A steel security cage door standing open inside a server room, the lock hanging loose, cool light spilling through.",
 "kill_switch": "A hand reaching for a large red emergency stop button on an industrial control panel, dramatic side light.",
 "chip_design": "Close-up of a silicon wafer with intricate circuit patterns reflecting rainbow light, held by gloved hands in a cleanroom.",
 # 2장 — 스리마일섬 1979
 "towers_dawn": "Four large concrete cooling towers of a nuclear power plant on a river island at dawn in 1979, mist on the water, two towers releasing steam, grainy 1970s film look.",
 "control_1979": "A 1970s nuclear plant control room with walls of dials, switches and rows of small lit warning lamps, operators in short sleeves seen from behind, grainy film look.",
 "valve_steam": "Thick white steam escaping from large industrial pipes and valves inside a 1970s power plant building, harsh work lights.",
 "evac_cars": "A long line of 1970s American cars leaving a small Pennsylvania town on a two-lane road in grey morning light, seen from behind, grainy film look.",
 "family_pack": "A family in 1970s clothes loading suitcases into a station wagon in front of a suburban house, seen from behind, cooling towers faint on the horizon.",
 "press_1979": "A crowd of 1970s news reporters with film cameras and microphones seen from behind, facing a chain-link fence with cooling towers in the distance.",
 "empty_street_1979": "An empty main street of a small American town in 1979 at midday, shops closed, a single traffic light, grainy film look.",
 "unfinished_tower": "An abandoned half-built concrete cooling tower with rusting scaffolding and idle cranes in an overgrown field under a grey sky.",
 "paper_stacks": "A government office in the 1980s with towering stacks of binders and blueprints on desks, inspectors in shirts and ties seen from behind.",
 "inspector_back": "A safety inspector in a hard hat holding a clipboard, seen from behind, looking up at a massive reactor containment building.",
 # 3장 — 체르노빌 1986
 "pripyat_wheel": "A rusting abandoned ferris wheel in an overgrown amusement park in an empty Soviet city, grey sky, tall weeds, no people.",
 "pripyat_blocks": "Abandoned Soviet apartment blocks with broken windows and trees growing through the pavement, completely empty streets.",
 "buses_1986": "A very long column of 1980s Soviet buses lined up on a city avenue, families with bags boarding, seen from far behind, overcast spring day.",
 "classroom_empty": "An abandoned school classroom with overturned desks, peeling paint and dust in shafts of window light.",
 "ballot_hands": "Close-up of hands dropping folded blank paper ballots into a wooden ballot box in a 1980s Italian polling station.",
 # 4장 — 허가와 통제
 "pill_lab": "A pharmaceutical laboratory bench with rows of glass vials and a scientist's gloved hands holding one vial up to the light.",
 "stamp_desk": "A hand pressing a heavy rubber approval stamp onto a thick stack of documents on a wooden desk, the print out of focus.",
 "vault_guard": "A massive steel vault door in a concrete corridor guarded by two uniformed figures seen from behind, warning lights on the walls.",
 "steel_cask": "A heavy sealed steel container on a reinforced platform inside a secure industrial hall, cool light, no people.",
 "download_hands": "Hands typing on a laptop in a dark bedroom, the screen an abstract bright blur, cables and hard drives on the desk.",
 "capitol_dusk": "The United States Capitol building at dusk under dramatic clouds, the dome lit, seen from a distance.",
 "port_night": "A container port at night with cranes loading containers onto a huge cargo ship, floodlights and reflections on the water.",
 "chip_tray": "Trays of advanced computer chips moving along an inspection line in a bright semiconductor factory, robotic arms above, no people.",
 "korea_fab": "A large modern semiconductor factory complex in Korea at dusk with lit windows and steam vents, seen from across a road.",
 # 5장 — 2027년
 "island_aerial": "Aerial view of a nuclear power plant on a long river island with four cooling towers, two dormant and two releasing steam, autumn trees on the riverbanks, clear morning.",
 "turbine_hall": "Workers in hard hats and orange vests inspecting a giant steam turbine inside a power plant hall, seen from behind, bright work lights.",
 "datacenter_dusk": "An enormous windowless data center campus at dusk with rows of cooling units on the roof and high-voltage power lines running toward it.",
 "power_lines": "High-voltage transmission towers marching across farmland toward a glowing horizon at sunset.",
 "breaker_hand": "A gloved hand gripping a large industrial breaker lever in a power plant switch room, about to push it up.",
 "transformer_truck": "A gigantic electrical transformer on a multi-axle heavy transport truck moving slowly through a plant gate, workers watching from behind.",
 # 2차(12/28 모음 시트 검수 뒤 다시 생성): 불 켜진 창·번호판·상품 글자·컨테이너로 나온 컷 교체
 "city_dark": "A wide view of a large city at night with the power completely out: every building is a black silhouette with no lit windows at all, a full moon and stars above, only a thin line of car headlights on one road.",
 "apt_dark": "Korean apartment towers at night in a total power outage, all windows completely black, the towers as dark silhouettes against a moonlit cloudy sky, one tiny candle glow in a single window.",
 "buses_far": "Seen from a rooftop far away, a very long column of cream-colored 1980s buses stretching down a wide Soviet avenue between apartment blocks on an overcast spring day, tiny figures boarding, no visible plates or markings.",
 "shop_candle": "A small neighborhood shop counter at night during a power outage lit by one candle, bare wooden shelves in deep shadow, a customer's hands holding coins, everything else dark.",
 "cask_hall": "A thick cylindrical stainless steel cask with heavy bolted lid standing alone on a concrete floor inside a secure hall with yellow safety rails, cool overhead light, no people, no markings.",
 "town_square_dark": "People standing in a dark town square at dusk during a blackout looking up at unlit street lamps, seen from behind as silhouettes, deep blue sky.",
 # 마무리
 "sunrise_towers": "Sunrise behind the silhouettes of cooling towers on a river, calm water, a few birds, hopeful warm light.",
 "seoul_morning": "Morning commuters crossing a wide street in Seoul seen from behind, low winter sun between office towers.",
 "desk_two_books": "A quiet study desk by a window in the morning with two closed books, a cup of tea and reading glasses.",
}
jobs = [{"id": f"il_L261229h_{k}", "raw_prompt": True, "space": False, "hero": False, "body": {"prompt": ST + v}} for k, v in P.items()]
json.dump(jobs, open(HJ + '/scripts/youtube/long/illust/L261229h-real.json', 'w'), ensure_ascii=False, indent=1)
print(len(jobs))
