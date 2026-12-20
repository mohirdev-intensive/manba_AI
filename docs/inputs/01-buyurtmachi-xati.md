# Buyurtmachi xati: istalgan hujjatlar uchun manbali yordamchi

> **O'ylab topilgan ssenariy.** Bunday bank va mijoz yo'q. Xatni AI buyurtmachi rolida yozgan.
> README, PORTFOLIO yoki boshqa joyda haqiqiy mijoz deb ko'rsatilmasin.
>
> Sana: 2026-12-21 · Holat: umumiy mahsulot va Namuna Bank namunasini dasturchi tasdiqlagan; "taklif" deb belgilangan joylar PRD da tasdiqlanadi

## O'zgarishlar tarixi
| Sana | O'zgarish | Sabab |
|---|---|---|
| 2026-12-21 | Birinchi xat: "Namuna Market" do'konlar tarmog'i | Boshlang'ich talab |
| 2026-12-21 | Mahsulot har qanday sohaga mos bo'ladi, 1-versiyada ikkita to'plam | Dasturchining umumiylik talabi |
| 2026-12-21 | Soha: "Namuna Bank". 1-versiyada faqat shu bitta soha (bu qismi taklif) | Do'konda hujjat kam; bankda hujjat ko'p, tez o'zgaradi, xato qimmat, manba ko'proq kerak |
| 2026-12-21 | Mahsulot umumiy: har kim o'z hujjatini yuklaydi. Namuna Bank faqat test va namuna | Dasturchi qarori; "1-versiyada bitta soha" taklifi bekor |

## Mahsulot
Har kim o'z sohasiga oid hujjatlarni yuklab, ular bo'yicha savol beradigan, har javobda manba ko'rsatadigan yordamchi.
- Javob faqat yuklangan hujjatlardan olinadi.
- Kod, prompt va interfeysda sohaga xos so'z bo'lmaydi.
- **Namuna Bank** mahsulotning o'zi emas: u sifat testi, README va topshirish uchun tayyor namuna.
  Quyidagi 1-4-bo'limlar shu namuna misolida yozilgan.

## 1. Muammo
Mijoz kredit, karta, omonat yoki tarif haqida so'raganda operator javobni ko'p sonli va tez o'zgaradigan
ichki hujjatlardan qidiradi. Oqibati:
- mijoz liniyada kutib qoladi;
- ikki operator bir savolga ikki xil javob beradi;
- yangi operator uzoq o'rganadi;
- noto'g'ri javob bankka ham, mijozga ham qimmatga tushadi.

## 2. Foydalanuvchilar
- **Birinchi navbatda:** aloqa markazining yangi operatori. Mijoz liniyada turganda savolni oddiy so'zlar bilan yozadi.
- **Ikkinchi:** hujjatlarni yangilaydigan xodim.
- Mijozning o'zi 1-versiyada ishlatmaydi.

## 3. Hujjatlar
Ichki qoidalar: kredit, karta, omonat, tariflar, pul o'tkazmalari, shikoyat bilan ishlash.
15-20 ta namuna hujjat, o'zbekcha va qisman ruscha. Har birida namuna ekani yoziladi.
Haqiqiy bank nomi, hujjati yoki tarifi namunaga ko'chirilmaydi.

## 4. Yaxshi natija
Qisqa javob, yonida hujjat nomi va bandi; bosilsa asl matn ochiladi. Namuna savollar:
- "Kreditni muddatidan oldin yopsa, jarima bormi?"
- "Karta yo'qolsa, mijoz birinchi nima qilishi kerak?"
- "Omonatni muddatidan oldin olsa, foizi saqlanadimi?"

Hujjatda javob bo'lmasa yoki ikki hujjat bir-biriga zid bo'lsa, yordamchi shuni ochiq aytsin, taxmin qilmasin.

## 5. Chegaralar
- Moliyaviy maslahat bermaydi, faqat qoidada yozilganini manbasi bilan ko'rsatadi.
- Namuna hujjatlarda mijozlarning shaxsiy ma'lumoti bo'lmaydi va ishlatilmaydi.

## 6. Birinchi versiya
**Shart:** savol-javob, manba, "topilmadi" javobi, o'zbekcha va ruscha savol, javobga foydali/foydasiz bahosi,
jonli havola, 40 ta savolli sifat testi (Namuna Bank ustida).

**Ish tartibi (taklif):**
1. Namuna Bank ustida savol-javob va manba
2. 40 savolli sifat testi
3. Hujjat yuklash. Vaqt yetmasa, keyingi versiyaga o'tadi
4. Deploy

**Hujjat yuklash (taklif):** PDF, Word va matn. Fayl soni va hajmi cheklangan. Fayl faqat yuklagan odamga
ko'rinadi va vaqtincha saqlanadi.

**Maqsad ko'rsatkichlar** (natija emas; o'lchangan raqam past chiqsa, o'sha yoziladi):
- to'g'ri band topilishi: kamida 90%
- javob to'g'riligi: kamida 85%
- javob vaqti: odatda 10 soniyagacha

**README da rostini yozish:** har qanday sohadagi hujjatni yuklash mumkin, sifat esa bank namunasida o'lchangan.

**Keyinga:** skaner qilingan PDF, akkauntlar, doimiy saqlash, mijoz uchun chat, ovoz, CRM bilan ulash, rollar.

**Muddat:** taxminan 2026-12-27, aniq sana tasdiqlanmagan.
**Byudjet:** iloji boricha bepul; pullik xizmat faqat dasturchi roziligi bilan.

Texnologiyani buyurtmachi tanlamaydi, uni dasturchi hal qiladi.

## 7. Intensiv mavzusining talabi (3-g'oya)
Bu buyurtmachi tanlovi emas, topshiriq sharti. PRD ga kiradi:
- LLM API va embedding ishlatiladi.
- Promptlar alohida faylda, versiyasi bilan turadi; o'zgarsa, sifat testi qayta ishga tushadi.
- Xarajat nazorati: har savolning tokeni va narxi yoziladi, kunlik limit bor.
