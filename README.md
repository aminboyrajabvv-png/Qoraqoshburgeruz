# QORAQOSH BURGER — Android ilova + server

Telegram Mini App'dan (`src/original.html`) Capacitor orqali yasalgan Android ilova (`uz.qoraqoshburger.app`), qora-oltin dizayni saqlangan. Ilova ichki sahifalari `www/`, Android loyiha `android/`, server `server/` (Node 24 + SQLite).

| Papka / fayl | Nima |
|---|---|
| `www/` | Ilova (HTML/JS/CSS). `app.js` va `style.css` — `python3 tools/patch_app.py` natijasi (manba: `tools/old-app.js`, `tools/parts/*`) |
| `server/` | API: kirish, menyu, buyurtma, admin, Telegram xabar, zaxira (`backup.js`), testlar |
| `android/` | Capacitor Android loyihasi (ikonka, splash, manifest, imzolash sozlamasi) |
| `docs/BUILD.md` | APK/AAB yig'ish (GitHub Actions yoki Android Studio) |
| `docs/SERVER.md` | Serverni joylash, muhit o'zgaruvchilari, zaxira, xavfsizlik, cheklovlar |
| `store/` | Google Play materiallari: tavsif (uz/en), data safety, ruxsatlar, skrinshotlar, grafikalar |
| `tools/` | Yig'ish, ikonka/skrinshot generatorlari, e2e test (`tools/e2e/web_e2e.py`) |

## Tez boshlash
```bash
npm ci
npm run test:server                 # server testlari
python3 tools/e2e/web_e2e.py        # brauzer e2e (Playwright + Chromium kerak)
SETUP_KEY=abc123 SECRET_PEPPER=$(openssl rand -hex 24) npm run start:server   # http://localhost:3000
```
APK uchun `docs/BUILD.md` ni o'qing — avval serverni HTTPS manzilga joylash kerak.
