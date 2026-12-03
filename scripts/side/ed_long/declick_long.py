"""롱폼 완성본 클릭 보정 (AAC 기준 반복).
사용: python3 declick.py <in.mp4> <out.mp4>
오디오를 48k 로 빼서 AAC 로 눌렀다 풀어 voice_gate_long 의 클릭 기준(조용한 곳(5ms RMS<.05)에서 표본 차이 > .25)으로 찾고,
그 자리 ±12ms 를 0.05 배로 눌러 0곳이 될 때까지 반복. 영상은 copy 로 다시 묶는다."""
import subprocess, sys, tempfile, os, numpy as np
SR = 48000
src, out = sys.argv[1:3]; T = tempfile.mkdtemp()


def dec(f, ch=2, sr=SR):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ac", str(ch), "-ar", str(sr), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(r, np.float32).reshape(-1, ch).copy()


def clicks(m):
    d = np.abs(np.diff(m)); w = int(.005 * 16000); e = np.sqrt(np.convolve(m ** 2, np.ones(w) / w, "same"))
    return np.where((d > .25) & (e[1:] < .05))[0]


def aac_roundtrip(x):
    raw = os.path.join(T, "a.f32"); x.astype(np.float32).tofile(raw); m4a = os.path.join(T, "a.m4a")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", raw, "-c:a", "aac", "-b:a", "192k", m4a], check=True)
    return m4a


x = dec(src)
for it in range(12):
    m4a = aac_roundtrip(x); y = dec(m4a, 1, 16000)[:, 0]; c = clicks(y) * 3   # 관문과 같은 16k 모노에서 찾고 48k 자리로
    print(f"반복 {it}: 클릭 {len(c)}곳", flush=True)
    if not len(c): break
    h = int(.012 * SR)
    for i in c: x[max(0, i - h):i + h] *= 0.05
else:
    sys.exit("클릭이 남음")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-i", m4a, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "copy", "-movflags", "+faststart", out], check=True)
print("완료", out)
