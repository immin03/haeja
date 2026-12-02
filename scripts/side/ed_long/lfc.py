"""롱폼 형식 실험 C — 황제의 편지 (lfc, 12/2 17:30) 「지친 당신에게, 로마 황제가 보내는 편지 | 명상록」
계획 LONGFORM-5FORMAT-PLAN-2026-11-30 의 C. 황제(명일)가 1인칭으로 '당신'에게 쓰는 편지.
적용 규칙(12/1 대표): 인트로 짧게·본론부터, 속도 0.86 + 쉼 1.3초, 황제는 기준 얼굴(ref), 현대인 없음(로마 장면만),
로마 장면에 현대 물건 금지, 그림 수 적게(20~30초에 한 장), 썸네일은 이번 편 새 장면 3종.

저장소 루트에서:
  python3 scripts/side/ed_long/lfc.py gen    → scripts/side/gen/EDL261202-lfc*.json(그림) + voices_req.json(tag lfc)
  python3 scripts/side/ed_long/lfc.py spec   → spec_lfc.json
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
TAG = "lfc"
VOICE = "tc_62d66c2d1523be99355fda02"   # 명일(황제)
TEMPO = 0.86
RETAKE = {"c017": 2}   # 12/2 완성본 음성 관문: 끝소리 끌기 1.71초 → 새 테이크, 이 줄만 0.9
TITLE = "지친 당신에게, 로마 황제가 보내는 편지 | 명상록"

STYLE = ("Photorealistic cinematic film still, warm soft natural light, gentle amber and cream tones, medium contrast, not dark, "
         "shallow depth of field, 35mm film look with subtle grain, horizontal 16:9, subject in the middle of the frame. "
         "Ancient Roman setting only: stone, wood, clay, bronze, wool. No modern objects, no modern furniture, no glass, "
         "no text, no letters, no readable writing, no logos.")
EMP_REF = "social/side/gen/ref_emp_face.jpeg"
EMP_ID = ("The man is exactly the person in the reference image: the same face, the same curly grey hair and grey curly beard, "
          "brown tunic and red cloak with a round bronze brooch. Keep his face identical to the reference.")
EMP = "the same man as the reference image (Roman emperor Marcus Aurelius)"
NOP = " Empty scene with no people at all."

# 그림 한 장 = 줄 여러 개. (장면, 황제 여부, [낭독 줄...]) — 출처는 줄 끝 [권.절], 그 장면 위쪽에 표기.
G = [
 # 바로 본론 — 편지 첫머리
 (f"{EMP} writing a letter with a reed pen on papyrus by a clay oil lamp inside a military leather tent at night, warm lamplight on his face", True, [
  "이 편지를 읽는 당신은, 아마 오늘도 많이 지쳤을 겁니다.",
  "잘하려고 애썼는데 결과는 마음 같지 않았고, 그 말을 누구에게도 하지 못했겠지요.",
  "그래서 이 편지를 씁니다. 오늘 밤만큼은, 그 짐을 잠시 내려놓으라고."]),
 ("close-up of a weathered hand resting on a sealed papyrus letter on a rough wooden table, oil lamp glow" + NOP.replace(" at all", " except the hand"), False, [
  "당신이 지친 건, 약해서가 아닙니다.",
  "그만큼 오래, 혼자 버텼기 때문입니다.",
  "그러니 오늘은 스스로를 탓하지 마십시오.",
  "이 편지에는, 내가 가장 힘들던 밤들에 나 자신에게 썼던 말들을 담았습니다."]),
 (f"{EMP} looking up from his writing toward the viewer with a kind tired smile, inside a leather tent at night", True, [
  "나는 로마의 황제, 마르쿠스 아우렐리우스입니다.",
  "전쟁터의 막사에서, 역병과 반란 속에서, 나는 아무에게도 보이지 않을 글을 나 자신에게 썼습니다.",
  "사람들은 훗날 그 글을 명상록이라 불렀지요. 오늘은 그 글을, 당신에게 보냅니다."]),

 # 첫째 — 아침이 무거울 때
 ("first grey light of dawn over a quiet Roman army camp by a misty river, smoke rising from tents" + NOP, False, [
  "첫째로, 아침이 무거운 당신에게.",
  "눈을 떴는데 일어날 힘이 없는 날이 있지요. 나도 그랬습니다.",
  "황제의 이불 속도, 당신의 이불 속만큼 따뜻하고, 나가기 싫었습니다."]),
 (f"{EMP} sitting on the edge of a simple camp bed at dawn, rubbing his eyes, wool blanket, inside a tent", True, [
  "그런 아침마다, 나는 나에게 이렇게 말했습니다.",
  "새벽에 일어나기 싫거든 생각하라. 나는 사람으로서 할 일을 하러 일어나는 것이다. [5.1]",
  "따뜻한 이불 속에 누워 있으려고, 나는 태어난 것이 아니다."]),
 (f"{EMP} washing his face with water from a clay basin at dawn, morning light through the tent opening", True, [
  "거창한 일을 하라는 말이 아닙니다.",
  "오늘 당신 몫의 작은 일 하나. 그것을 하러 일어나면 됩니다.",
  "어제 다 못 했어도 괜찮습니다.",
  "오늘의 일은 오늘만큼만 하면 됩니다. 남은 것은, 내일의 당신이 할 겁니다."]),
 ("a winding stone path up a green hill in soft morning sun, a single walker's footprints in dew" + NOP, False, [
  "나는 이런 글도 남겼습니다.",
  "넘어지더라도 싫증 내지 말고, 낙심하지 말라. 다시 돌아오라. [5.9]",
  "넘어진 날을 세지 마십시오. 다시 일어선 날을 세십시오.",
  "나는 황제였지만, 하루에도 몇 번씩 넘어지고 다시 돌아왔습니다.",
  "그러니 당신도, 몇 번이든 다시 시작해도 됩니다."]),

 # 둘째 — 사람에게 상처받았을 때
 (f"{EMP} standing alone in an empty marble Roman hall after an audience, looking down quietly", True, [
  "둘째로, 사람에게 상처받은 당신에게.",
  "믿었던 사람이 등을 돌리고, 아무렇지 않게 던진 말이 며칠씩 가슴에 남기도 하지요.",
  "황제라고 다르지 않았습니다. 가장 믿었던 장군이 나를 배신했으니까요."]),
 (f"{EMP} writing by lamplight in the tent at night, a calm determined face", True, [
  "그래서 나는 아침마다 미리 적어 두었습니다.",
  "오늘 나는 참견하는 사람, 고마워할 줄 모르는 사람, 오만한 사람을 만날 것이다. [2.1]",
  "그들은 무엇이 선인지 몰라서 그러는 것이다. 그러니 그들이 나를 해칠 수는 없다."]),
 ("a quiet Roman courtyard with a still water basin reflecting the sky, cypress trees, evening" + NOP, False, [
  "누군가 당신에게 상처를 주었다면, 똑같이 갚고 싶을 겁니다.",
  "하지만 나는 이렇게 썼습니다. 가장 좋은 복수는, 그와 같은 사람이 되지 않는 것이다. [6.6]",
  "당신이 그 사람처럼 되지 않은 것. 그것으로 당신은 이미 이겼습니다.",
  "그 사람의 말을 밤새 되씹는다면, 그 사람은 당신의 하루에 이어 당신의 밤까지 가져가는 겁니다.",
  "오늘 밤까지 내어 줄 필요는 없습니다."]),
 (f"{EMP} smiling wryly and shaking his head gently, seated in a Roman villa study", True, [
  "그리고 하나 더. 무례한 사람 때문에 화가 날 때면 이렇게 물어보십시오.",
  "무례한 사람이 하나도 없는 세상이, 가능한가? 가능하지 않다. [9.42]",
  "그러니 오늘 만난 그 사람도, 세상에 꼭 있어야 하는 사람 중 하나일 뿐입니다."]),

 # 셋째 — 남의 시선에 지칠 때
 ("a crowded ancient Roman forum seen from far above, tiny figures, columns, late afternoon haze", False, [
  "셋째로, 남의 눈이 무거운 당신에게.",
  "다들 나를 어떻게 볼까. 그 생각 하나로 하루가 다 가 버리는 날이 있지요.",
  "나는 그 마음이 늘 이상했습니다.",
  "황제인 나도 원로원의 수군거림에, 백성들의 소문에, 밤잠을 설친 적이 많았으니까요."]),
 (f"{EMP} writing thoughtfully at a wooden desk in a Roman study, afternoon light through a small window", True, [
  "사람은 누구나 자기를 가장 사랑하면서, 왜 자기 생각보다 남의 생각을 더 무겁게 여기는가. [12.4]",
  "당신을 가장 오래 아는 사람은, 당신 자신입니다.",
  "그 사람의 평가를 남의 평가보다 가볍게 여기지 마십시오."]),
 ("a single olive tree standing on a quiet hillside under a wide clear sky, golden hour" + NOP, False, [
  "남이 무슨 말을 하고 무슨 생각을 하는지 살피지 않고, 제 할 일이 바른지만 보는 사람은, 얼마나 많은 수고를 더는가. [4.18]",
  "남의 표정은 당신이 정할 수 없는 일입니다.",
  "정할 수 없는 일에 오늘을 쓰지 마십시오.",
  "당신이 정할 수 있는 것은, 오늘 당신이 어떤 마음으로 일하고, 어떤 말을 하느냐. 그것뿐입니다.",
  "그것만 바르게 지키면, 남의 눈은 저절로 가벼워집니다."]),

 # 넷째 — 무언가를 잃었을 때
 (f"{EMP} standing alone at the edge of a Roman garden at dusk, holding a small wooden toy horse, quiet grief", True, [
  "넷째로, 무언가를 잃은 당신에게.",
  "나는 아이들을 여럿 먼저 떠나보냈습니다.",
  "그 슬픔이 어떤 무게인지, 나는 조금은 압니다."]),
 ("a wide calm river flowing past a Roman stone bridge at sunset, leaves drifting on the water" + NOP, False, [
  "그래서 이 말은 쉽게 하지 않습니다.",
  "시간은 흘러가는 강과 같다. 무엇이 나타나면 곧 떠내려가고, 다른 것이 그 자리에 온다. [4.43]",
  "잃은 것은 사라진 것이 아니라, 강물을 따라 다른 모습으로 흘러간 것인지도 모릅니다."]),
 (f"{EMP} sitting on a stone bench in a quiet Roman garden, eyes closed, a faint peaceful smile", True, [
  "잃는다는 것은, 바뀐다는 것일 뿐이다. [9.35]",
  "함께한 시간은 지워지지 않습니다. 그것은 이미 당신의 일부가 되었습니다.",
  "그러니 너무 오래 혼자 울지는 마십시오.",
  "슬픔은 부끄러운 것이 아닙니다. 그만큼 깊이 사랑했다는 뜻이니까요.",
  "다만 그 사랑이, 남은 당신의 날들까지 무너뜨리지 않기를 바랍니다."]),

 # 다섯째 — 오늘이 하찮게 느껴질 때
 ("a modest Roman house kitchen with bread on a wooden board, clay bowls and morning light" + NOP, False, [
  "다섯째로, 오늘이 하찮게 느껴지는 당신에게.",
  "특별한 일 하나 없이 지나간 하루. 그런 날이 쌓이면, 내가 뭘 하고 사나 싶어지지요.",
  "나는 이렇게 썼습니다."]),
 (f"{EMP} watching the sunset from a Roman terrace with a calm expression, warm light", True, [
  "사람은 오직, 지금 이 순간만을 산다. 나머지는 이미 지나갔거나, 알 수 없는 것이다. [3.10]",
  "당신이 가진 것은 지금 이 하루뿐입니다.",
  "그것이 하찮다면, 사실 우리 모두의 삶이 하찮은 것이 됩니다. 그렇지 않지요."]),
 (f"{EMP} writing by lamplight, a gentle smile as he remembers good people", True, [
  "기운이 없을 때 나는, 곁에 있는 사람들의 좋은 점을 하나씩 떠올렸습니다. [6.48]",
  "누군가의 성실함, 누군가의 겸손함, 누군가의 너그러움.",
  "오늘 밤 당신도 한번 해 보십시오. 생각보다 많은 얼굴이 떠오를 겁니다.",
  "그리고 그 얼굴들 가운데, 당신 덕분에 웃었던 사람도 분명히 있을 겁니다.",
  "당신의 평범한 하루가, 누군가에게는 버팀목이었습니다."]),

 # 여섯째 — 내일이 두려울 때
 ("a Roman camp at night under a vast starry sky, small fires glowing, distant mountains" + NOP, False, [
  "여섯째로, 내일이 두려운 당신에게.",
  "아직 오지 않은 내일을, 오늘 밤 미리 몇 번이고 겪고 있지는 않습니까.",
  "나는 그런 밤마다 이 문장을 붙들었습니다."]),
 (f"{EMP} lying awake on a simple camp bed at night looking up at the tent roof, calm, oil lamp low", True, [
  "앞일로 마음을 어지럽히지 말라. 필요하다면 너는 그 일에 닿을 것이다. 지금의 이성을 그대로 지닌 채. [7.8]",
  "내일의 당신은, 오늘의 당신이 걱정하는 것보다 강합니다.",
  "오늘 밤의 당신이 그 일을 미리 다 짊어질 필요는 없습니다.",
  "생각해 보십시오. 지난 몇 해 동안 당신이 밤새 걱정했던 일들 가운데, 정말로 그대로 일어난 것이 몇이나 됩니까.",
  "대부분은 오지 않았고, 온 것도 당신은 결국 지나왔습니다."]),
 ("a small quiet stone room with a single clay oil lamp glowing and a wool blanket on a wooden bench" + NOP, False, [
  "사람들은 쉬려고 시골이나 바닷가, 산속을 찾는다. 그러나 사람이 물러날 곳 가운데, 자기 마음보다 조용한 곳은 없다. [4.3]",
  "멀리 떠나지 않아도 됩니다.",
  "눈을 감고, 숨을 한 번 길게 쉬는 것. 그곳이 당신의 쉼터입니다."]),

 # 일곱째 — 스스로가 미울 때
 (f"{EMP} sitting alone on a stone step in a Roman courtyard at dusk, elbows on knees, reflective", True, [
  "일곱째로, 스스로가 미운 당신에게.",
  "왜 그때 그 말을 했을까. 왜 그 일을 그르쳤을까.",
  "다른 사람은 다 잊었는데, 당신만 아직 그 장면을 붙들고 있지는 않습니까."]),
 ("a clear mountain spring flowing over smooth stones in a quiet green valley, morning sun" + NOP, False, [
  "나는 이렇게 썼습니다.",
  "너를 괴롭히는 것은 그 일 자체가 아니라, 그 일에 대한 너의 판단이다. 그리고 그 판단은, 지금 지울 수 있다. [8.47]",
  "지나간 일은 바꿀 수 없지만, 그 일을 붙드는 손은 오늘 놓을 수 있습니다."]),
 (f"{EMP} writing slowly by lamplight, a soft forgiving expression", True, [
  "해를 입었다는 생각을 버려라. 그러면 해를 입었다는 불평도 사라진다. 그 불평을 버려라. 그러면 해도 사라진다. [4.7]",
  "당신이 당신에게 가장 가혹한 재판관이 되지는 마십시오.",
  "남에게 베풀던 너그러움을, 오늘 밤은 당신 자신에게도 조금 나누어 주십시오.",
  "실수한 당신도, 애쓴 당신도, 모두 같은 당신입니다."]),

 # 여덟째 — 혼자라고 느낄 때
 ("a lone figure's empty wooden stool beside a cold hearth in a stone Roman room at evening, soft window light" + NOP, False, [
  "여덟째로, 혼자라고 느끼는 당신에게.",
  "사람들 속에 있어도, 내 마음을 아는 사람은 하나도 없는 것 같은 밤이 있지요.",
  "황제의 자리는 세상에서 가장 외로운 자리였습니다. 그래서 나는 그 마음을 압니다."]),
 (f"{EMP} writing a long list on a scroll by lamplight, a grateful gentle smile", True, [
  "외로운 밤이면 나는, 내게 무언가를 가르쳐 준 사람들의 이름을 하나씩 적었습니다.",
  "할아버지에게서는 온화함을, 어머니에게서는 소박하게 사는 법을 배웠다. [1권]",
  "명상록의 첫 권은, 그렇게 고마운 사람들의 이름으로 채워져 있습니다."]),
 ("two clay cups and a loaf of bread set on a wooden table for a guest in a warm Roman room, evening lamplight" + NOP, False, [
  "사람은 서로를 위해 존재한다. 그러니 가르치거나, 참아 주어라. [8.59]",
  "당신은 혼자가 아닙니다. 당신이 누군가를 기다리듯, 누군가도 당신을 기다리고 있습니다.",
  "내일은 그 사람에게 먼저, 안부 한마디를 건네 보십시오.",
  "짧은 한마디가, 생각보다 멀리 갑니다."]),

 # 아홉째 — 다 그만두고 싶을 때
 ("a rocky headland standing firm as waves crash against it, golden evening light, spray in the air" + NOP, False, [
  "아홉째로, 다 그만두고 싶은 당신에게.",
  "애쓴 만큼 돌아오지 않고, 버틸 이유가 보이지 않는 날이 있지요.",
  "그런 날 나는, 바닷가의 바위를 떠올렸습니다."]),
 (f"{EMP} standing on a cliff above the sea, cloak moving in the wind, steady calm face", True, [
  "끊임없이 파도가 부딪히는 곶처럼 되어라. 곶은 굳게 서 있고, 그 둘레에서 물결은 잦아든다. [4.49]",
  "바위는 파도를 이기려 하지 않습니다. 그저 그 자리에 서 있을 뿐입니다.",
  "오늘 당신도 이기지 않아도 됩니다. 그 자리에 서 있기만 하면 됩니다."]),
 (f"{EMP} resting a hand on the shoulder of a young Roman soldier by a campfire, encouraging", True, [
  "그리고 좋은 사람이란 무엇인지, 더는 따지지 말고, 그런 사람이 되어라. [10.16]",
  "오늘 하루를 버틴 것. 아무도 몰라도 정직하게 일한 것.",
  "그것이 내가 아는 가장 좋은 사람의 모습입니다."]),

 # 맺음 — 오늘 밤 부탁 세 가지 + 서명
 (f"{EMP} folding a finished papyrus letter carefully by lamplight, tender expression", True, [
  "편지를 마치며, 오늘 밤 당신에게 세 가지만 부탁하겠습니다.",
  "첫째, 오늘 해낸 일 하나를 떠올리고, 그것으로 충분하다고 말해 주십시오.",
  "둘째, 당신을 아프게 한 사람의 말은 오늘 밤 여기 두고 가십시오."]),
 (f"{EMP} pressing a wax seal onto the folded letter with a bronze ring, warm lamplight", True, [
  "셋째, 내일 일은 내일의 당신에게 맡기고, 오늘은 그냥 주무십시오.",
  "당신은 오늘도 충분히 애썼습니다.",
  "이천 년 전의 막사에서, 당신의 벗 마르쿠스가."]),
 ("a sealed papyrus letter resting on a wooden table beside a clay oil lamp that is gently going out, peaceful night" + NOP, False, [
  "이 편지가 위로가 되었다면, 오늘 밤 지친 누군가에게도 전해 주십시오.",
  "매일 밤, 황제처럼 생각하라."]),
]

# 12/2 격자 점검: 현대 물건이 보인 4장(유리 램프·찻주전자·유리창과 철 난로·유약 머그) → 다시 만든다(lfct_)
REDO = {2: "close-up of a weathered man's hand resting on a sealed papyrus letter on a rough wooden table beside a small terracotta clay oil lamp with an open flame, ancient Roman tent interior at night, only the hand visible",
        18: "a simple ancient Roman house kitchen with a round loaf of bread on a rough wooden board, terracotta bowls and an amphora, rough stone walls, morning light from a small square opening without glass" + NOP,
        27: "an empty ancient Roman stone room at evening with a low wooden stool beside a cold open hearth of rough stones, a small unglazed window opening without glass, soft dusk light" + NOP,
        29: "two plain unglazed terracotta cups and a round loaf of bread on a rough wooden table set for a guest, ancient Roman stone room, small clay oil lamp glowing, evening" + NOP}

SRC_RE = re.compile(r"\s*\[([^\]]+)\]\s*$")


def rows():
    """줄 단위 목록. img 는 그림 묶음 번호로."""
    out = []; n = 0
    for g, (scene, emp, lines) in enumerate(G, 1):
        img = f"lfcm_{g:02d}" if emp else f"lfcs_{g:02d}"
        if g in REDO: img, scene = f"lfct_{g:02d}", REDO[g]
        for t in lines:
            n += 1
            m = SRC_RE.search(t); src = m.group(1) if m else None
            out.append({"k": f"c{n:03d}", "n": n, "g": g, "img": img, "scene": scene, "emp": emp, "text": SRC_RE.sub("", t).strip(), "src": src})
    return out


def gen():
    R_ = rows(); seen = set(); M_, S_ = [], []
    for r in R_:
        if r["img"] in seen: continue
        seen.add(r["img"])
        if r["emp"]:
            p = EMP_ID + " " + r["scene"] + ". " + STYLE
            assert len(p) <= 900, (r["img"], len(p))
            M_.append({"id": r["img"], "kind": "image", "endpoint": "xai/grok-imagine-image-2.0", "ref": [EMP_REF],
                       "body": {"aspect_ratio": "16:9", "prompt": p}})
        else:
            p = r["scene"] + ". " + STYLE
            assert len(p) <= 780, (r["img"], len(p))
            S_.append({"id": r["img"], "kind": "image", "endpoint": "z-image/turbo", "raw_prompt": True, "body": {"prompt": p, "aspect_ratio": "16:9"}})
    json.dump(M_, open(os.path.join(ROOT, "scripts/side/gen/EDL261202-lfcm.json"), "w"), ensure_ascii=False, indent=1)
    json.dump(S_, open(os.path.join(ROOT, "scripts/side/gen/EDL261202-lfcs.json"), "w"), ensure_ascii=False, indent=1)
    V = [{"name": r["k"], "id": VOICE, "line": r["text"], "emotion": "tonedown", "tempo": 0.9 if r["k"] in RETAKE else TEMPO, **({"take": RETAKE[r["k"]]} if r["k"] in RETAKE else {})} for r in R_]
    json.dump({"requested": "2026-12-02T08:20", "note": "lfc 황제의 편지 — 황제(명일) 0.86", "tag": TAG, "keep": True,
               "lang": "kor", "model": "ssfm-v30", "emotion": "tonedown", "tempo": 1.0, "voices": V},
              open(os.path.join(ROOT, "scripts/side/voices_req.json"), "w"), ensure_ascii=False, indent=1)
    print(f"그림 황제 {len(M_)}장 · 배경 {len(S_)}장 · 녹음 {len(V)}줄 · 글자 {sum(len(v['line']) for v in V)}")


def subs_of(txt):
    out = []
    for s in re.split(r"(?<=[.?])\s+", txt.strip()):
        if len(s) <= 40 or ", " not in s: out.append(s); continue
        parts = s.split(", "); best = min(range(1, len(parts)), key=lambda i: abs(len(", ".join(parts[:i])) - len(s) / 2))
        out += [", ".join(parts[:best]) + ",", ", ".join(parts[best:])]
    return out


def spec():
    R_ = rows()
    vf = {r["k"]: f"voice_{TAG}_{r['n']:02d}_{r['k']}.mp3" for r in R_}
    vf.update({"o1": "../lf01/voice_lf01_105_o1.mp3", "o2": "../lf01/voice_lf01_106_o2.mp3"})
    subs = {r["k"]: subs_of(r["text"]) for r in R_}
    subs["o1"] = ["좋아요와 구독은, 영상 제작에 큰 힘이 됩니다."]; subs["o2"] = ["감사합니다."]
    shots = [{"type": "black", "dur": 0.3, "fixed": True}]
    groups = {}
    for r in R_: groups.setdefault(r["g"], []).append(r)
    for j, (g, rs) in enumerate(sorted(groups.items())):
        s = {"type": "still", "src": rs[0]["img"], "voice": [r["k"] for r in rs], "pre": 0.8 if j == 0 else 0.6, "gap": 1.3, "post": 1.0,
             "move": {"zoom": [1.0, 1.07] if j % 2 == 0 else [1.07, 1.0]}, "tin": "dissolve", "fin": 0.8}
        srcs = [r["src"] for r in rs if r["src"]]
        if srcs:
            s["overlays"] = [{"kind": "caption", "text": f"명상록 {srcs[0].replace('.', '권 ', 1)}절", "at": 0.4, "pos": "top", "left": 150}]
        shots.append(s)
    shots.append({"type": "finale", "dur": 12.0, "voice": ["o1", "o2"], "pre": 0.8, "gap": 0.8, "post": 1.0, "nocap": True, "tin": "black",
                  "slogan": "매일 밤, 황제처럼 생각하라", "prev_kicker": "다른 이야기  ·  황제의 일기", "amb": ["wind_2.mp3", 0.15], "sfx": []})
    n = len(shots); q = n // 3
    mus = [{"file": f, "at_shot": a, "offset": 0.3, "start": 0, "until_shot": b, "vol": 0.11, "fin": 4, "fout": 4}
           for f, a, b in [("sad_3.mp3", 1, q), ("cinematic_0.mp3", q, 2 * q), ("sad_1.mp3", 2 * q, n)]]
    S = {"root": "../../..", "gen_dir": "social/side/gen", "sfx_dir": "social/side/ed_long/sfx", "music_dir": "social/side/ed_long/music", "out_dir": "_long",
         "intro": {"logo": "docs/emperor/profile_final.png"}, "monologue_fx": "highpass=f=70,", "voice_gain": {"mono": 3.8, "narr": 1.2, "cast": 0.85},
         "cap_scale": 1.35, "corner_logo": "scripts/side/ed_long/corner_logo.png",
         "id": "edl_lfc", "voice_dir": f"social/side/voice_samples/{TAG}", "voice_files": vf, "subs": subs,
         "monologue_voices": [r["k"] for r in R_], "music": mus, "shots": shots, "cast_voices": []}
    json.dump(S, open(os.path.join(HERE, "spec_lfc.json"), "w"), ensure_ascii=False, indent=1)
    print(f"장면 {n}개")


if __name__ == "__main__":
    {"gen": gen, "spec": spec}[sys.argv[1]]()
