# Sifat testi

40 savol: `questions.json`. Kutilgan javoblarni dasturchi tekshirgan: `TEKSHIRUV.md`. O'lchash: `run.py` boshidagi buyruqlar. To'liq javoblar: `results/`.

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
