"""롱폼 일러스트 생성기 (2026-11-01, 제1 원칙 49 보완 — 벤치마크처럼 장면마다 그림으로)
작업 목록: scripts/youtube/long/illust/*.json (리스트, 형식은 scripts/side/gen.py 와 같다)
  {"id": "il_L261101_flyers", "kind": "image", "endpoint": "xai/grok-imagine-image-2.0",
   "body": {"prompt": "...", "aspect_ratio": "16:9"}}
결과: scripts/blog/media/lib/<id>.(png|jpg) + 같은 이름 .json — 원고에서 "lib": "<id>.jpg" 로 바로 쓴다.
- 밸류노트 그림체(STYLE)를 프롬프트 앞에 자동으로 붙인다. 글자·숫자·로고는 그림에 넣지 않는다(화면 글씨는 렌더러가 쓴다).
- 이미 결과가 있으면 건너뛴다. 한 번 실행 비용 상한: 환경변수 YT_ILLUST_MAX_USD (기본 2달러). 사이드 채널 예산과 별개.
"""
import glob, json, os, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "scripts", "side")); sys.path.insert(0, os.path.join(ROOT, "scripts", "higgsfield"))
import gen  # noqa: E402  (Higgsfield 제출·대기·저장 재사용)
import hf   # noqa: E402

gen.OUT = os.path.join(ROOT, "scripts", "blog", "media", "lib")
STYLE = ("Editorial storybook illustration for a Korean finance explainer video. Hand-drawn deep navy ink linework with soft watercolor wash "
         "on warm ivory paper texture, limited palette of navy, ivory and muted gold with small warm accents, gentle light, clear single focal point, "
         "calm and intelligent mood, generous empty space around the subject. Absolutely no text, no letters, no numbers, no logos, no watermark. Scene: ")


SPACE = " Composition: keep the left 40 percent of the frame as calm, nearly empty ivory paper wash (room for handwritten notes); place the main subject in the right 60 percent."

# 2026-12-09 23:40 대표 "1,2,3회차 이런 거 하지 말고 바로 할 수 있게 조치해": 롱폼 그림·영상은 회당 3달러(사이드 채널 상한)에 묶지 않고
# 한 번에 만든다. 롱폼 전용 상한 20달러(실행 입력 max_usd 로 낮출 수 있음). 사이드 채널 gen.py 상한 3달러는 그대로.
ILLUST_HARD_CAP = 20.0

KEEP_GROK = set()  # 11/13 대표님: 한 번 쓰고 마는 건 무조건 Z-Image


def main(only=None):
    """4개씩 동시에 만든다 (한 장 30~100초)"""
    from concurrent.futures import ThreadPoolExecutor
    H = hf.auth_headers(); spent = 0.0; cap = min(float(os.environ.get("YT_ILLUST_MAX_USD", "15")), ILLUST_HARD_CAP); batch = []
    for f in sorted(glob.glob(os.path.join(ROOT, "scripts", "youtube", "long", "illust", "*.json"))):
        if only and os.path.basename(f)[:-5] not in only: continue
        for j in json.load(open(f, encoding="utf-8")):
            if j.get("disabled"): continue
            j = dict(j); j.setdefault("kind", "image"); j.setdefault("endpoint", "xai/grok-imagine-image-2.0")
            # 2026-11-13 대표님 결정: 반복해서 쓰는 공용 사진(base-)·썸네일·강조 컷(hero)은 Grok($0.06)에 한 번 투자,
            # 한 편에만 쓰는 장면 사진은 Z-Image($0.014). 이미 Grok으로 반쯤 만든 편(KEEP_GROK)은 톤 맞추려 Grok 유지.
            fn = os.path.basename(f)[:-5]
            if (j["endpoint"].startswith("xai/grok-imagine-image") and not j.get("hero")
                    and not fn.startswith("base-") and "thumb" not in fn and fn not in KEEP_GROK):
                j["endpoint"] = "z-image/turbo"
            b = dict(j.get("body", {})); b.setdefault("aspect_ratio", "16:9")
            if not j.get("raw_prompt"): b["prompt"] = STYLE + b.get("prompt", "") + (SPACE if j.get("space", True) else "")
            j["body"] = b
            # 2026-12-09: 이미 만든 결과는 비용 계산에서 뺀다 (만든 것까지 상한에 세어 새 컷을 하나도 못 만들고 끝난 일)
            if any(os.path.exists(os.path.join(gen.OUT, j["id"] + e)) for e in (".mp4", ".png", ".jpg", ".jpeg", ".webp")):
                print(f"[{j['id']}] 이미 있음 — 건너뜀"); continue
            c = gen.est(j)
            if spent + c > cap: print(f"[{j['id']}] 상한 {cap}달러 초과 — 건너뜀"); continue
            spent += c; batch.append(j)
    with ThreadPoolExecutor(4) as ex: list(ex.map(lambda j: gen.run(j, H, 0.0), batch))
    print(f"이번 실행 비용(추정 상한): {spent:.2f}달러 · {len(batch)}건")
    # 2026-11-13: 크레딧 부족으로 실패하면 관리자 알림(푸시) — 밤새 생성이 멈춘 걸 아침에야 안 일 재발 방지
    low = 0
    for j in batch:
        rp = os.path.join(ROOT, "scripts", "blog", "media", "lib", j["id"] + ".json")
        try:
            if "credit balance" in json.dumps(json.load(open(rp, encoding="utf-8"))): low += 1
        except Exception: pass
    if low:
        print(f"⚠ Higgsfield 크레딧 부족으로 {low}건 실패 — 충전 필요")
        try:
            import urllib.request
            body = json.dumps({"run_id": os.environ.get("GITHUB_RUN_ID", ""), "workflow": "yt-illust",
                               "rows": [{"item": "밸류노트 이미지 생성", "lang": "err", "chars": 0, "cached_chars": low}]}).encode()
            urllib.request.urlopen(urllib.request.Request("https://msjbrwyzkiueqnzjeicm.supabase.co/functions/v1/vn-tts-log", data=body,
                                   headers={"Content-Type": "application/json"}, method="POST"), timeout=20).read()
        except Exception as e: print("  알림 실패:", e)


if __name__ == "__main__":
    main(sys.argv[1:] or None)
