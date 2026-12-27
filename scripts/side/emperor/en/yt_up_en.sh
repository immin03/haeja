#!/bin/bash
# 사용: ED_KEY=<app_config ed_yt_long_key> en/yt_up_en.sh <id> <mp4> <meta.json> <cover.jpg>
#   meta.json = {"title","description","tags":[],"publish_at":"<UTC ISO>"}  → 영어 채널 The Emperor's Diary 에 API 로 예약 업로드한다.
# 2026-12-28: 크롬 스튜디오 업로드(집 PC 데스크톱 앱 작업)가 12/17부터 멈춰 API 업로드로 바꿈. Supabase 함수 ed-yt-en (youtube_account id=3).
# 음성 관문 도장(<mp4>.voiceqa.json)의 sha256 이 파일과 같아야 올린다. 끝나면 마지막 줄에 VIDEO_ID=<id> 를 찍는다.
set -e
ID=$1; F=$2; M=$3; J=$4
[ -s "$F" ] && [ -s "$M" ] || { echo "파일 없음"; exit 1; }
python3 - "$F" "$M" <<'CHK' || exit 1
import hashlib,json,os,re,sys
f,m=sys.argv[1:]; s=f+".voiceqa.json"
if not os.path.exists(s): print("음성 관문 도장 없음:",s); sys.exit(1)
d=json.load(open(s)); h=hashlib.sha256(open(f,"rb").read()).hexdigest()
if not d.get("passed") or d.get("sha256")!=h: print("음성 관문 도장이 이 파일과 다름"); sys.exit(1)
t=json.load(open(m)); bad=[]
if not t.get("title","").strip(): bad.append("제목 없음")
if re.search(r"korean|translated|한국", (t.get("title","")+" "+t.get("description","")), re.I): bad.append("한국 채널·번역 언급(독립 채널 규칙)")
if bad: print("메타 규칙 위반:", ", ".join(bad)); sys.exit(1)
print("도장·메타 확인")
CHK
U=https://msjbrwyzkiueqnzjeicm.supabase.co/functions/v1/ed-yt-en
A="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Im1zamJyd3l6a2l1ZXFuemplaWNtIiwicm9sZSI6ImFub24iLCJpYXQiOjE3OTE4NTk0NTcsImV4cCI6MjEwNzQzNTQ1N30.RIq2MRW8bwHQUO_dPeIarujjWcYD_dXn06icr1Mpmuw"
K="${ED_KEY:?ED_KEY 필요: app_config ed_yt_long_key}"
SKEY="ed_yt_up_en_$ID"; T=$(mktemp -d)
call(){ curl -s -m 150 -X POST $U -H "Content-Type: application/json" -H "Authorization: Bearer $A" -H "apikey: $A" --data-binary "$1"; }
put(){ ok=; for a in 1 2 3 4; do c=$(curl -s -o /dev/null -w '%{http_code}' -m 300 -X PUT "$1" -H "Content-Type: $3" -H "x-upsert: true" --data-binary @"$2"); case "$c" in 2*) ok=1; break;; esac; echo "올리기 응답 $c — 다시 ($a)"; sleep 5; done; [ -n "$ok" ]; }
W=$(call "{\"key\":\"$K\",\"action\":\"whoami\"}"); echo "$W" | grep -q '"ok":true' || { echo "영어 채널 연결 확인 실패: $W"; exit 1; }
split -b 33554432 -d -a 3 "$F" $T/p
N=$(ls $T/p* | wc -l); TOTAL=$(stat -c%s "$F"); TH=false; [ -s "$J" ] && TH=true
R=$(call "{\"key\":\"$K\",\"action\":\"sign\",\"prefix\":\"en_$ID\",\"n\":$N,\"thumb\":$TH}")
i=0; for u in $(echo "$R" | python3 -c "import sys,json;print('\n'.join(json.load(sys.stdin)['urls']))"); do
  if [ $i -lt $N ]; then put "$u" "$T/p$(printf %03d $i)" application/octet-stream || { echo "조각 $i 올리기 실패"; exit 1; }
  else put "$u" "$J" image/jpeg || echo "표지 올리기 실패(계속)"; fi; i=$((i+1)); done
python3 - "$K" "$ID" "$TOTAL" "$SKEY" "$M" "$F" > $T/start.json <<'P'
import json,sys
k,i,t,s,m,f=sys.argv[1:]; d=json.load(open(m)); d.update({"key":k,"action":"start","prefix":"en_"+i,"total":int(t),"state_key":s,"category":"27","voice_qa":json.load(open(f+".voiceqa.json"))["ed_posts_voice_qa"]}); print(json.dumps(d,ensure_ascii=False))
P
call @$T/start.json; echo
for n in $(seq 1 20); do R=$(call "{\"key\":\"$K\",\"action\":\"push\",\"state_key\":\"$SKEY\"}"); echo "$R"; echo "$R" | grep -q '"done":true' && break; sleep 2; done
VID=$(echo "$R" | python3 -c "import sys,json;print(json.loads(sys.stdin.read().strip().splitlines()[-1]).get('video_id',''))" 2>/dev/null)
[ "$TH" = true ] && [ -n "$VID" ] && { call "{\"key\":\"$K\",\"action\":\"thumb\",\"state_key\":\"$SKEY\"}" | cut -c1-120; echo; }
call "{\"key\":\"$K\",\"action\":\"clean\",\"state_key\":\"$SKEY\"}"; echo; rm -rf $T
[ -n "$VID" ] && echo "VIDEO_ID=$VID" || { echo "업로드 실패"; exit 1; }
