#!/bin/bash
# 사용: yt_up.sh <id> <mp4> <meta.json> <hook_<id>.jpg>   meta.json = {"title","description","tags":[],"publish_at"}
# ★ 4번째 인자(첫 화면 표지)는 필수 — 2026-11-05 대표 지시: 쇼츠 썸네일 = 초반 양식 첫 화면, 유튜브 자동 선택 금지
set -e
ID=$1; F=$2; M=$3; J=${4:?썸네일(hook_<id>.jpg) 필요}
[ -s "$J" ] || { echo "썸네일 파일 없음: $J"; exit 1; }
# ★ 제목 검사 (2026-11-06 대표: 제목에 #shorts 같은 태그 금지, 40자 이내) — 어기면 올리지 않는다
python3 - "$M" <<'CHK' || exit 1
import json,sys
t=json.load(open(sys.argv[1])).get("title","").strip()
bad=[]
if not t: bad.append("제목 없음")
if "#" in t: bad.append("제목에 해시태그")
# 2026-11-08: 꼬리는 ` | 명상록` 하나만 허용 (TEMPLATE 제목 규칙, 11/7 대표) — 예전 검사가 모든 | 를 막아 규칙과 충돌했다
body=t[:-len(" | 명상록 (현대판)")] if t.endswith(" | 명상록 (현대판)") else t[:-len(" | 명상록")] if t.endswith(" | 명상록") else t   # 2026-11-18: 현대판 꼬리(TEMPLATE ★ 두 명상록 구분)도 허용
if "|" in body: bad.append("제목에 다른 꼬리(|)")
if len(t)>40: bad.append(f"{len(t)}자(40자 초과)")
if bad: print("제목 규칙 위반:", t, "·", ", ".join(bad)); sys.exit(1)
CHK
# ★ 음성 관문 (2026-11-08 대표: "검수를 꼭 해야 돼") — voice_gate.py 또는 voice_gate_long.py 도장의 sha256 이 이 파일과 같아야 올린다 (2026-11-09 롱폼·소개 쇼츠까지 전부)
python3 - "$ID" "$F" <<'CHK' || exit 1
import hashlib,json,os,re,sys
i,f=sys.argv[1:]
s=f+".voiceqa.json"
if not os.path.exists(s): print("음성 관문 도장 없음 — voice_gate.py / voice_gate_long.py 통과 전에는 올리지 않는다:",s); sys.exit(1)
d=json.load(open(s)); h=hashlib.sha256(open(f,"rb").read()).hexdigest()
if not d.get("passed") or d.get("sha256")!=h: print("음성 관문 도장이 이 파일과 다름 — 다시 검사할 것"); sys.exit(1)
print("음성 관문 도장 확인")
CHK
# ★ 썸네일 검사 (2026-11-06: 13편에 중간 장면 사진이 썸네일로 올라간 사고) — 넘긴 jpg 가 영상 0초 첫 화면과 같아야 올린다
python3 - "$F" "$J" "$ID" <<'CHK' || exit 1
import re,subprocess,sys,tempfile,os
from PIL import Image, ImageChops, ImageStat
v,j,i=sys.argv[1:]
if not re.match(r"ep\d+",i): print("썸네일 첫 화면 검사 건너뜀(데일리 쇼츠 전용 규칙 — 소개 쇼츠·롱폼은 별도 표지)"); sys.exit(0)
f=os.path.join(tempfile.mkdtemp(),"f0.jpg")
subprocess.run(["ffmpeg","-v","error","-y","-ss","0","-i",v,"-frames:v","1",f],check=True)
a=Image.open(f).convert("L").resize((108,192)); b=Image.open(j).convert("L").resize((108,192))
d=ImageStat.Stat(ImageChops.difference(a,b)).mean[0]
if d>4: print(f"썸네일이 영상 첫 화면과 다름(차이 {d:.1f}) — 0초 프레임으로 다시 뽑을 것: {j}"); sys.exit(1)
print(f"썸네일 검사 통과(차이 {d:.1f})")
CHK
# ★ 재사용 관문 (2026-11-18 대표: "재사용 높은 거 올리면 안 될 것 같아 … 앞으로만 잘 올라가게") — 같은 채널 앞뒤 7일에 쓴 장면이 30%를 넘거나(2컷까지는 허용)
#   밤 책상·촛불·막사 장면이 50%를 넘으면 올리지 않는다. 로마 데일리 쇼츠(ep…)만. 사용 기록(library.py check --record)을 먼저 남긴 뒤 부른다.
if echo "$ID" | grep -Eq '^ep[0-9]+'; then
  AT=$(python3 -c "import json,sys;print(json.load(open(sys.argv[1])).get('publish_at') or '')" "$M")
  ( cd "$(dirname "$0")" && python3 authentic_check.py --gate "$ID" ${AT:+--at="$AT"} ) || { echo "재사용 관문 실패 — fx_$ID.json 의 장면을 최근 7일에 안 쓴 것으로 바꿔 다시 렌더한 뒤 올린다(library.py find, hfr_ 새 클립 우선)"; exit 1; }
fi
U=https://msjbrwyzkiueqnzjeicm.supabase.co/functions/v1/ed-yt-long
A="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Im1zamJyd3l6a2l1ZXFuemplaWNtIiwicm9sZSI6ImFub24iLCJpYXQiOjE3OTE4NTk0NTcsImV4cCI6MjEwNzQzNTQ1N30.RIq2MRW8bwHQUO_dPeIarujjWcYD_dXn06icr1Mpmuw"
K="${ED_KEY:?ED_KEY 필요: app_config ed_yt_long_key}"
SKEY="ed_yt_up_$ID"; T=$(mktemp -d)
call(){ curl -s -m 150 -X POST $U -H "Content-Type: application/json" -H "Authorization: Bearer $A" -H "apikey: $A" --data-binary "$1"; }
split -b 33554432 -d -a 3 "$F" $T/p
N=$(ls $T/p* | wc -l); TOTAL=$(stat -c%s "$F")
R=$(call "{\"key\":\"$K\",\"action\":\"sign\",\"prefix\":\"$ID\",\"n\":$N}")
i=0; for u in $(echo "$R" | python3 -c "import sys,json;print('\n'.join(json.load(sys.stdin)['urls']))"); do
  # 2026-12-10: 조각 PUT 이 조용히 실패한 일(12/9 lf09 '조각 받기 실패') — 응답 코드를 보고 최대 4번 다시 보낸다
  ok=; for a in 1 2 3 4; do c=$(curl -s -o /dev/null -w '%{http_code}' -m 300 -X PUT "$u" -H "Content-Type: application/octet-stream" -H "x-upsert: true" --data-binary @$T/p$(printf %03d $i)); case "$c" in 2*) ok=1; break;; esac; echo "조각 $i 올리기 응답 $c — 다시 ($a)"; sleep 5; done
  [ -n "$ok" ] || { echo "조각 $i 올리기 실패"; exit 1; }; i=$((i+1)); done
python3 - "$K" "$ID" "$TOTAL" "$SKEY" "$M" "$F" > $T/start.json <<'P'
import json,sys
k,i,t,s,m,f=sys.argv[1:]; d=json.load(open(m)); d.update({"key":k,"action":"start","prefix":i,"total":int(t),"state_key":s,"category":"27","voice_qa":json.load(open(f+".voiceqa.json"))["ed_posts_voice_qa"]}); print(json.dumps(d,ensure_ascii=False))
P
call @$T/start.json; echo
for n in $(seq 1 20); do R=$(call "{\"key\":\"$K\",\"action\":\"push\",\"state_key\":\"$SKEY\"}"); echo "$R"; echo "$R" | grep -q '"done":true' && break; done
ED_KEY=$K "$(dirname "$0")/yt_thumb.sh" "$ID" "$J"
# 2026-11-14 대표 "재생 목록도 명상록 / 현대판 각각 구분": 이야기형(st·px·sw 로 시작하는 편, 또는 meta.json format=story)은 '명상록 (현대판)', 나머지는 '명상록' 재생목록에 넣는다
VID=$(echo "$R" | python3 -c "import sys,json;print(json.loads(sys.stdin.read().strip().splitlines()[-1]).get('video_id',''))" 2>/dev/null)
PL=$(python3 -c "import json,re,sys;d=json.load(open('$M'));print('ed_pl_modern' if d.get('format')=='story' or re.match(r'(st|px|sw)\d','$ID') else 'ed_pl_classic')")
[ -n "$VID" ] && { echo "재생목록 $PL ← $VID"; call "{\"key\":\"$K\",\"action\":\"playlist\",\"list\":\"$PL\",\"video_ids\":[\"$VID\"]}"; echo; }
call "{\"key\":\"$K\",\"action\":\"clean\",\"state_key\":\"$SKEY\"}"; echo; rm -rf $T
