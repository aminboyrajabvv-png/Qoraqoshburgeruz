# Ruxsatlar (permissions) tekshiruvi

| Ruxsat | Nima uchun | Qachon so'raladi | Play deklaratsiyasi |
|---|---|---|---|
| `INTERNET` | Server bilan aloqa | O'rnatishda (oddiy ruxsat) | Kerak emas |
| `ACCESS_COARSE_LOCATION`, `ACCESS_FINE_LOCATION` | Yetkazib berish manzilini xaritada avtomatik topish | Faqat xaritada "GPS" tugmasi bosilganda (runtime); rad etilsa — xaritada qo'lda belgilash | Faqat **foreground** joylashuv. Background location **yo'q**. Play'da "Location permissions" savoliga: "Yetkazib berish manzilini aniqlash — ixtiyoriy funksiya" deb javob bering |
| `android.hardware.location.gps` | `required=false` — GPS'siz qurilmalarda ham o'rnatiladi | — | — |

**Ishlatilmaydi:** kamera, kontaktlar, SMS, mikrofon, xotira, telefon holati, fon joylashuvi, bildirishnomalar (`POST_NOTIFICATIONS` yo'q), reklama ID.
Admin rasm yuklashda tizimning fayl tanlash oynasi ishlatiladi (qo'shimcha ruxsat kerak emas) — qurilmada sinab ko'rilmagan.

**Boshqa xavfsizlik sozlamalari:** `allowBackup=false`, `usesCleartextTraffic=false`, faqat portret rejim, `minSdk 26`, `targetSdk 37` (Capacitor 9 andozasi; Play'ning joriy minimal talabidan yuqori bo'lishi kerak — Play Console ogohlantirishini tekshiring).
