# Rivojlanish bosqichlari (Stages)

> Faza 3, dasturchi 2026-12-23 da tasdiqladi. Muddat 2026-12-27, shuning uchun bosqichlar yarim kundan bir kungacha.
> Har bosqich oxirida: testlar o'tadi, VERSION + CHANGELOG, `docs_check.py`, git tag.

| Bosqich | Versiya | Kun | PRD |
|---|---|---|---|
| 1. Savol-javob yadrosi | 0.1.0 | 23–24-dekabr | F1–F5, F8 |
| 2. Sifat testi | 0.2.0 | 25-dekabr | F6, F6a |
| 3. Sahifa va jonli sayt | 0.3.0 | 26-dekabr | F2, F5, F7 |
| 4. Hujjat yuklash va uch qismli sahifa | 0.4.0 | 24–26-dekabr | F9–F11, F16–F18 |
| 5. Topshirish | 1.0.0 | 27-dekabr | — |
| 6. Yuklangan hujjatlar bazada | 1.1.0 | topshirishdan keyin | F9, F10 |
| 7. Login va rollar | 1.2.0 | keyingi versiya | F15 |

**Vaqt yetmasa** shu tartibda qisqartiramiz: F12 → Word fayllar (faqat PDF qoladi). 26-dekabr kechgacha 4-bosqich tayyor bo'lmasa, 0.3.0 topshiriladi.

## Stage 1 — Savol-javob yadrosi · 0.1.0
**Maqsad:** serverga savol berilsa, Namuna Bank hujjatlaridan bandi bilan javob qaytadi. Sahifa hali yo'q.

**Vazifalar:**
- [x] Dasturchi: Gemini API kalitini oldi va `.env` ga yozdi
- [x] Loyiha skeleti: FastAPI, `/health`, `.env.example`, pytest, GitHub Actions
- [x] 17 ta Namuna Bank hujjati (`documents/namuna-bank/`): o'zbekcha, bir qismi ruscha, ataylab qo'yilgan zidliklar bilan
- [x] Bandlarga bo'lish va uning testlari (157 ta band)
- [x] Embedding va indeks fayli
- [x] Qidiruv: embedding va BM25 (hozircha embedding yoqilgan)
- [x] Prompt fayli, Gemini chaqiruvi, manbani tekshirish
- [x] `POST /api/ask`: `answered`, `not_found`, `conflict` holatlari

**Tayyor deb hisoblanadi:**
- [x] Qo'lda berilgan savollarga (oddiy, ruscha, javobi yo'q, zid) kutilgan holat qaytdi. Istisno: kreditni erta yopish zidligi sezilmadi (2-bosqichda)
- [x] Topilmagan band `id` si javobga o'tmasligini test tekshiradi
- [x] Testlar kalitsiz ham o'tadi (Gemini o'rniga soxta javob)

## Stage 2 — Sifat testi · 0.2.0
**Maqsad:** sifatni raqam bilan bilish. Sozlash faqat test tayyor bo'lgandan keyin boshlanadi.

**Vazifalar:**
- [x] AI 40 savol yozadi: oddiy, ruscha, javobi yo'q, zid va yashirin buyruqli
- [x] Dasturchi to'g'ri javob va bandlarni tekshirdi: `eval/TEKSHIRUV.md` (1–2 soat ajrating)
- [x] Skript: band topilishi va javob to'g'riligi alohida
- [x] Uch qidiruv turini va band sonini (5 yoki ko'proq) solishtirish
- [x] "Hamma hujjatni promptga berish" usuli bilan solishtirish (F6a)
- [x] Javob tilini tuzatish (prompt v2) va qayta o'lchash

**Tayyor deb hisoblanadi:**
- [x] Natijalar jadvali `eval/` da, sana, model va prompt versiyasi bilan
- [x] Maqsad 90% va 85%: band topilishi 34/34, javoblar 40/40; cheklovlari `eval/README.md` da

## Stage 3 — Sahifa va jonli sayt · 0.3.0
**Maqsad:** istalgan odam havolani ochib, savol bera oladi.

**Vazifalar:**
- [x] Asosiy ekran, namuna savollar, manba oynasi; telefonda ham ishlaydi
- [x] So'rovlar cheklovi, kunlik limit, token va narx yozuvi
- [x] Savol Google xizmatiga ketishi haqida yozuv
- [x] Tanlangan dizayn (5-namuna), savollar tarixi va kunlik statistika
- [x] Render'ga deploy, faqat testlar o'tganda; `docs/DEPLOY.md` va orqaga qaytarish
- [x] Ochiq endpointlarni alohida sessiyada tekshirish (independent review)

**Tayyor deb hisoblanadi:**
- [x] Jonli havola ishlaydi: dasturchi javob va tarixni tekshirdi, `/health` versiyani qaytaradi
- [x] Haqiqiy telefonda ham sinaldi (25-dekabr: ishlaydi, lekin ko'rinishi noqulay)
- [x] Cheklovdan oshgan so'rov rad etilishi tekshirildi

## Stage 4 — Hujjat yuklash va uch qismli sahifa · 0.4.0
**Maqsad:** odam o'z PDF yoki Word hujjatini yuklab, undan sahifasi yoki bo'limi ko'rsatilgan javob oladi.
**Cheklov:** pullik Gemini rejasi yoqilguncha yuklash faqat kompyuterda, o'ylab topilgan fayllar bilan sinaladi. Jonli saytda tugma o'chiq turadi.

**Vazifalar:**
- [x] Dizayn: `docs/design` da 2 ta namuna, dasturchi B ni tanladi (24-dekabr)
- [x] Uch qismli sahifa, avval Namuna Bank hujjatlari bilan (24-dekabr)
- [x] PDF, Word va matndan sahifa yoki bo'lim bilan matn olish; tur, son, hajm va "matn topilmadi" tekshiruvi (25-dekabr)
- [x] Bo'laklash, embedding, har brauzer uchun alohida saqlash, 24 soatda va qo'lda o'chirish (25-dekabr)
- [x] Yuklash oynasi: ogohlantirish, rozilik belgisi, hujjat holati (25–26-dekabr)
- [x] Katta fayllar bilan kompyuterda xotira va vaqtni o'lchash (Linux serverda hali emas)
- [x] Aralash tilni tuzatish, inglizcha savol-javob, 40 + 10 + 10 savolni o'lchash
- [ ] Bepul server xotirasida (512 MB) katta fayl bilan sinash (pullik reja yoqilsa, chunki jonli saytda faqat namuna fayllar bor)
- [x] Yuklash kodini mustaqil tekshirish (independent review), topilmalar tuzatildi
- [x] Dasturchi: pullik reja bo'yicha qaror: to'lanmaydi (24-dekabr)
- [x] Jonli saytda ikkita namuna faylni yuklash (kod va testlar)
- [x] Namuna fayllarni jonli saytda sinash (25-dekabr, 0.4.2)

**Tayyor deb hisoblanadi:**
- [x] O'ylab topilgan PDF va Word fayliga savol berilsa, javob to'g'ri sahifa yoki bo'limni ko'rsatadi
- [x] Bir brauzer hujjati boshqasiga ko'rinmasligini test tekshiradi
- [x] Rozilik belgisisiz yuklab bo'lmaydi, buni server ham tekshiradi
- [x] Pullik reja o'chiq bo'lsa, jonli sayt faylni qabul qilmaydi

## Stage 5 — Topshirish · 1.0.0
**Vazifalar:**
- [x] README: skrinshotlar, jonli havola, test natijalari va cheklovlar
- [x] Dasturchi `PORTFOLIO.md` ni o'z so'zi bilan yozadi (Faza 6)
- [x] `ai-log/PROGRESS.md`, `ai-log/COSTS.md`
- [x] `SUBMISSION.md` ro'yxati bo'yicha tekshiruv

**Tayyor deb hisoblanadi:**
- [x] `SUBMISSION.md` dagi hamma band belgilangan

## Stage 6 — Yuklangan hujjatlar bazada · 1.1.0
**Maqsad:** server qayta ishga tushsa ham yuklangan hujjat yo'qolmaydi. `feat/neon-uploads` branch'ida quriladi.

**Vazifalar:**
- [x] Neon PostgreSQL + pgvector: ikki jadval, saqlash, qidirish, o'chirish
- [x] Testlar: qayta ishga tushish, begona hujjat, muddat
- [x] Bazasi bor GitHub testi va saytni har soatda uyg'otish
- [x] Haqiqiy Neon bazasida sinash (26-dekabr, kompyuterdan)
- [x] main'ga qo'shish va versiya
- [x] Deploy: Render'da `DATABASE_URL` (29-dekabr)

**Tayyor deb hisoblanadi:**
- [x] Jonli saytda yuklangan hujjat Render qayta ishga tushgandan keyin ham ro'yxatda turadi (29-dekabr, dasturchi tekshirdi)

## Stage 7 — Login va rollar · 1.2.0 (keyingi versiya)
**Boshlash sharti:** 1.0.0 topshirildi.

**Vazifalar:**
- [ ] Foydalanuvchilar jadvali (baza 1.1.0 da tanlandi: Neon)
- [ ] Username va parol bilan kirish; parol hash qilinadi, urinishlar cheklanadi
- [ ] Xodim faqat o'z tarixini ko'radi; admin statistikani va javobi topilmagan savollarni (ismsiz) ko'radi
- [ ] Login kodini alohida sessiyada tekshirish (independent review)

**Tayyor deb hisoblanadi:**
- [ ] Bir xodim boshqasining tarixini ko'ra olmasligini test tekshiradi
