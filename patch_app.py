#!/usr/bin/env python3
"""Eski bitta-fayl Mini App kodidan (tools/old-app.js) yangi server bilan ishlaydigan www/app.js ni yig'adi."""
import re, sys, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
OLD = (ROOT / 'tools/old-app.js').read_text(encoding='utf-8').split('\n')
PARTS = ROOT / 'tools/parts'

def L(a, b=None):
    b = a if b is None else b
    return '\n'.join(OLD[a - 1:b]) + '\n'

def expect(n, prefix):
    assert OLD[n - 1].startswith(prefix), f'line {n}: expected {prefix!r}, got {OLD[n-1][:60]!r}'

def rep(text, old, new, count=1):
    c = text.count(old)
    assert c == count, f'expected {count}x, found {c}x: {old[:70]!r}'
    return text.replace(old, new)

def part(n):
    return (PARTS / n).read_text(encoding='utf-8')

# --- chegara tekshiruvlari (eski fayl o'zgarmaganini tasdiqlaydi) ---
for n, pre in [(2, 'const tg'), (6, 'const $'), (10, 'const sum'), (13, 'const YT_URL'), (16, 'const BURGER_IMG'), (18, '/* ---------- Menyu'), (54, '/* ---------- Tillar'),
               (59, '};'), (60, 'const t = '), (62, '/* ---------- Holat'), (90, 'const TAB'), (92, 'let UI'), (94, 'function audit'), (95, 'const pad2'), (99, 'const showToast'),
               (100, 'function openExternalUrl'), (105, 'function copyText'), (111, 'const mapsLink'), (112, 'const baseUrl'), (115, '/* ---------- Mahsulot'), (144, 'const freeAvail'),
               (146, '/* ---------- Ikonkalar'), (150, '/* ---------- Ko'), (171, 'const stColor'), (172, 'const V = '), (303, '};'), (305, '/* ---------- Render'), (349, 'try { if (tg'),
               (351, '/* ---------- Modal'), (363, 'function compressImg'), (368, 'function formModal'), (388, '/* ---------- Kirish'), (441, '/* ---------- Xarita'), (483, '}'),
               (485, '/* ---------- Bulut'), (606, '/* ---------- Buyurtma'), (607, 'function checkCart'), (613, 'function checkDetails'), (647, '/* ---------- Admin'),
               (787, '/* ---------- Harakatlar'), (788, 'const ACT'), (870, "document.addEventListener('click'"), (883, "document.addEventListener('change'"), (890, '/* ---------- Boshlash')]:
    expect(n, pre)

out = []
out.append('/* ===================== QORAQOSH BURGER — Android ilova (avtomatik yig‘ilgan: tools/patch_app.py) ===================== */\n')
out.append("'use strict';\n")
out.append(L(6, 10) + L(13, 14) + L(16) + '\n')
out.append(L(54, 59) + '\n')
out.append(part('texts.js') + '\n')
out.append(part('state.js') + '\n')
out.append(part('cats.js') + '\n')
out.append(L(90, 91))
out.append(rep(L(92), "admin: false, tab: 'dashboard' }", "admin: false, tab: 'dashboard', busy: false, aof: 'active' }") + '\n')
out.append(L(95, 99) + L(105, 111))
out.append("const baseUrl = () => CFG.SHARE_URL || (API_BASE ? API_BASE + '/' : (location.protocol.indexOf('http') === 0 ? location.origin + '/' : ''));\nconst inviteLink = () => baseUrl() + '?r=' + U.refCode;\n\n")
out.append(part('util.js') + '\n')
cart = L(115, 144)
cart = rep(cart, "const freeAvail = () => Math.floor(U.friendIds.length / 10) - U.freeClaimed - sum(U.cart.filter(c => c.free), c => c.qty);",
           "const freeAvail = () => (U.freeAvailable || 0) - sum(U.cart.filter(c => c.free), c => c.qty);")
out.append(cart + '\n')
out.append(L(146, 148) + '\n')

views = L(150, 303)
views = rep(views, "function heroHTML() {", "const p2tx = () => t('p2t').replace(/^[\\d.,]+%/, (+S.settings.cashbackPct || 0) + '%');\nconst p1tx = () => t('p1t').replace(/^\\d+/, String(+S.settings.refTarget || 10));\nfunction heroHTML() {")
views = rep(views, "${em(t('p2t'))}", "${em(p2tx())}")
views = rep(views, "${em2(t('p1t'))}", "${em2(p1tx())}")
views = rep(views, '<input data-bind="name" value="${esc(U.name)}">', '<input data-bind="draft.name" autocomplete="name" value="${esc(d.name !== undefined ? d.name : U.name)}">')
views = rep(views, '<input data-bind="phone" inputmode="tel" placeholder="+998" value="${esc(U.phone)}">', '<input data-bind="draft.phone" inputmode="tel" autocomplete="tel" placeholder="+998" value="${esc(d.phone !== undefined ? d.phone : U.phone)}">')
views = rep(views, '<div class="card row sp"><span class="mut">${t(\'order_no\')}</span><b>#${esc(UI.nextId.slice(-6))}</b></div>\n    ', '')
views = rep(views, "const steps = o.deliveryType === 'pickup' ? ['accepted', 'preparing', 'delivered'] : ['accepted', 'preparing', 'courier', 'delivered'];", "const steps = NEXT[o.deliveryType] || NEXT.delivery;")
views = rep(views, "[{ s: 'accepted', t: o.createdAt }]", "[{ s: 'new', t: o.createdAt }]")
views = rep(views, "<b>${t('st_' + s)}</b>", "<b>${stLabel(o, s)}</b>")
views = rep(views, "${t('st_' + o.status)}", "${stLabel(o, o.status)}", 2)
views = rep(views, "const all = S.orders.filter(o => U.sessionOrderIds.includes(o.id)).sort((a, b) => b.createdAt - a.createdAt);", "const all = S.orders.slice().sort((a, b) => b.createdAt - a.createdAt);")
views = rep(views, "active: o => ['accepted', 'preparing', 'courier'].includes(o.status)", "active: o => ACTIVE_ST.includes(o.status)")
NEW_PROFILE = r'''  profile() {
    const tgt = +S.settings.refTarget || 10, fr = U.friendCount || 0, prog = Math.round((fr % tgt) / tgt * 100);
    const langName = { uz: 'O‘zbekcha', ru: 'Русский', en: 'English' }[U.lang];
    return `${sub(t('n_profile'), '', true)}<div class="pad">
    <div class="card row"><div class="avatar">${esc((U.name || '?').trim().charAt(0).toUpperCase() || '?')}</div><div style="flex:1;min-width:0"><b style="font-size:17px">${esc(U.name || t('guest'))}</b><div class="mut" style="overflow:hidden;text-overflow:ellipsis">${esc(U.email || U.phone)}</div>${U.email && U.phone ? `<div class="mut">${esc(U.phone)}</div>` : ''}</div></div>
    <div class="card row sp" style="border-color:rgba(255,208,0,.35)"><span class="mut">${t('bonusBal')}</span><b class="price" style="font-size:15px">${fmt(U.bonusBalance)}</b></div>
    <div class="menu">
      <button class="mi" data-act="go" data-r="lang"><span class="ic">🌐</span><span class="lb">${t('lang')}</span><span class="vl">${langName}</span><span class="ch">›</span></button>
      <button class="mi" data-act="go" data-r="favs"><span class="ic">❤️</span><span class="lb">${t('fav2')}</span><span class="vl">${U.favs.length}</span><span class="ch">›</span></button>
      <button class="mi" data-act="go" data-r="orders"><span class="ic">🧾</span><span class="lb">${t('order_hist')}</span><span class="ch">›</span></button>
      <button class="mi" data-act="go" data-r="notifs"><span class="ic">🔔</span><span class="lb">${t('notif')}</span><span class="vl">${U.notifs.filter(n => !n.read).length || ''}</span><span class="ch">›</span></button>
    </div>
    <div class="card"><div class="mut">${t('myCode')}</div><div class="cardbox"><b>${esc(U.refCode)}</b><button class="btn sm" data-act="copyLink">${t('copy')}</button></div>
    <div class="row sp"><span>${t('friends')}</span><b>${fr}</b></div><div class="bar"><i style="width:${prog}%"></i></div><div class="mut">${fr % tgt}/${tgt} → 🌭 ${esc((p1tx().split('=')[1] || '').trim())}</div>
    <div style="height:10px"></div><button class="btn gold" data-act="share">${t('invite')}</button></div>
    ${U.referred || U.hasOrdered ? '' : `<div class="card"><label class="fl" style="margin:0"><span>${t('enterCode')}</span><div class="row"><input id="manual-ref-input" maxlength="4" style="text-transform:uppercase" value="${esc(U.pendingRef)}"><button class="btn sm gold" data-act="applyRef">${t('apply')}</button></div></label></div>`}
    <div class="card"><div class="mut">📞 ${esc(S.settings.phone1)}${S.settings.phone2 ? ' · ' + esc(S.settings.phone2) : ''}<br>🕒 ${esc(S.settings.hours)}<br>📍 ${esc(S.settings.address)}</div></div>
    <div class="menu">
      <button class="mi" data-act="privacy"><span class="ic">🔒</span><span class="lb">${t('privacy')}</span><span class="ch">›</span></button>
      <button class="mi dng" data-act="delAcc"><span class="ic">🗑</span><span class="lb">${t('del_acc')}</span></button>
      <button class="mi dng" data-act="logout"><span class="ic">🚪</span><span class="lb">${t('logout')}</span></button>
    </div></div>`;
  },
'''
m = re.search(r"  profile\(\) \{\n.*?\n  \},\n(?=  lang\(\) \{)", views, re.S)
assert m, 'profile() topilmadi'
views = views[:m.start()] + NEW_PROFILE + views[m.end():]
assert 'TGU' not in views
out.append(views + '\n')

render = L(305, 348)
render = rep(render, "<img src=\"${LOGO_IMG}\" alt=\"\">", "<img src=\"${esc(logoSrc())}\" alt=\"\">")
render = rep(render, "${!U.loggedIn ? '<button class=\"ib gold\" data-act=\"login\" aria-label=\"Kirish\">🔑</button>' : ''}", "")
render = rep(render, "<button class=\"ib gold\" data-act=\"admin\" aria-label=\"Admin\">🛡</button>", "")
render = rep(render, "updateChrome(); afterRender(); syncBack();", "updateChrome(); afterRender();")
render, n = re.subn(r"function syncBack\(\) \{\n.*?\n\}\n", "", render, flags=re.S)
assert n == 1, 'syncBack topilmadi'
assert 'tg' not in re.sub(r'[A-Za-z_]tg|tg[A-Za-z_]', '', render.replace('tgt','')), 'render ichida tg qoldi'
out.append(render + '\n')

modal = L(351, 387)
NEW_COMPRESS = '''function compressImg(file, cb, dim) {
  const r = new FileReader();
  r.onload = () => { const im = new Image(); im.onload = () => { const sc = Math.min(1, (dim || 340) / Math.max(im.width, im.height)); const c = document.createElement('canvas'); c.width = Math.max(1, Math.round(im.width * sc)); c.height = Math.max(1, Math.round(im.height * sc)); const x = c.getContext('2d'); x.fillStyle = '#000'; x.fillRect(0, 0, c.width, c.height); x.drawImage(im, 0, 0, c.width, c.height); cb(c.toDataURL('image/jpeg', 0.72)); }; im.onerror = () => toast('Rasm o‘qilmadi'); im.src = r.result; };
  r.onerror = () => toast('Rasm o‘qilmadi');
  r.readAsDataURL(file);
}
'''
m = re.search(r"function compressImg\(file, cb\) \{\n.*?\n\}\n", modal, re.S)
assert m
modal = modal[:m.start()] + NEW_COMPRESS + modal[m.end():]
modal = rep(modal, '<button class="btn" data-act="closeSheet">Yo‘q</button><button class="btn gold" id="cyes">Ha</button>', '<button class="btn" data-act="closeSheet">${t(\'no\')}</button><button class="btn gold" id="cyes">${t(\'yes\')}</button>')
out.append(modal + '\n')

mp = L(441, 483)
mp = rep(mp, "    clearTimeout(setPin.h);\n", "")
mp, n = re.subn(r"    setPin\.h = setTimeout\(\(\) => pushCloudEvent\(.*?\n", "", mp)
assert n == 1, 'setPin.h topilmadi'
out.append(mp + '\n')

out.append(part('auth.js') + '\n')
out.append(part('data.js') + '\n')
out.append(L(606, 612) + '\n')
out.append(part('order.js') + '\n')
out.append(part('admin.js') + '\n')

act = L(788, 869)
i = act.index('  /* admin */')
head = act[:i].rstrip()
assert head.endswith(','), head[-40:]
act = head[:-1] + '\n};\n'
act = rep(act, "toCheckout: () => { if (!checkCart()) return; if (!U.loggedIn) return openLoginSheet(() => go('checkout')); go('checkout'); },", "toCheckout: () => { if (!checkCart()) return; go('checkout'); },")
act = rep(act, "  login: () => openLoginSheet(),\n", "")
SHARE_LINE = "  share: () => shareText(t('inviteText') + '\\n' + t('myCode') + ': ' + U.refCode, baseUrl() ? inviteLink() : undefined, S.settings.brand),\n"
act, n = re.subn(r"  share: \(\) => \{.*?\n", lambda m: SHARE_LINE, act)
assert n == 1
act, n = re.subn(r"  applyRef: \(\) => \{.*?\n", "  applyRef: async () => { const v = (($('#manual-ref-input') || {}).value || '').trim().toUpperCase(); if (!/^[A-Z]{4}$/.test(v) || v === U.refCode || U.hasOrdered) return toast(t('refBad')); try { const r = await api('POST', '/api/me/apply-ref', { code: v }); applyProfile(r.user); LS.del('qb_pref'); U.pendingRef = ''; toast(t('refOk')); render(); } catch (e) { toast(e.message || t('refBad')); } },\n", act)
assert n == 1
act, n = re.subn(r"  lang: d => \{.*?\n", "  lang: d => { U.lang = d.v; LS.set('qb_lang', d.v); saveU(); render(); api('PATCH', '/api/me', { lang: d.v }).catch(() => {}); },\n", act)
assert n == 1
act, n = re.subn(r"  logout: \(\) => \{.*?\n", "  logout: () => confirmModal(t('logout_q'), () => doLogout()),\n", act)
assert n == 1
out.append('/* ---------- Harakatlar ---------- */\n' + act + '\n')
out.append(part('auth_actions.js') + '\n')
out.append(part('admin_actions.js') + '\n')
out.append(L(870, 882) + '\n')
out.append(part('boot.js'))

js = ''.join(out)
(ROOT / 'www/app.js').write_text(js, encoding='utf-8')
css = (ROOT / 'tools/old-style.css').read_text(encoding='utf-8') + (PARTS / 'extra.css').read_text(encoding='utf-8')
(ROOT / 'www/style.css').write_text(css, encoding='utf-8')
print('app.js', len(js.split('\n')), 'qator;', len(js), 'bayt')
