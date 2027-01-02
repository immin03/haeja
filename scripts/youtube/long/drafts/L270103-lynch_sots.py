"""피터 린치 편 원음 구간 자르기 → lib/sot_L270103p_<key>.mp4 + drafts/L270103-lynch_sots.json
구간·자막 시각은 media/stt/pl_*.json 받아쓰기 기준(at = [클립 안 시작 초, 길이])."""
import json, os, subprocess
HJ = os.environ.get('HJ', '/home/claude/haeja'); LIB = HJ + '/scripts/blog/media/lib/'
C = {
 "ai":      ("pl_ai", 14.5, 9.6, [("“저는 AI 주식이 0주입니다.”", 0.2, 3.0), ("“엔비디아는 8개월 전까지 발음도 제대로 못 했습니다.”", 4.9, 4.5)]),
 "lowtech": ("pl_ai", 27.4, 13.0, [("“저는 기술과 가장 거리가 먼 사람입니다.”", 0.1, 1.6), ("“아내도 딸도 기계를 잘 다루는데, 저는 컴퓨터로 아무것도 못 합니다.”", 1.8, 5.9), ("“그래서 제게는 노란 메모지와 전화기뿐입니다.”", 8.7, 4.0)]),
 "caddy1":  ("pl_caddy", 8.7, 7.3, [("“저는 캐디였습니다.”", 0.5, 2.0), ("“손님들이 어떤 주식을 사는지 이야기하면, 저는 몇 달 뒤에 그 주식을 찾아봤습니다.”", 2.8, 4.4)]),
 "caddy2":  ("pl_caddy", 73.6, 6.7, [("“군대에 갔다가 1969년에 돌아왔습니다.”", 0.5, 4.0), ("“모든 게 캐디 덕분입니다.”", 4.9, 1.8)]),
 "know1":   ("pl_know", 5.1, 6.9, [("“주식시장에서 누구에게나 가장 중요한 한 가지는,”", 0.2, 3.3), ("“자기가 가진 게 무엇인지 아는 겁니다.”", 3.6, 3.2)]),
 "know2":   ("pl_know", 27.9, 6.6, [("“10살 아이에게 2분 안에, 왜 이 주식을 갖고 있는지 설명할 수 없다면,”", 0.2, 4.2), ("“그 주식은 갖고 있으면 안 됩니다.”", 4.5, 2.0)]),
 "y87a":    ("pl_1987", 52.8, 12.5, [("“월요일에 시장이 508포인트 떨어졌습니다.”", 0.8, 4.2), ("“제 펀드는 120억 달러에서 80억 달러가 됐습니다.”", 5.6, 2.8), ("“2거래일 만에요. 정신이 번쩍 들더군요.”", 8.5, 3.9)]),
 "y87b":    ("pl_1987", 91.0, 9.0, [("“가입자들이 전화해서 물었습니다. 린치는 지금 뭘 하고 있습니까?”", 0.3, 4.4), ("“지금 6번 홀에 있고, 이븐파입니다.”", 5.0, 3.9)]),
 "corr":    ("pl_corr", 45.3, 8.6, [("“알아야 할 건 이게 전부입니다. 시장은 언젠가 떨어집니다.”", 1.2, 3.5), ("“그럴 준비가 안 됐다면, 주식을 가지면 안 됩니다.”", 5.6, 2.9)]),
 "retire1": ("pl_retire", 18.5, 15.5, [("“저는 이 회사를 사랑했습니다. 지금도 사랑합니다.”", 0.5, 2.4), ("“아버지가 46세에 돌아가셨고,”", 5.7, 2.4), ("“저도 46세였습니다. 그 숫자를 기억하고 있었습니다.”", 8.2, 2.2), ("“저는 토요일마다 7시에 사무실에 있었습니다.”", 10.6, 4.6)]),
 "retire2": ("pl_retire", 47.6, 4.3, [("“아내와 세 딸과 더 많은 시간을 보내고 싶었습니다.”", 0.3, 3.7)]),
 "toast":   ("pl_toast", 6.6, 6.1, [("“주가가 50% 떨어지면 어떻게 하시겠습니까?”", 0.4, 2.3), ("“자기가 가진 걸 이해하지 못하면, 끝입니다.”", 3.6, 2.4)]),
}
out = {}
for k, (src, st, du, ls) in C.items():
    clip = f"sot_L270103p_{k}.mp4"
    w = int(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width", "-of", "csv=p=0", LIB + src + ".mp4"], capture_output=True, text=True).stdout.strip())
    vf = "scale=1280:720" if w >= 1280 else "split[a][b];[a]scale=1280:720,boxblur=24:2,eq=brightness=-0.25[bg];[b]scale=960:720[fg];[bg][fg]overlay=160:0"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(st), "-i", LIB + src + ".mp4", "-t", str(du + 0.4), "-filter_complex" if w < 1280 else "-vf", vf,
                    "-r", "30", "-c:v", "libx264", "-crf", "19", "-preset", "veryfast", "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-movflags", "+faststart", LIB + clip], check=True)
    out[k] = {"clip": clip, "dur": du, "at": [[a, d] for _, a, d in ls], "lines": [t for t, _, _ in ls]}
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'L270103-lynch_sots.json'), 'w'), ensure_ascii=False, indent=1)
print(len(out), round(sum(v['dur'] for v in out.values()), 1))
