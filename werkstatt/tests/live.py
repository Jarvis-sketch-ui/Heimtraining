from pfad import sync_playwright
import os
px=os.environ.get('HTTPS_PROXY') or os.environ.get('https_proxy')
with sync_playwright() as p:
    b=p.chromium.launch(args=["--use-angle=swiftshader","--enable-unsafe-swiftshader"],proxy={"server":px} if px else None); c=b.new_context(viewport={"width":390,"height":844},ignore_https_errors=False); pg=c.new_page(); E=[]; pg.on("pageerror",lambda x:E.append(str(x)[:200])); pg.on("requestfailed",lambda r:E.append('Netz: '+r.url[:90]))
    pg.goto("https://jarvis-sketch-ui.github.io/Heimtraining/",timeout=60000); pg.wait_for_timeout(6000); print('Titel',pg.title(),'| FB geladen',pg.evaluate("typeof firebase"),'| Text',pg.evaluate("document.body.innerText.slice(0,160)").replace('\n',' / ')); pg.screenshot(path='live.png'); print(E[:6]); b.close()
