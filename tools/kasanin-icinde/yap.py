import sys,json,subprocess,os
from playwright.sync_api import sync_playwright
W=json.load(open('words.json'))
def page(p):
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--allow-file-access-from-files']);pg=b.new_page(viewport=dict(width=1080,height=1920))
    pg.on('pageerror',lambda e:print('HATA',e));pg.goto('file:///home/claude/w/s4.html');pg.evaluate("w=>{W=w[0];W0=w[1]}",[json.load(open("words2.json")),W])
    pg.evaluate("Promise.all(['800 50px B','700 50px Poppins'].map(f=>document.fonts.load(f,'Aığş')))");return pg
def main():
  with sync_playwright() as p:
    pg=page(p)
    if sys.argv[1]=='kare':
        for t in sys.argv[2:]:
            pg.evaluate('kapak()' if t=='kapak' else f'draw({t})');pg.screenshot(path=f'k_{t}.jpg',type='jpeg',quality=90)
    else:
        a,b,o=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
        ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','image2pipe','-c:v','mjpeg','-r','30','-i','-','-c:v','libx264','-preset','veryfast','-crf','18','-threads','1','-pix_fmt','yuv420p','-r','30','tmp_'+o],stdin=subprocess.PIPE)
        for i in range(a,b): pg.evaluate(f'draw({i/30})');ff.stdin.write(pg.screenshot(type='jpeg',quality=92))
        ff.stdin.close();assert ff.wait()==0;os.rename('tmp_'+o,o)
main()
