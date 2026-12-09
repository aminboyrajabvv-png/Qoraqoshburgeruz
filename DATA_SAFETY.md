# Data safety (Play Console → App content → Data safety) — to'ldirish yo'riqnomasi

> Bu — ilovaning haqiqiy xatti-harakatiga asoslangan **tavsiya**. Formani yuborishdan oldin o'zingiz tekshiring: javobgarlik ilova egasida. Server tomonda boshqa SDK/analitika qo'shsangiz, yangilang.

**Umumiy savollar**
| Savol | Javob |
|---|---|
| Ilova foydalanuvchi ma'lumotlarini yig'adimi yoki ulashadimi? | Ha |
| Barcha ma'lumotlar uzatishda shifrlanadimi? | Ha (HTTPS; APK `usesCleartextTraffic=false`) |
| Foydalanuvchi ma'lumotlarini o'chirishni so'ray oladimi? | Ha — ilova ichida Profil → "Hisobni o'chirish" va veb havola (quyida) |
| Ma'lumot sotiladimi / reklama uchunmi? | Yo'q. Reklama SDK, analitika va kuzatuv SDK yo'q |

**Yig'iladigan ma'lumot turlari**
| Tur | Ma'lumot | Majburiymi | Maqsad | Uchinchi tomonga ulashiladimi |
|---|---|---|---|---|
| Personal info | Name | Ha | App functionality, Account management | Yo'q* |
| Personal info | Email address (Gmail kirish) | Faqat Gmail usulida | Account management | Yo'q |
| Personal info | Phone number | Ha | App functionality (buyurtma bo'yicha aloqa), Account management | Yo'q* |
| Personal info | Address (yetkazib berish manzili) | Faqat yetkazib berishda | App functionality | Yo'q* |
| Location | Precise location | **Ixtiyoriy** (faqat "GPS" tugmasi bosilganda; xaritada qo'lda ham belgilash mumkin) | App functionality (yetkazib berish narxi/manzili) | Yo'q* |
| Financial info | Purchase history (buyurtmalar tarixi) | Ha | App functionality | Yo'q |
| Financial info | Karta/bank ma'lumoti | **Yig'ilmaydi** (karta to'lovi ilovadan tashqarida, "kartaga o'tkazma") | — | — |
| App activity / Device IDs / Diagnostics (qurilmadan) | — | **Yig'ilmaydi** | — | — |

\* Yangi buyurtma xabari (ism, telefon, manzil, taomlar) restoran xodimlariga **Telegram bot** orqali yuboriladi. Bu ma'lumotni dasturchi nomidan qayta ishlaydigan xizmat ko'rsatuvchiga uzatish; Play qoidalariga ko'ra bunday uzatish odatda "ulashish" (sharing) hisoblanmaydi, lekin buni o'zingiz Play ko'rsatmalari bo'yicha tasdiqlang. Xarita bo'laklari (OpenStreetMap/Google) qurilmadan to'g'ridan-to'g'ri yuklanadi — ilova bu serverlarga ma'lumot yubormaydi, faqat brauzer so'rovi (IP) ko'rinadi.

**Hisob o'chirish URL (Play Console → App content → Data deletion):**
`https://<SERVER>/privacy.html#delete-uz` (sahifada qadamlar va aloqa telefoni bor).

**Maxfiylik siyosati URL:** `https://<SERVER>/privacy.html`
