"""최종 화면 시작 시각 찾기 — 완성 영상에서 아웃트로(끝 화면)가 열리는 순간을 잰다.
사용: python3 endscreen_time.py <video.mp4>
출력: 아웃트로 시작(초) · 스튜디오 입력값(분:초:프레임) · 길이. 유튜브 최종 화면 요소는 이 시각부터 끝까지 건다.
(2026-12-05 대표 "엔딩 화면 위치랑 나오는 타이밍 잘 맞춰줘 항상")"""
import subprocess, sys, numpy as np

def frame(f, t):
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", f, "-frames:v", "1",
                        "-vf", "scale=160:90,format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
    return np.frombuffer(r, np.uint8).astype(float)

def main(f):
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f],
                               capture_output=True, text=True).stdout)
    fps_s = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=r_frame_rate",
                            "-of", "csv=p=0", f], capture_output=True, text=True).stdout.strip()
    a, b = fps_s.split("/"); fps = float(a) / float(b)
    ref = frame(f, dur - 1.5)                     # 끝 화면이 다 그려진 모습
    t = dur - 1.5; step = 1 / 8; start = None
    while t > dur - 20:                           # 뒤에서부터 끝 화면과 크게 달라지는 순간을 찾는다
        t -= step
        if np.abs(frame(f, t) - ref).mean() > 18: start = t + step; break
    if start is None: print("아웃트로 경계를 못 찾음 — 직접 확인"); return 1
    start = round(start + 0.25, 2)                # 전환이 끝난 뒤로 살짝
    m, s = divmod(start, 60); fr = int(round((s - int(s)) * fps))
    ln = dur - start
    print(f"outro_start={start:.2f}s studio={int(m):02d}:{int(s):02d}:{fr:02d} length={ln:.2f}s"
          + ("  ※ 5초 미만: 최종 화면 못 검 — 끝 장면 endscreen 늘려 재렌더" if ln < 5 else ""))
    return 0

if __name__ == "__main__": sys.exit(main(sys.argv[1]))
