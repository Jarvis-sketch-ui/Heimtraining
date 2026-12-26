# Logo-Entwürfe: jedes Zeichen als Pfade in 1024 x 1024, rechte Hälfte wird gespiegelt
import sys
from playwright.sync_api import sync_playwright
def spiegel(d): return f'<path d="{d}"/><path d="{d}" transform="matrix(-1 0 0 1 1024 0)"/>'
A=spiegel('M511 384C534 384 545 366 549 338C552 312 562 290 584 278C604 296 611 330 610 372C700 384 836 452 916 640C846 582 742 574 664 622C606 658 566 706 546 762C532 800 524 850 516 924L511 924Z')
B='<path d="M150 668C196 500 300 372 424 330C452 402 476 446 512 446C548 446 572 402 600 330C724 372 828 500 874 668" fill="none" stroke-width="92" stroke-linecap="round" stroke-linejoin="round"/><path d="M512 560V812" fill="none" stroke-width="60" stroke-linecap="round"/>'
C=''.join(f'<g opacity="{o}"><path d="M{150+i*66} {640+i*34}C{200+i*62} {486+i*38} {306+i*40} {378+i*46} {512} {378+i*92}C{718-i*40} {378+i*46} {824-i*62} {486+i*38} {874-i*66} {640+i*34}" fill="none" stroke-width="58" stroke-linecap="round"/></g>' for i,o in enumerate([1,.72,.46]))+'<path d="M452 312C446 286 452 262 470 244M572 312C578 286 572 262 554 244" fill="none" stroke-width="44" stroke-linecap="round"/>'
D='<circle cx="512" cy="312" r="72"/>'+spiegel('M511 440C640 440 780 398 902 286C880 470 760 604 604 660C566 676 552 712 542 770C534 822 524 876 516 916L511 916Z')
L=[('1',A,'#031d2b','#0c6f8e','#f4fbff'),('2',B,'#12083a','#4a2bd6','#ffffff'),('3',C,'#2b0a05','#c9401f','#fff6ee'),('4',D,'#02231c','#0f8f6c','#f3fff9')]
def icon(z,a,b,f,px): return f'<svg width="{px}" height="{px}" viewBox="0 0 1024 1024"><defs><linearGradient id="g{a[1:]}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{b}"/><stop offset="1" stop-color="{a}"/></linearGradient></defs><rect width="1024" height="1024" rx="232" fill="url(#g{a[1:]})"/><g fill="{f}" stroke="none"><g stroke="{f}" stroke-width="0">{z}</g></g></svg>'
def seite(L,gross=300,klein=60):
    return '<body style="margin:0;background:#dfe3e8;font:600 20px/1.3 sans-serif;color:#111;width:fit-content"><div style="display:flex;gap:26px;padding:26px">'+''.join(f'<div style="text-align:center">{icon(z,a,b,f,gross)}<div style="margin:10px 0">{n}</div><div style="display:flex;gap:14px;justify-content:center;align-items:center">{icon(z,a,b,f,klein)}{icon(z,a,b,f,29)}</div></div>' for n,z,a,b,f in L)+'</div></body>'
if __name__=='__main__':
    with sync_playwright() as p:
        b=p.chromium.launch(); g=b.new_page(device_scale_factor=int(sys.argv[2]) if len(sys.argv)>2 else 1); g.set_content(seite(L)); g.locator('body').screenshot(path=sys.argv[1]); b.close()
