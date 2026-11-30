"""SOXL 적립 편 화면 영상 만들기 — POV 편(L261207-soxl-pov_fx_render.py)과 같은 방식.
  python3 L261203-soxl-dca_fx_render.py still <폴더> name:t ...   |   render <폴더> name ...   (all = 전부)
같은 폴더에 pov.html(= L261203-soxl-dca_fx.html 복사본)과 node_modules/pretendard 가 있어야 한다."""
import sys, os, json, subprocess
from playwright.sync_api import sync_playwright
WORK = os.environ.get('DCA_WORK', '/home/claude/work/dca'); FPS = 30; DUR = 8.0
HJ = os.environ.get('HJ', '/home/claude/haeja')
CL = json.load(open(HJ + '/scripts/youtube/long/drafts/L261203-soxl-dca_clips.json', encoding='utf-8'))
def main():
    mode, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
    names = sys.argv[3:]
    if names == ['all']: names = list(CL)
    part = os.environ.get('PART')   # "k/n" 이면 n 등분 중 k 번째만
    if part: k, n = map(int, part.split('/')); names = [x for i, x in enumerate(names) if i % n == k]
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--force-device-scale-factor=1'])
        pg = b.new_page(viewport={'width': 1280, 'height': 720}); pg.goto('file://' + os.path.join(WORK, 'pov.html'))
        pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(400); pg.evaluate('c=>setClips(c)', CL)
        if mode == 'still':
            for a in names:
                n, t = a.rsplit(':', 1); pg.evaluate('([n,t])=>render(n,t)', [n, float(t)]); pg.screenshot(path=f'{out}/{n}.jpg', type='jpeg', quality=80)
        else:
            for n in names:
                if os.path.exists(os.path.join(out, n + '.mp4')) and not os.environ.get('FORCE'): continue
                tmp = os.path.join(out, n + '.tmp.mp4')
                ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', str(FPS), '-c:v', 'mjpeg', '-i', '-', '-c:v', 'libx264', '-crf', '20', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', tmp], stdin=subprocess.PIPE)
                for f in range(int(DUR * FPS)):
                    pg.evaluate('([n,t])=>render(n,t)', [n, f / FPS]); ff.stdin.write(pg.screenshot(type='jpeg', quality=90))
                ff.stdin.close()
                if ff.wait() == 0: os.replace(tmp, os.path.join(out, n + '.mp4'))
        b.close()
main()
