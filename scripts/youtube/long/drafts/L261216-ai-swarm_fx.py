"""AI 에이전트 집단 해킹 편 코드 그래픽 렌더: python3 L261211-ai-debt-chain_fx.py still|video [이름 ...]
globe/cfg_L261216s/<이름>.json → scripts/blog/media/lib/globe_L261216s_fx_<이름>.mp4 (still은 /tmp/dfx/<이름>_<초>.jpg)"""
import sys, os, json, subprocess, glob, http.server, threading, functools
from playwright.sync_api import sync_playwright
HJ = os.environ.get('HJ', '/home/claude/haeja')
GLB = HJ + '/scripts/youtube/long/globe/'
CFG = GLB + 'cfg_L261216s/'
LIB = HJ + '/scripts/blog/media/lib/'
FPS = 24

def serve():
    h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=GLB)
    h.log_message = lambda *a, **k: None
    s = http.server.ThreadingHTTPServer(('127.0.0.1', int(os.environ.get("PORT","8766"))), h)
    threading.Thread(target=s.serve_forever, daemon=True).start()

def main():
    kind = sys.argv[1]; names = sys.argv[2:] or [os.path.basename(p)[:-5] for p in sorted(glob.glob(CFG + '*.json'))]
    serve()
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        pg = b.new_page(viewport={'width': 1920, 'height': 1080})
        pg.goto('http://127.0.0.1:'+os.environ.get('PORT','8766')+'/fx_bw.html'); pg.wait_for_function('window.ready===true', timeout=60000)
        for n in names:
            d = json.load(open(CFG + n + '.json'))
            if d['cfg'].get('bgimg'):
                os.makedirs(GLB + '_bg', exist_ok=True); import shutil; shutil.copy(LIB + d['cfg']['bgimg'], GLB + '_bg/' + d['cfg']['bgimg'])
                d['cfg']['bgimg'] = '_bg/' + d['cfg']['bgimg']; d['cfg']['secs'] = d['secs']
                pg.evaluate('async u => { await window.loadBg(u); }', d['cfg']['bgimg'])
            pg.evaluate('c => { window.CFG = c; }', d['cfg'])
            grab = lambda t: __import__('base64').b64decode(pg.evaluate('([m,t]) => { draw(m,t); return document.getElementById("c").toDataURL("image/jpeg",0.92); }', [d['mode'], t]).split(',')[1])
            if kind == 'still':
                os.makedirs('/tmp/dfx', exist_ok=True)
                for t in (1.0, d['secs'] * 0.5, d['secs'] - 0.5):
                    open(f'/tmp/dfx/{n}_{t:.1f}.jpg', 'wb').write(grab(t))
            else:
                out = LIB + f'globe_L261216s_fx_{n}.mp4'; tmp = out + '.tmp.mp4'
                ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'image2pipe', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', '-f', 'mp4', tmp], stdin=subprocess.PIPE)
                for i in range(int(d['secs'] * FPS)): ff.stdin.write(grab(i / FPS))
                ff.stdin.close()
                if ff.wait() == 0: os.replace(tmp, out); print('ok', n)
        b.close()
main()
