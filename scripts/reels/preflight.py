"""렌더 보내기 전 로컬 점검 (2026-11-21 대표: 효율 극대화) — 서버 렌더(체크아웃만 수 분)를 돌리기 전에 몇 초 안에 막힐 것을 다 잡는다.
  PYTHONPATH=scripts/reels python3 scripts/reels/preflight.py <id> [...]
점검: 대본 존재·자막=내레이션 등 gate 규칙·쇼츠 표지 대본(thumbs_bw) 존재·표지 사진 존재·(11/30~) v5 표지·주제어·'곳' 표기. 하나라도 걸리면 exit 1.
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, ".."))
LIB = os.path.join(HERE, "..", "blog", "media", "lib")
bad = 0
for i in sys.argv[1:]:
    p = os.path.join(HERE, "specs", f"{i}.json")
    if not os.path.exists(p): print(f"✗ {i}: 대본 없음"); bad += 1; continue
    spec = json.load(open(p, encoding="utf-8"))
    try:
        import gate; gate.enforce(spec)
    except (Exception, SystemExit) as e: print(f"✗ {i}: gate {e}"); bad += 1; continue
    if spec.get("platform") == "youtube" and spec.get("thumb_end", True) and spec.get("look") != "classic":
        tb = os.path.join(HERE, "thumbs_bw", f"{i}.json")
        if not os.path.exists(tb) and not spec.get("thumb_file"): print(f"✗ {i}: 표지 대본 thumbs_bw/{i}.json 없음"); bad += 1; continue
        if os.path.exists(tb):
            ph = json.load(open(tb, encoding="utf-8")).get("photo")
            if ph and not os.path.exists(os.path.join(LIB, ph)): print(f"✗ {i}: 표지 사진 {ph} 없음"); bad += 1; continue
            # 2026-11-30 대표 "썸네일 규칙 좀 따라가 줘 제발": 11/30 이후 새 쇼츠는 v5 표지 + 주제어 + 직관적 표기를 렌더 전에 막는다
            if i[1:7] >= "261130":
                tbj = json.load(open(tb, encoding="utf-8")); why = []
                if tbj.get("v") != 5: why.append('표지가 v5 가 아님("v": 5 — 롱폼 최신 썸네일 틀)')
                if not tbj.get("tag") and not tbj.get("lines"): why.append("표지 배너(tag) 없음")
                subj = tbj.get("subject") or []
                cov = " ".join([tbj.get("tag", ""), tbj.get("l1", ""), tbj.get("l2", "")] + list(tbj.get("lines") or []))
                if not subj: why.append('표지 subject(주제어 목록) 없음')
                for w in subj:
                    if w not in cov: why.append(f"표지 제목에 주제어 '{w}' 가 안 보임")
                    if w not in spec.get("title", ""): why.append(f"영상 제목에 주제어 '{w}' 가 없음")
                if tbj.get("l2", "").rstrip().endswith("?") and len(tbj.get("l2", "").strip()) <= 6: why.append("둘째 줄이 '○○은?' 처럼 주어 없는 짧은 질문 — 무슨 얘기인지 바로 알게")
                if why: print(f"✗ {i}: " + " · ".join(why)); bad += 1; continue
    if i[1:7] >= "261130":
        import re
        txt = json.dumps([spec.get("title"), spec.get("banner"), spec.get("banner_tag"), spec.get("scenes")], ensure_ascii=False)
        m = re.findall(r"(?:\d+|한|두|세|네|다섯)\s?곳", txt)
        if m: print(f"✗ {i}: 회사 수를 '곳'으로 셈 {sorted(set(m))} — '개'로 (2026-11-29 대표)"); bad += 1; continue
    print(f"✓ {i}: 렌더 보내도 됨")
sys.exit(1 if bad else 0)
