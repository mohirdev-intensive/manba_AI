# Ochiq savollar va kutilayotgan qarorlar

> Loyiha to'xtab qolmasligi uchun AI ba'zan biror narsani **taxmin qiladi**. Bu taxminlar yo'qolmasligi kerak:
> har biri shu yerga yoziladi, kim hal qilishi kerakligi bilan — **buyurtmachi** (stakeholder) yoki **dasturchi** (siz).
> Qaror qabul qilingach: holat `hal qilindi`, javob yoziladi va qaror `decisions.md` ga ko'chiriladi.

| # | Savol | Kim hal qiladi | Hozircha nima taxmin qilindi | Nega muhim | Holat | Javob |
|---|---|---|---|---|---|---|
| 1 | Buyurtmachi xatidagi talablar (`inputs/01-buyurtmachi-xati.md`) ma'qulmi? | dasturchi | Ma'qul deb olinmagan, tasdiq kutilmoqda | PRD shu xatga tayanadi | hal qilindi | Ha, PRD 0.1 ga o'tkazildi (2026-12-21) |
| 2 | Topshirishning aniq sanasi qaysi? | dasturchi | Taxminan 2026-12-27 | 1-versiya hajmi shunga bog'liq | ochiq | |
| 3 | 1-versiya faqat bitta soha (Namuna Bank) bo'lsinmi? | dasturchi | - | 1-versiya hajmini belgilaydi | hal qilindi | Yo'q: mahsulot umumiy, har kim o'z hujjatini yuklaydi. Namuna Bank faqat test va namuna (2026-12-21) |
| 4 | Ish tartibi va yuklash cheklovlari (fayl turi, soni, hajmi, saqlash muddati) qanday bo'ladi? | dasturchi | Xatdagi taklif; aniq sonlar belgilanmagan | Muddat, xarajat va xavfsizlikka ta'sir qiladi | hal qilindi | 5 tagacha fayl, 10 MB gacha, 24 soat; sonlar Faza 2 da tekshiriladi (2026-12-21) |
| 5 | Foydalanuvchi maxfiy yoki shaxsiy ma'lumotli hujjat yuklasa, nima qilamiz? | buyurtmachi | Hech narsa taxmin qilinmadi | Matn tashqi LLM xizmatiga yuboriladi, foydalanuvchi buni bilishi kerak | hal qilindi | Yuklashdan oldin ogohlantirish va rozilik belgisi (2026-12-21) |
| 6 | Asosiy foydalanuvchi kim va birinchi ekranda nima ko'radi? | dasturchi | Taklif: Namuna Bank tayyor turadi, yonida "o'z hujjatingni yukla" | Birinchi ekran va PRD shunga tayanadi | hal qilindi | Namuna Bank tayyor turadi, yonida yuklash tugmasi (2026-12-21) |
| 7 | 40 ta test savoli va to'g'ri javoblarini kim yozadi va tekshiradi? | dasturchi | Taklif: kamida yarmini dasturchi yozadi, hammasini o'zi tekshiradi | Hujjat, savol va javobni faqat AI yozsa, natijaga ishonib bo'lmaydi | hal qilindi | 40 tasini ham AI yozadi, to'g'ri javoblarni dasturchi tekshiradi (2026-12-21) |
| 8 | Interfeys faqat o'zbekcha bo'lsinmi, telefonda ham ishlashi shartmi? | dasturchi | Interfeys o'zbekcha, telefon va kompyuterda ishlaydi | Dizayn va ish hajmiga ta'sir qiladi | hal qilindi | Ha, PRD 0.1 bilan tasdiqlandi (2026-12-21) |
