# Deploy

> Boshqa odam shu fayl bo'yicha loyihani noldan ishga tushira olishi kerak. Render haqidagi faktlar 2026-12-24 da rasmiy hujjatdan tekshirildi.

- **Jonli havola:** https://manba-ai.onrender.com
- **Hosting:** Render, bepul reja: 512 MB xotira, 15 daqiqa so'rovsiz qolsa uxlaydi, uyg'onishi taxminan 1 daqiqa
- **Python:** `.python-version` faylidan olinadi (3.13)

## 1. Servis ochish
Render'da **New → Web Service**, keyin `manba_AI` reposini tanlang.

| Maydon | Qiymat |
|---|---|
| Name | `manba-ai` (band bo'lsa, boshqa nom) |
| Region | Frankfurt (keyin o'zgartirib bo'lmaydi) |
| Branch | `main` |
| Language | Python 3 |
| Build Command | `pip install -r requirements.txt` |
| Start Command | `uvicorn app.main:app --host 0.0.0.0 --port $PORT --no-proxy-headers` |
| Compute plan | Free |
| Health Check Path (Advanced) | `/health` |

**`--no-proxy-headers` ni olib tashlamang.** Usiz uvicorn Render'da foydalanuvchi o'zi yozgan `X-Forwarded-For` manziliga ishonadi va so'rovlar cheklovini aylanib o'tish mumkin bo'ladi.

**Repo ro'yxatda ko'rinmasa:** u tashkilot hisobida turibdi va ruxsat kerak bo'lishi mumkin. "Public Git Repository" bo'limiga repo havolasini yozish mumkin, lekin unda avtomatik deploy ishlamaydi: har safar **Manual Deploy** bosiladi.

## 2. Environment o'zgaruvchilari
Qiymatlarni faqat Render sahifasiga yozing. Repoga, chatga yoki skrinshotga tushmasin.

| Nomi | Nima yoziladi |
|---|---|
| `GEMINI_API_KEY` | Google AI Studio kaliti |
| `ACCESS_CODE` | Kirish kodi: kamida 12 ta lotin harfi, raqam yoki belgi, yaxshisi tasodifiy 16 ta. Bo'sh yoki qisqa bo'lsa, server ataylab ishga tushmaydi |
| `CLIENT_IP_HEADER` | `CF-Connecting-IP` (4-bo'limdagi sinovdan o'tishi kerak) |
| `DAILY_BUDGET_USD` | Ixtiyoriy, bo'sh bo'lsa 0.30 |
| `UPLOADS` | Yozilmasa, saytda faqat ikkita namuna fayl yuklanadi. `free` bepul rejada o'z faylini yuklashni ochadi: odam avval Google matndan foydalanishi mumkinligi haqidagi ogohlantirishga rozi bo'ladi. `off` yuklashni butunlay o'chiradi. `paid` istalgan faylga ruxsat beradi, **faqat pullik Gemini rejasi yoqilgandan keyin** |
| `DATABASE_URL` | Neon bazasining manzili (7-bo'lim). Ichida parol bor. Yozilmasa, yuklangan hujjatlar xotirada turadi va server qayta ishga tushsa yo'qoladi |
| `PUBLIC_ACCESS` | Hozir yozilmaydi. `true` saytni kodsiz hammaga ochadi, faqat pullik Gemini rejasida |

## 3. Faqat testlar o'tganda deploy
Servis **Settings → Auto-Deploy → After CI Checks Pass**. Shunda GitHub'dagi testlar yiqilsa, yangi versiya chiqmaydi.

Bu sozlama ko'rinmasa, servis repo havolasi orqali ochilgan bo'lishi mumkin: Render bunday servisni [faqat qo'lda deploy qiladi](https://render.com/docs/deploys) (2026-12-24 da tekshirildi). Hozirgi sayt o'zi yangilanmaydi, shuning uchun har push'dan keyin GitHub'da testlar o'tganini ko'ring, **Manual Deploy → Deploy latest commit** ni bosing va `/health` dagi versiyani tekshiring.

## 4. Har deploydan keyin tekshirish
1. `https://<manzil>/health` `VERSION` faylidagi raqamni qaytaradi.
2. Noto'g'ri kirish kodi o'tmaydi, to'g'ri kod bilan savolga manbali javob keladi.
3. Sayt telefonda ochiladi.
4. Birinchi deployda: har safar boshqa soxta IP yozilgan 11 ta so'rovning oxirgisi `429` bilan rad etiladi. O'tib ketsa, `CLIENT_IP_HEADER` noto'g'ri: uni bo'shating, shunda cheklov hammaga umumiy bo'ladi.

Tez tekshiruv: `https://<manzil>/api/collection` da `"code_required":true` bo'lishi kerak. `false` bo'lsa, `ACCESS_CODE` yetib bormagan yoki eski commit ishlab turibdi.
2026-12-24 dagi sinov: noto'g'ri kod `401`, har safar yangi soxta `X-Forwarded-For` bilan ham 10 tadan keyin `429`. Cloudflare soxta `CF-Connecting-IP` yozilgan so'rovni o'zi `403` bilan rad etadi, shuning uchun shu header tanlandi.

## 5. Orqaga qaytarish (rollback)
1. Render'da **Deploys** ro'yxatidan oxirgi yaxshi deployni topib, **Rollback** bosing.
2. Bepul rejada build 7 kun saqlanadi. Undan eskisi uchun: `git revert <commit>`, keyin push.
3. Rollback avtomatik deployni o'chiradi. Xato tuzatilgach, 3-bo'limdagi sozlamani qayta yoqing.
4. Rollback environment o'zgaruvchilarini qaytarmaydi.

Kalit sizib chiqsa, avval AI Studio'da eski kalitni o'chiring, keyin yangisini Render'ga yozing.

## 6. Pullik Gemini rejasi va hujjat yuklash
Google hujjati bo'yicha, 2026-12-24 da tekshirildi: [billing](https://aistudio.google.com/docs/billing), [shartlar](https://aistudio.google.com/docs/terms). Tartib muhim: `UPLOADS` eng oxirida yoziladi.

1. https://aistudio.google.com/projects da sayt kaliti turgan loyihani topib, **Set up billing** ni bosing. Birinchi to'lov odatda kamida $5, lekin Google ba'zi hisoblardan ko'proq so'raydi (2026-12-24 da bizga $30 chiqdi). U qaytarilmaydi va 12 oy amal qiladi.
2. To'lov oynasida **Auto-reload** boshidan yoqilgan turadi, uni o'chiring: balans tugasa, kartadan yana pul yechilmaydi.
3. https://aistudio.google.com/spend da **Monthly spend cap** ni $5 qiling. U taxminan 10 daqiqa kechikib ishlaydi, shuning uchun kunlik chegara (`DAILY_BUDGET_USD`) ham kerak.
4. Loyiha yonida "Free" o'rniga pullik daraja (Tier 1) turganini tekshiring.
5. Render → **Environment** da `UPLOADS` = `paid` qo'shib, qayta deploy qiling.
6. Faqat o'ylab topilgan fayl bilan sinang: `documents/namuna-fayllar/ijara-shartnomasi.pdf`.

O'chirish: `UPLOADS` ni o'chirib, qayta deploy qiling, shunda faqat namuna fayllar qoladi. Balans tugasa, shu to'lov hisobiga ulangan hamma kalit to'xtaydi.

## 7. Baza: Neon PostgreSQL
Rasmiy sahifalardan 2026-12-26 da tekshirildi: [rejalar](https://neon.com/docs/introduction/plans), [ulanish](https://neon.com/docs/connect/connection-pooling).

1. https://neon.com da bepul loyiha oching. Region: **AWS Europe (Frankfurt)**, Render bilan bir joyda.
2. **Connect** oynasida **Connection pooling** yoqilgan holda manzilni nusxalang (ichida `-pooler` bor).
3. Render → **Environment** da `DATABASE_URL` ni qo'lda qo'shing (`.env` Render'ga o'tmaydi) va **Manual Deploy → Deploy latest commit** ni bosing. **Events** da yangi commit **live** bo'lishini va `/health` yangi versiyani ko'rsatishini tekshiring. Manzilda parol bor: repoga, chatga yoki skrinshotga tushmasin.
4. Testlar uchun shu loyihada **alohida, bo'sh baza** (database) oching, nomida `test` bo'lsin (masalan, `manba_test`), va manzilini faqat kompyuterdagi `.env` ga `TEST_DATABASE_URL` deb yozing. Testlar undagi hamma narsani o'chiradi.

Jadvallarni server o'zi yaratadi. Tekshirish: o'ylab topilgan fayl yuklang, Render'da **Manual Deploy → Restart service** bosing, sahifani yangilang: hujjat ro'yxatda turishi kerak.

**Uyg'otish:** `.github/workflows/wake.yml` faqat `main` da ishlaydi. Jadvalda har soat yozilgan, lekin GitHub ko'p ishga tushirishni o'tkazib yuboradi: 29–30-dekabrda ikki ishga tushish orasi 5 soatdan oshdi. Repoda 60 kun o'zgarish bo'lmasa, GitHub uni o'chiradi: **Actions → wake the site → Enable workflow**.

**Orqaga qaytarish:** kodni 5-bo'limdagidek qaytaring. Eski versiya bazani ishlatmaydi. Bazani butunlay bo'shatish kerak bo'lsa, Neon'ning **SQL Editor** oynasida: `DROP TABLE passages, documents;`

**Manzil sizib chiqsa:** Neon'da **Roles** bo'limida parolni yangilang, keyin Render'dagi qiymatni almashtiring.
