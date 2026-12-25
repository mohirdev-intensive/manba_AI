# Sifat testi

40 savol: `questions.json`. Kutilgan javoblarni dasturchi tekshirgan: `TEKSHIRUV.md`. O'lchash: `run.py` boshidagi buyruqlar. To'liq javoblar: `results/`.

## 0.2.0 natijasi (`answer-v2`, 2026-12-23)

| | RAG (5 ta band) | Hamma hujjat promptda |
|---|---|---|
| To'g'ri javob, 40 savol | **40/40** | 38/40 (C3 va C4 da zidlikni sezmadi) |
| Yangi 10 savol | 9/10, keyin 10/10 | o'lchanmagan |
| Bitta savol narxi, pullik rejada | $0,0005 | $0,0047 |
| Javob yozish vaqti: mediana / eng ko'pi | 2,5 s / 7,4 s | 3,4 s / 16,6 s |

**40/40 "tizim xato qilmaydi" degani emas.** Prompt aynan shu savollardagi xatoga qarab tuzatildi. Shuning uchun `holdout.json` da
prompt yozilayotganda ishlatilmagan 10 savol bor: ulardagi birinchi natija **9/10** (H6: ruscha javob lotin harflarida). Shu xato ham tuzatilgach
10/10 bo'ldi, lekin endi bu 10 savol ham to'liq "yangi" emas. Keyingi prompt o'zgarishida yangi savollar kerak. Bu 10 savolni dasturchi hali tekshirmagan.

Bitta savolga ikki usulning farqi (40 va 38) kichik, tasodif bo'lishi mumkin. RAG foydasi asosan narxda: taxminan 10 baravar arzon.

**2026-12-24, himoya tuzatishlaridan keyin** (javob uzunligiga chek, qayta urinish qoidasi) shu savollar yana o'tkazildi: 40/40 va 10/10. Oradagi bitta o'lchovda 38/40 chiqdi: Google 2 marta vaqtincha javob bermadi (503), chunki qayta urinishlar kamaytirilgan edi. Bu `...-two-attempts.md` faylida. Demak, ko'rsatkich xizmat holatiga ham bog'liq.

## 2026-12-24, `answer-v3`: til tekshiruvi va ingliz tili

| | Natija |
|---|---|
| 40 savol | **39/40**. Bittasida (U15) javob kelmadi: bepul rejaning daqiqalik chegarasi (429). Alohida so'ralganda to'g'ri javob berdi |
| Avvalgi 10 savol (`holdout.json`) | 10/10 |
| Yangi 10 ta inglizcha savol (`english.json`) | 10/10 |

Mezon qattiqlashdi: javobda boshqa tildan bitta so'z qolsa ham xato. Shu mezon bilan oldingi `answer-v2` natijasi 40/40 emas, 39/40 (R1: "so'm") va 9/10 (H3: "kun") bo'lardi.
Inglizcha savollarni AI yozgan, **dasturchi hali tekshirmagan**. Ulardan biri (E8) oldingi testdagi zidlikning o'zi, qolganlari yangi bandlardan.

## 2026-12-25: namuna fayllar, qidiruvsiz

`samples.json`: ikkala namuna fayl bo'yicha 8 savol, hamma bo'lak (13 ta) modelga berilgan. Natija: **7/8**.
Skript 8/8 deb yozgan, lekin S4 da valyuta xato: "сомов" (qirg'iz so'mi), to'g'risi "сумов". Shundan keyin test qat'iylashtirildi: valyuta nomi ham tekshiriladi. Shu xato 2026-12-24 dagi `answer-v2` natijasida ham bor (C5), u yerda to'g'ri deb sanalgan.
Savollarni AI yozgan, dasturchi hali tekshirmagan. Savollar oz, natija faqat shu ikki kichik faylga tegishli.

## Birinchi o'lchov (2026-12-23, `gemini-3.5-flash-lite`, `answer-v1`)

Hech narsa sozlanmasdan oldingi natija.

| | RAG (5 ta band) | Hamma hujjat promptda |
|---|---|---|
| To'g'ri javob | **38/40 (95%)** | 32/40 (80%) |
| Shundan faqat tili xato | 2 | 6 |
| Mazmuni xato | 0 | 2 (zidlikni sezmadi: C3, C4) |
| Bitta savol narxi, pullik rejada | $0,0005 | $0,0047 |
| Javob yozish vaqti, mediana (qidiruvsiz) | 5,4 s | 2,1 s |

| Qidiruv | Kerakli bandlar birinchi 5 tada |
|---|---|
| Embedding | **34/34** |
| Gibrid | 26/34 |
| Kalit so'z | 22/34 |

## Cheklovlar
- Hujjatlarni ham, savollarni ham AI yozgan. Haqiqiy hujjat va foydalanuvchi savollarida natija pastroq bo'lishi mumkin.
- 17 ta qisqa hujjat, 40 ta savol, har usul bir marta o'tkazilgan. Bitta savol 2,5% ga teng.
- Promptni yozishda shu mavzulardagi bir nechta savol sinab ko'rilgan, ya'ni test butunlay yangi emas.
- Vaqtlar bepul rejada, 4 ta parallel so'rov bilan o'lchangan. Ikki usul turli vaqtda sinalgan, shuning uchun tezlik farqi ishonchli emas.
- Til mezoni RAG o'lchovidan keyin qo'shildi. RAG javoblari shu mezon bilan alohida tekshirildi, son o'zgarmadi.
