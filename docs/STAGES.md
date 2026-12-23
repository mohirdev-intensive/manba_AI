# Rivojlanish bosqichlari (Stages)

> Faza 3, dasturchi 2026-12-23 da tasdiqladi. Muddat 2026-12-27, shuning uchun bosqichlar yarim kundan bir kungacha.
> Har bosqich oxirida: testlar o'tadi, VERSION + CHANGELOG, `docs_check.py`, git tag.

| Bosqich | Versiya | Kun | PRD |
|---|---|---|---|
| 1. Savol-javob yadrosi | 0.1.0 | 23–24-dekabr | F1–F5, F8 |
| 2. Sifat testi | 0.2.0 | 25-dekabr | F6, F6a |
| 3. Sahifa va jonli sayt | 0.3.0 | 26-dekabr | F2, F5, F7 |
| 4. Login va rollar | 0.4.0 | 26–27-dekabr | F15 |
| 5. Hujjat yuklash | 0.5.0 | pullik reja yoqilgach | F9–F11 |
| 6. Topshirish | 1.0.0 | 27-dekabr | — |

**Vaqt yetmasa** shu tartibda qisqartiramiz: F12 → 5-bosqich → 4-bosqich → F6a. Birinchi uch bosqich qisqartirilmaydi.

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
- [ ] Haqiqiy telefonda ham sinaldi
- [x] Cheklovdan oshgan so'rov rad etilishi tekshirildi

## Stage 4 — Login va rollar · 0.4.0
**Boshlash sharti:** jonli sayt (0.3.0) ishlayapti.

**Vazifalar:**
- [ ] Doimiy bepul baza tanlash (tadqiqot va solishtirish)
- [ ] Username va parol bilan kirish; parol hash qilinadi, urinishlar cheklanadi
- [ ] Xodim faqat o'z tarixini ko'radi; admin statistikani va javobi topilmagan savollarni (ismsiz) ko'radi
- [ ] Login kodini alohida sessiyada tekshirish (independent review)

**Tayyor deb hisoblanadi:**
- [ ] Bir xodim boshqasining tarixini ko'ra olmasligini test tekshiradi

## Stage 5 — Hujjat yuklash · 0.5.0
**Boshlash sharti:** pullik Gemini rejasi va xarajat chegarasi yoqilgan. Aks holda bosqich keyingi versiyaga o'tadi.

**Vazifalar:**
- [ ] Chap ro'yxatda "Hujjat qo'shish" tugmasi; ogohlantirish va rozilik belgisi
- [ ] PDF, Word va matn; tur, son va hajm tekshiruvi
- [ ] Sessiya bo'yicha ajratish, 24 soatda o'chirish

**Tayyor deb hisoblanadi:**
- [ ] Bir sessiya hujjati boshqasiga ko'rinmasligini test tekshiradi
- [ ] Rozilik belgisisiz yuklab bo'lmaydi

## Stage 6 — Topshirish · 1.0.0
**Vazifalar:**
- [ ] README: skrinshotlar, jonli havola, test natijalari va cheklovlar
- [ ] Dasturchi `PORTFOLIO.md` ni o'z so'zi bilan yozadi (Faza 6)
- [ ] `ai-log/PROGRESS.md`, `ai-log/COSTS.md`
- [ ] `SUBMISSION.md` ro'yxati bo'yicha tekshiruv

**Tayyor deb hisoblanadi:**
- [ ] `SUBMISSION.md` dagi hamma band belgilangan
