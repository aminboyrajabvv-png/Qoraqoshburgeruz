# Google Play'ga chiqarish — qadamlar

0. **Tayyorlik:** server ishlayapti (HTTPS), birinchi admin yaratilgan, `docs/BUILD.md` bo'yicha **imzolangan AAB** yig'ilgan (`app-release.aab`). Debug APK Play'ga yuklanmaydi.
1. **Play Console akkaunti** (bir martalik to'lov, shaxsni tasdiqlash). Eslatma: yangi *shaxsiy* akkauntlar ishlab chiqarishga chiqishdan oldin **yopiq test**ni (hozirgi qoidada ≥12 test qatnashchisi, ≥14 kun uzluksiz) o'tkazishi kerak — joriy qoidani Play Console'da tekshiring. Tashkilot akkaunti uchun bu talab yo'q.
2. **Ilova yaratish:** nom `QORAQOSH BURGER`, til `uz`, ilova turi — App, bepul. Package ID: `uz.qoraqoshburger.app` (keyin o'zgartirib bo'lmaydi).
3. **Store listing:** `LISTING_UZ.md` (asosiy) va `LISTING_EN.md` (tarjima); ikonka `icon-512.png`; feature graphic `feature-graphic-1024x500.png`; telefon skrinshotlari `screenshots/` (kamida 2; mijoz ekranlari 01–05 asosiy, admin ekranlari 06–09 ixtiyoriy).
4. **App content:** Privacy policy URL; **Data safety** (`DATA_SAFETY.md`); Ads — yo'q; Target audience — 18+ (yoki 13+; bolalarga mo'ljallanmagan); Content rating (IARC): taom buyurtma ilovasi, zo'ravonlik/qimor/18+ kontent yo'q; Account deletion URL; Location permission savoli (`PERMISSIONS.md`); Government/Financial features — yo'q (pul ilova ichida o'tkazilmaydi).
5. **Release:** Testing → Internal testing'da AAB'ni yuklab, o'zingiz telefonda sinang (kirish, buyurtma, admin, orqaga tugma, ulashish). Keyin Closed → Production. **Play App Signing**ni yoqing (tavsiya).
6. **Har yangi versiya:** `QB_VERSION_CODE` ni oshiring (GitHub Actions'da avtomatik run raqami).

## Chiqarishdan oldin qurilmada sinash ro'yxati (hali sinalmagan)
- [ ] Ilova ochilishi: splash → kirish ekrani, oq/bo'sh ekran yo'q
- [ ] Telefon + 4 raqam bilan ro'yxatdan o'tish va qayta kirish
- [ ] Gmail + parol bilan kirish
- [ ] Admin kirsa avtomatik admin panel; mijoz bo'limi ko'rinmaydi
- [ ] Buyurtma berish, admin holatni o'zgartirishi, mijozda yangilanishi, Telegram xabari
- [ ] Android "orqaga" tugmasi (modal → orqaga → bosh sahifa → "yana bir marta bosing")
- [ ] Ulashish (taklif kodi), Maxfiylik siyosatini tashqi brauzerda ochish
- [ ] Xaritada GPS ruxsati (ruxsat berilsa/rad etilsa)
- [ ] Internet o'chirilganda xato ekrani + "Qayta urinish"
- [ ] Admin: rasm/logotip yuklash (fayl tanlash oynasi)
- [ ] Status bar/navigation bar: oq belgilar, qora fon, kesilgan joy yo'q (turli Android versiyalarda)
