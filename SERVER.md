# Server: o'rnatish, xavfsizlik, zaxira

Server — Node 24 (qo'shimcha paketlarsiz) + SQLite (`node:sqlite`). Barcha biznes qoidalar (narx, keshbek, admin huquqi, holatlar) **serverda** tekshiriladi; ilova faqat ko'rsatadi.

## 1. Talablar
* HTTPS manzilli server (APK faqat `https://` bilan ishlaydi — `usesCleartextTraffic=false`).
* **Doimiy disk** (SQLite shu yerda). Disksiz/ephemeral hosting (masalan Render bepul rejasi) ishlamaydi: har deployda buyurtmalar yo'qoladi.
* Node 24 yoki Docker.

## 2. Docker bilan (har qanday VPS)
```bash
docker build -t qoraqosh-api .
docker run -d --name qoraqosh --restart unless-stopped \
  -p 3000:3000 -v qb-data:/data \
  -e SETUP_KEY='uzun-tasodifiy-kalit' \
  -e SECRET_PEPPER='kamida-32-belgili-tasodifiy-satr' \
  -e TELEGRAM_BOT_TOKEN='...' -e TELEGRAM_CHAT_IDS='123456789' \
  qoraqosh-api
```
Oldiga Caddy/nginx qo'yib HTTPS (Let's Encrypt) yoqing, `TRUST_PROXY=1` qoldiring. Namuna: `Caddyfile` → `api.sizning-domen.uz { reverse_proxy 127.0.0.1:3000 }`.

Render (pullik, diskli) uchun: `render.yaml`.

## 3. Muhit o'zgaruvchilari
`.env.example` ga qarang. Muhimlari:

| O'zgaruvchi | Vazifasi |
|---|---|
| `SETUP_KEY` | Birinchi adminni yaratish kaliti. Admin bo'lmaguncha ilovada "Birinchi adminni yaratish" ekrani chiqadi. |
| `SECRET_PEPPER` | Parol/kod hashiga qo'shiladigan maxfiy qiymat. **Saqlab qo'ying** — yo'qolsa hamma parol yaroqsiz bo'ladi. Berilmasa `DATA_DIR` ichida avtomatik yaratiladi (disk bilan birga zaxiralang). |
| `CORS_ORIGINS` | Ruxsat etilgan manbalar. APK uchun `https://localhost`. |
| `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_IDS` | Yangi buyurtma xabari. Xato bo'lsa ham buyurtma saqlanadi (`orders.tg_status` da ko'rinadi). |
| `PII_RETENTION_DAYS` | Buyurtmalardagi shaxsiy maydonlar necha kundan keyin tozalanadi (standart 365). |

Telegram bot tokenini **faqat server muhitida** saqlang; ilovaga yoki GitHub repoga yozmang.

## 4. Birinchi admin
1. Serverni `SETUP_KEY` bilan ishga tushiring.
2. Ilovani oching → "Birinchi adminni yaratish" → Gmail, parol (8+ belgi), telefon va `SETUP_KEY` ni kiriting.
3. Admin kirganda to'g'ridan-to'g'ri admin panel ochiladi (mijoz bo'limi ko'rinmaydi). Ko'pi bilan 3 admin; qo'shish: Admin → Sozlamalar → Adminlar.

## 5. Zaxira (backup)
```bash
node server/backup.js /yo'l/zaxira-papka     # VACUUM INTO + integrity_check, oxirgi 14 nusxa saqlanadi
```
* Kuniga kamida 1 marta cron bilan ishga tushiring: `0 3 * * * cd /app && node server/backup.js`.
* Nusxani **serverdan tashqariga** ko'chiring (boshqa disk, S3, Drive). Bir diskdagi nusxa disk buzilsa yordam bermaydi.
* Tiklash: serverni to'xtating → zaxira faylni `DATA_DIR/app.db` ga nusxalang → serverni yoqing. Tiklashni oldindan sinab ko'ring.
* Admin panelidagi "⬇️ Buyurtmalarni eksport qilish (CSV)" tugmasi buyurtmalarni qo'lda nusxalash/ulashish uchun (bu serverning to'liq zaxirasi o'rnini bosmaydi).

## 6. Xavfsizlik (amalga oshirilgan)
* Parol/kod: scrypt + `SECRET_PEPPER`; ketma-ket xato urinishdan keyin vaqtincha bloklash.
* Sessiya tokenlari tasodifiy; bazada faqat hash saqlanadi; muddati bor; chiqishda/hisob o'chirilganda bekor qilinadi.
* Rollar serverda: `/api/admin/*` faqat `admin` roli uchun; mijoz boshqa mijoz buyurtmasini ko'ra olmaydi.
* Narx, jami, yetkazish haqi, keshbek, bepul hot-dog — hammasi serverda qayta hisoblanadi (mijozdan kelgan narx e'tiborga olinmaydi).
* Buyurtma takrorlanishidan himoya (idempotent kalit) va tezlik cheklovi (auth, buyurtma, global).
* CORS ruxsat ro'yxati; JSON o'lcham chegarasi; xatolar `error_log` ga yoziladi (90 kun).
* Ma'lumotni minimallashtirish: PII `PII_RETENTION_DAYS` dan keyin anonimlanadi; foydalanuvchi hisobni ilovadan o'chira oladi.

## 7. Qo'shimcha: nima **yo'q** (halol ro'yxat)
* Telefon raqami SMS orqali tasdiqlanmaydi (4 raqamli kod — foydalanuvchi o'zi o'rnatadi). SMS provayderi (Eskiz, PlayMobile) ulansa, `/api/auth/phone` oldiga OTP qadami qo'shiladi.
* "Google" kirishi — Gmail + parol; Google OAuth emas, Gmail egaligi tasdiqlanmaydi.
* FCM push yo'q: fondagi xabarlar Telegram orqali; ilova ochiq paytida admin real vaqtda (SSE) yangilanadi.
* Bitta server nusxasi (SQLite). Yuk oshsa PostgreSQL ga o'tish kerak bo'ladi.
