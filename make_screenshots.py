#!/usr/bin/env python3
"""Play Market skrinshotlari: haqiqiy server + Chromium. Natija: store/screenshots/*.png (1030x2000, nisbat < 2:1).
Ishga tushirish: python3 tools/make_screenshots.py"""
import json, os, subprocess, tempfile, time, pathlib, urllib.request, sys
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / 'store/screenshots'; OUT.mkdir(parents=True, exist_ok=True)
PORT = 8796; BASE = f'http://127.0.0.1:{PORT}'; KEY = 'shots-setup-key'

def api(method, path, body=None, token=None):
    req = urllib.request.Request(BASE + path, method=method, data=json.dumps(body).encode() if body is not None else None,
                                 headers={'content-type': 'application/json', **({'authorization': 'Bearer ' + token} if token else {})})
    with urllib.request.urlopen(req) as r: return json.loads(r.read() or b'{}')

tmp = tempfile.mkdtemp(prefix='qb-shots-')
env = dict(os.environ, PORT=str(PORT), DATA_DIR=tmp, SECRET_PEPPER='shots', SETUP_KEY=KEY, RL_AUTH_MAX='1000', RL_ORDER_MAX='1000', CORS_ORIGINS=BASE)
srv = subprocess.Popen(['node', '--no-warnings', str(ROOT / 'server/server.js')], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.STDOUT)
try:
    for _ in range(50):
        try: urllib.request.urlopen(BASE + '/api/health'); break
        except Exception: time.sleep(0.2)
    else: sys.exit('server ishga tushmadi')

    adm = api('POST', '/api/auth/bootstrap-admin', dict(name='Admin', email='admin@gmail.com', phone='+998901112233', password='AdminPass#2026', setupKey=KEY))
    menu = api('GET', '/api/menu'); pids = [p['id'] for p in menu['products']][:6]
    atok = adm['token']
    tok = []
    for i, nm in enumerate(['Ali Valiyev', 'Dilnoza Karimova', 'Sardor Aliyev']):
        r = api('POST', '/api/auth/register', dict(email=f'c{i}@gmail.com', password=f'Passw0rd#{i}x', phone=f'+99890555000{i}', name=nm)); tok.append(r['token'])
        for k in range(2 + i):
            o = api('POST', '/api/orders', dict(idemKey=f'seed{i}{k}abcdef', type='pickup', pay='cash' if k % 2 else 'card', name=nm, phone=f'+99890555000{i}', items=[dict(pid=pids[(i + k) % len(pids)], qty=1 + k % 2), dict(pid=pids[(i + k + 2) % len(pids)], qty=1)]), tok[i])
            oid = (o.get('order') or {}).get('id')
            if oid and (i + k) % 4 != 0:
                for st in ['accepted', 'preparing', 'ready', 'delivered'][: 1 + (i + k) % 4]:
                    try: api('PATCH', f'/api/admin/orders/{oid}/status', dict(status=st), atok)
                    except Exception: break

    with sync_playwright() as p:
        b = p.chromium.launch()
        def ctx(token=None):
            c = b.new_context(viewport={'width': 412, 'height': 800}, device_scale_factor=2.5, locale='uz-UZ', is_mobile=True, has_touch=True)
            if token: c.add_init_script(f"localStorage.setItem('qb_token', JSON.stringify({json.dumps(token)}))")
            return c, c.new_page()
        def shot(page, name): page.wait_for_timeout(500); page.screenshot(path=str(OUT / f'{name}.png'))

        c, pg = ctx(); pg.goto(BASE + '/'); pg.wait_for_selector('#auth.on'); pg.wait_for_selector('#splash', state='detached', timeout=6000); shot(pg, '01-kirish'); c.close()
        c, pg = ctx(tok[0]); pg.goto(BASE + '/'); pg.wait_for_selector('#view .hero', timeout=8000); pg.wait_for_selector('#splash', state='detached', timeout=6000); shot(pg, '02-menyu')
        pg.click('#view [data-act=add] >> nth=0'); pg.click('#view [data-act=add] >> nth=1'); pg.click('#nav [data-r=cart]'); pg.wait_for_selector('[data-act=toCheckout]'); shot(pg, '03-savat')
        pg.click('[data-act=toCheckout]'); pg.wait_for_selector('[data-act=dtype][data-v=pickup]'); pg.click('[data-act=dtype][data-v=pickup]'); pg.click('[data-act=toPay]'); pg.wait_for_selector('[data-act=placeOrder]'); shot(pg, '04-tolov')
        pg.click('[data-act=placeOrder]'); pg.wait_for_selector('.tl', timeout=8000); shot(pg, '05-buyurtma-holati'); c.close()
        c, pg = ctx(atok); pg.goto(BASE + '/'); pg.wait_for_selector('#admin.on', timeout=8000); pg.wait_for_selector('#splash', state='detached', timeout=6000); shot(pg, '06-admin-statistika')
        pg.click('[data-act=atab][data-t=orders]'); pg.wait_for_selector('[data-act=ostatus]', timeout=5000); shot(pg, '07-admin-buyurtmalar')
        pg.click('[data-act=atab][data-t=menu]'); shot(pg, '08-admin-menyu')
        pg.click('[data-act=atab][data-t=settings]'); shot(pg, '09-admin-sozlamalar'); c.close()
        b.close()
    print('tayyor:', sorted(f.name for f in OUT.glob('*.png')))
finally:
    srv.terminate()
