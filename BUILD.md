# APK / AAB yig'ish

> Bu loyiha tayyorlangan muhitda Android SDK va Google Maven'ga kirish yo'q edi, shuning uchun **APK shu yerda yig'ilmagan**. Quyidagi ikki yo'ldan biri bilan yig'iladi. Veb qatlam (ilova ichki sahifalari) va server alohida sinalgan; native qismi (orqaga tugma, ulashish, brauzer ochish) qurilmada sinab ko'rilmagan.

## 0. Oldindan
1. Serverni joylang (`docs/SERVER.md`) va HTTPS manzilini oling, masalan `https://api.qoraqosh.uz`.
2. Birinchi adminni yarating.

## A. GitHub Actions (eng oson, o'rnatish shart emas)
1. Loyihani GitHub'ga yuklang (private repo).
2. **Settings → Secrets and variables → Actions → Variables**: `API_BASE` = server manzili (majburiy), `SHARE_URL` (ixtiyoriy).
3. **Actions → Android APK / AAB → Run workflow**. Tugagach **Artifacts** ichidan `qoraqosh-burger-debug-apk` ni yuklab oling va telefonga o'rnating (Noma'lum manbalardan o'rnatishga ruxsat bering).
4. Play Market uchun imzolangan AAB kerak bo'lsa, quyidagi 3-bo'limdagi kalitni yarating va **Secrets** ga qo'shing:
   `QB_KEYSTORE_BASE64`, `QB_KEYSTORE_PASSWORD`, `QB_KEY_ALIAS`, `QB_KEY_PASSWORD`. Shundan so'ng workflow `release.apk` va `release.aab` ham chiqaradi.

## B. Android Studio / buyruq qatori (Node 24, JDK 21, Android SDK)
```bash
npm ci
python3 tools/patch_app.py                      # www/app.js, www/style.css ni qayta yig'adi
# www/config.js ichida API_BASE ni o'zingizning server manzilingizga o'zgartiring
npx cap sync android
cd android
./gradlew assembleDebug                         # android/app/build/outputs/apk/debug/app-debug.apk
./gradlew bundleRelease -PQB_VERSION_CODE=2 -PQB_VERSION_NAME=1.0.1   # imzo sozlangan bo'lsa
```
Android Studio'da: `npx cap open android` → Build → Build Bundle(s)/APK(s).

## 3. Imzo kaliti (bir marta)
```bash
keytool -genkeypair -v -storetype JKS -keystore qoraqosh-release.jks \
  -alias qoraqosh -keyalg RSA -keysize 2048 -validity 10000
base64 -w0 qoraqosh-release.jks > keystore.b64     # GitHub secret QB_KEYSTORE_BASE64 uchun
```
Lokal yig'ish uchun `android/keystore.properties`:
```
storeFile=../qoraqosh-release.jks
storePassword=...
keyAlias=qoraqosh
keyPassword=...
```
**Kalit faylini va parollarni yo'qotmang va repoga qo'shmang** (`.gitignore` da bor). Play App Signing yoqilsa, bu "upload key" bo'ladi — yo'qolsa Google orqali tiklash mumkin.

## 4. Versiya
`versionCode` har yangi Play yuklashda oshishi shart. Actions'da bo'sh qoldirilsa run raqami olinadi; qo'lda: `-PQB_VERSION_CODE=N -PQB_VERSION_NAME=x.y.z`.

## 5. Ikonka/splash o'zgartirish
`www/img/logo.jpg` ni almashtiring → `python3 tools/make_assets.py` → `npx cap sync android`. (Logo doira markazi `tools/make_assets.py` boshida `CX, CY, R` bilan berilgan.)

## 6. Ishlamasa
* `The Capacitor CLI requires NodeJS >=24` → Node 24 o'rnating.
* Ilova "Serverga ulanib bo'lmadi" desa → `www/config.js` dagi `API_BASE`, serverning HTTPS sertifikati va `CORS_ORIGINS` (`https://localhost`) ni tekshiring.
* Ekran oq/bo'sh → `adb logcat | grep -i chromium` yoki Chrome `chrome://inspect` orqali konsolni ko'ring.
