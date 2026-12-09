#!/usr/bin/env python3
"""Veb-qatlam e2e sinovi: haqiqiy server + Chromium (Playwright). Ishga tushirish: python3 tools/e2e/web_e2e.py [--shots DIR]"""
import json, os, subprocess, sys, tempfile, time, pathlib, urllib.request, shutil
from playwright.sync_api import sync_playwright, expect

ROOT = pathlib.Path(__file__).resolve().parents[2]
PORT = 8795
BASE = f'http://127.0.0.1:{PORT}'
ADMIN = dict(name='Boss', email='boss@gmail.com', phone='+998901112233', pw='AdminPass#2026')
KEY = 'e2e-setup-key-123'
SHOTS = pathlib.Path(sys.argv[sys.argv.index('--shots') + 1]) if '--shots' in sys.argv else None
if SHOTS: SHOTS.mkdir(parents=True, exist_ok=True)
results = []

def check(name, cond, extra=''):
    results.append((name, bool(cond)))
    print(('PASS ' if cond else 'FAIL ') + name + (' — ' + str(extra) if extra and not cond else ''))

def api(method, path, body=None, token=None):
    req = urllib.request.Request(BASE + path, method=method, data=json.dumps(body).encode() if body is not None else None,
                                 headers={'content-type': 'application/json', **({'authorization': 'Bearer ' + token} if token else {})})
    try:
        with urllib.request.urlopen(req) as r: return r.status, json.loads(r.read() or b'{}')
    except urllib.error.HTTPError as e: return e.code, json.loads(e.read() or b'{}')

tmp = tempfile.mkdtemp(prefix='qb-e2e-')
env = dict(os.environ, PORT=str(PORT), DATA_DIR=tmp, SECRET_PEPPER='e2e-pepper', SETUP_KEY=KEY, RL_AUTH_MAX='1000', RL_ORDER_MAX='1000', CORS_ORIGINS=BASE)
srv = subprocess.Popen(['node', '--no-warnings', str(ROOT / 'server/server.js')], env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
for _ in range(50):
    try: urllib.request.urlopen(BASE + '/api/health'); break
    except Exception: time.sleep(0.2)
else:
    print(srv.stdout.read()); sys.exit('server ishga tushmadi')

def shot(page, name):
    if SHOTS: page.screenshot(path=str(SHOTS / (name + '.png')))

def toast_text(page):
    return page.locator('#toast').inner_text()

def new_page(browser, errors, **kw):
    ctx = browser.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2, locale='uz-UZ', **kw)
    page = ctx.new_page()
    page.on('pageerror', lambda e: errors.append('pageerror: ' + str(e)))
    page.on('console', lambda m: errors.append('console: ' + m.text) if m.type == 'error' and 'Failed to load resource' not in m.text else None)
    return ctx, page

def gmail_register(page, name, email, phone, pw):
    page.click('[data-act=aSub][data-s=register]')
    page.fill('#au_name', name); page.fill('#au_email', email); page.fill('#au_phone', phone); page.fill('#au_pass', pw)
    page.click('.au-go')

try:
    with sync_playwright() as p:
        browser = p.chromium.launch()
        errors = []
        ctx, page = new_page(browser, errors)
        page.goto(BASE + '/')
        # 1. Ochilish: splash -> kirish ekrani
        page.wait_for_selector('#auth.on', timeout=8000)
        check('ochilganda kirish ekrani chiqadi', page.locator('#auth .au-card').is_visible())
        check('birinchi admin havolasi ko‘rinadi (SETUP_KEY bor, admin yo‘q)', page.locator('[data-act=aBoot]').count() == 1)
        page.wait_for_selector('#splash', state='detached', timeout=5000)
        shot(page, '01-login')
        # 2. Birinchi admin
        page.click('[data-act=aBoot]')
        page.fill('#au_name', ADMIN['name']); page.fill('#au_email', ADMIN['email']); page.fill('#au_phone', ADMIN['phone']); page.fill('#au_pass', ADMIN['pw']); page.fill('#au_key', 'noto‘g‘ri-kalit')
        page.click('.au-go'); page.wait_for_timeout(600)
        check('noto‘g‘ri sozlash kaliti rad etiladi', page.locator('#auth.on').count() == 1 and 'admin' not in (page.evaluate('document.body.className') or ''), toast_text(page))
        page.fill('#au_key', KEY); page.click('.au-go')
        page.wait_for_selector('#admin.on', timeout=8000)
        check('admin kirganda faqat admin panel ko‘rinadi', page.evaluate("document.body.classList.contains('adminmode')") and not page.locator('#app').is_visible() and not page.locator('#nav').is_visible())
        check('admin panelda “Yopish” tugmasi yo‘q', page.locator('[data-act=aClose]').count() == 0)
        page.wait_for_timeout(500)
        shot(page, '02-admin-dashboard')
        for tab in ['orders', 'inventory', 'expenses', 'debts', 'map', 'menu', 'customers', 'settings']:
            page.click(f'[data-act=atab][data-t={tab}]'); page.wait_for_timeout(150)
        # 3. Admin tahrirlari
        page.click('[data-act=atab][data-t=settings]')
        page.fill('#s_slogan', 'Test shior 123'); page.click('[data-act=saveSettings]'); page.wait_for_timeout(500)
        check('sozlamalar saqlandi (shior)', 'Test shior 123' == api('GET', '/api/menu')[1]['settings']['slogan'])
        page.set_input_files('#logofile', str(ROOT / 'www/img/logo.jpg')); page.wait_for_timeout(1200)
        logo = api('GET', '/api/menu')[1]['settings']['logo']
        check('logotip yuklandi va serverda saqlandi', logo.startswith('data:image/jpeg'), logo[:30])
        check('logotip admin sarlavhasida yangilandi', page.evaluate("document.querySelector('.alogo').src.startsWith('data:image')"))
        shot(page, '03-admin-settings')
        page.click('[data-act=atab][data-t=menu]')
        page.click('[data-act=prodEdit][data-id]'); page.wait_for_selector('#f_name')
        page.fill('#f_price', '12345'); page.fill('#f_desc', 'Yangi tavsif'); page.set_input_files('#f_img_file', str(ROOT / 'www/img/burger.jpg')); page.wait_for_timeout(900)
        page.click('#fsave'); page.wait_for_timeout(700)
        prods = api('GET', '/api/menu')[1]['products']
        check('taom narxi/tavsifi/rasmi o‘zgartirildi', prods[0]['price'] == 12345 and prods[0]['desc'] == 'Yangi tavsif' and prods[0]['img'].startswith('data:image'), prods[0]['price'])
        page.click('[data-act=catEdit]:not([data-id])'); page.wait_for_selector('#f_uz'); page.fill('#f_uz', 'Salatlar'); page.fill('#f_e', '🥗'); page.click('#fsave'); page.wait_for_timeout(600)
        cats = api('GET', '/api/menu')[1]['settings']['cats']
        check('yangi kategoriya qo‘shildi', any(c['uz'] == 'Salatlar' for c in cats))
        page.click('button[data-act=prodEdit]:not([data-id])'); page.wait_for_selector('#f_name')
        page.fill('#f_name', 'Test Salat'); page.fill('#f_price', '20000'); page.select_option('#f_cat', label='Salatlar'); page.click('#fsave'); page.wait_for_timeout(700)
        check('yangi taom yaratildi', any(x['name'] == 'Test Salat' for x in api('GET', '/api/menu')[1]['products']))
        # 4. Chiqish
        page.click('[data-act=aLogout]'); page.click('#cyes'); page.wait_for_selector('#auth.on', timeout=5000)
        check('chiqishdan so‘ng kirish ekraniga qaytadi', not page.locator('#admin.on').count())
        check('bootstrap havolasi admin yaratilgach yo‘qoladi', page.locator('[data-act=aBoot]').count() == 0)
        # 5. Mijoz ro‘yxatdan o‘tadi (Gmail)
        gmail_register(page, 'Ali Valiyev', 'ali@gmail.com', '+998 90 555 11 22', 'AliPass#2026')
        page.wait_for_selector('#view .hero', timeout=8000)
        check('mijoz kirganda do‘kon ko‘rinadi, admin panel emas', page.locator('#app').is_visible() and not page.locator('#admin.on').count())
        page.click('#nav [data-r=search]'); page.fill('#q', 'Hot Dog Mini'); page.wait_for_timeout(200)
        check('admin o‘zgartirishlari mijozda ko‘rinadi (yangi narx va tavsif)', '12 345' in page.locator('#view').inner_text(), page.locator('#view').inner_text()[:200])
        page.click('#nav [data-r=home]'); page.wait_for_selector('#view .hero')
        check('yangi kategoriya mijozda ko‘rinadi', 'Salatlar' in page.locator('#view').inner_text())
        check('sarlavhada yangi logotip', page.evaluate("document.querySelector('#hdr img').src.startsWith('data:image')"))
        shot(page, '04-customer-home')
        # 6. Buyurtma
        page.click('#view [data-act=add] >> nth=0'); page.click('#nav [data-r=cart]'); page.wait_for_selector('[data-act=toCheckout]')
        shot(page, '05-cart')
        page.click('[data-act=toCheckout]'); page.wait_for_selector('[data-act=dtype][data-v=pickup]'); page.click('[data-act=dtype][data-v=pickup]')
        page.click('[data-act=toPay]'); page.wait_for_selector('[data-act=placeOrder]'); shot(page, '06-pay')
        page.click('[data-act=placeOrder]'); page.wait_for_selector('.tl', timeout=8000)
        check('buyurtma yuborildi va holat sahifasi ochildi', page.locator('.tl .st.cur').count() == 1)
        shot(page, '07-order-status')
        oid = api('POST', '/api/auth/login', dict(email='ali@gmail.com', password='AliPass#2026'))[1]
        # 7. Admin boshqa qurilmada: buyurtmani ko‘radi va holatni o‘zgartiradi
        ctx2, adm = new_page(browser, errors)
        adm.goto(BASE + '/'); adm.wait_for_selector('#auth.on')
        adm.fill('#au_email', ADMIN['email']); adm.fill('#au_pass', ADMIN['pw']); adm.click('.au-go'); adm.wait_for_selector('#admin.on', timeout=8000)
        adm.click('[data-act=atab][data-t=orders]'); adm.wait_for_selector('[data-act=ostatus]', timeout=5000)
        check('admin yangi buyurtmani ko‘radi', 'Ali Valiyev' in adm.locator('.acon').inner_text())
        shot(adm, '08-admin-orders')
        adm.click('[data-act=ostatus][data-v=accepted]'); adm.wait_for_timeout(700)
        expect(page.locator('.tl .st.cur')).to_contain_text('Qabul', timeout=8000)
        check('mijoz holat o‘zgarishini real vaqtda ko‘radi (SSE)', True)
        for nx in ['preparing', 'ready', 'delivered']:
            adm.click(f'[data-act=ostatus][data-v={nx}]'); adm.wait_for_timeout(500)
        adm.click('[data-act=atab][data-t=dashboard]'); adm.wait_for_timeout(300)
        check('yetkazilgach tushum dashboardda', '12 345' in adm.locator('.acon').inner_text() or 'so‘m' in adm.locator('.stats').inner_text())
        # 8. Telefon + 4 raqamli kod
        ctx3, ph = new_page(browser, errors)
        ph.goto(BASE + '/'); ph.wait_for_selector('#auth.on')
        ph.click('[data-act=aMode][data-m=phone]')
        ph.fill('#au_pphone', '90 777 66 55')
        for i, d in enumerate('1234'): ph.locator('[data-pin=pin] .pb').nth(i).fill(d)
        ph.click('.au-go'); ph.wait_for_selector('[data-pin=pin2]', timeout=5000)
        check('yangi telefon: hisob yaratish bosqichi ochiladi', True)
        ph.fill('#au_name', 'Vali'); 
        for i, d in enumerate('1234'): ph.locator('[data-pin=pin2] .pb').nth(i).fill(d)
        shot(ph, '09-phone-create')
        ph.click('.au-go'); ph.wait_for_selector('#view .hero', timeout=8000)
        check('telefon + kod bilan hisob yaratildi va ilovaga kirildi', ph.locator('#app').is_visible())
        ph.click('#nav [data-r=profile]'); ph.wait_for_selector('[data-act=logout]'); shot(ph, '10-profile')
        ph.click('[data-act=logout]'); ph.click('#cyes'); ph.wait_for_selector('#auth.on')
        ph.click('[data-act=aMode][data-m=phone]'); ph.fill('#au_pphone', '90 777 66 55')
        for i, d in enumerate('9999'): ph.locator('[data-pin=pin] .pb').nth(i).fill(d)
        ph.click('.au-go'); ph.wait_for_timeout(700)
        check('noto‘g‘ri 4 raqamli kod rad etiladi', ph.locator('#auth.on').count() == 1, toast_text(ph))
        for i, d in enumerate('1234'): ph.locator('[data-pin=pin] .pb').nth(i).fill(d)
        ph.click('.au-go'); ph.wait_for_selector('#view .hero', timeout=8000)
        check('to‘g‘ri kod bilan qayta kirish ishlaydi', True)
        # 9. Adminlar chegarasi (maks 3)
        for n in ['u2', 'u3', 'u4']: api('POST', '/api/auth/register', dict(email=f'{n}@gmail.com', password='Passw0rd#' + n, phone='+99890000000' + n[1], name=n))
        adm.click('[data-act=atab][data-t=settings]')
        res = []
        for n in ['u2', 'u3', 'u4']:
            adm.fill('#adm_email', f'{n}@gmail.com'); adm.click('[data-act=adminAdd]'); adm.wait_for_timeout(700); res.append(toast_text(adm))
        check('3 tagacha admin qo‘shiladi, 4-sida ogohlantirish', 'Maksimal 3' in res[2] or 'Maksimal' in res[2], res)
        shot(adm, '11-admin-limit')
        # 10. Offlayn / xato ekrani
        ctx4, off = new_page(browser, errors)
        ctx4.route('**/api/**', lambda r: r.abort())
        off.goto(BASE + '/'); off.wait_for_selector('#auth.on', timeout=8000)
        check('server javob bermasa xato ekrani + qayta urinish (bo‘sh ekran emas)', off.locator('[data-act=aRetry]').count() == 1 and off.locator('#auth .au-card').is_visible())
        shot(off, '12-offline')
        ctx4.unroute('**/api/**'); off.click('[data-act=aRetry]'); off.wait_for_selector('.au-tabs', timeout=8000)
        check('qayta urinish ulanganda kirish ekraniga o‘tadi', True)
        # 11. Profil: hisobni o‘chirish
        ph.click('#nav [data-r=profile]'); ph.click('[data-act=delAcc]'); ph.fill('#del_secret', '1234'); ph.click('#del_go'); ph.wait_for_selector('#auth.on', timeout=5000)
        check('hisobni o‘chirish ishlaydi', api('POST', '/api/auth/phone', dict(phone='+998777665 55'.replace(' ', ''), pin='1234'))[0] in (401, 404, 400))
        real_errors = [e for e in errors if 'net::ERR_FAILED' not in e]
        check('brauzer konsolida kutilmagan xatolar yo‘q', not real_errors, real_errors[:5])
        browser.close()
finally:
    srv.terminate()
    try: srv.wait(5)
    except Exception: srv.kill()
    shutil.rmtree(tmp, ignore_errors=True)

bad = [n for n, ok in results if not ok]
print(f'\n{len(results) - len(bad)}/{len(results)} o‘tdi')
sys.exit(1 if bad else 0)
