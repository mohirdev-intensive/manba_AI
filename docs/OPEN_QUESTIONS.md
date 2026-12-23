# Ochiq savollar va kutilayotgan qarorlar

> Loyiha to'xtab qolmasligi uchun AI ba'zan biror narsani **taxmin qiladi**. Bu taxminlar yo'qolmasligi kerak:
> har biri shu yerga yoziladi, kim hal qilishi kerakligi bilan — **buyurtmachi** (stakeholder) yoki **dasturchi** (siz).
> Qaror qabul qilingach: holat `hal qilindi`, javob yoziladi va qaror `decisions.md` ga ko'chiriladi.

| # | Savol | Kim hal qiladi | Hozircha nima taxmin qilindi | Nega muhim | Holat | Javob |
|---|---|---|---|---|---|---|
| 1 | Buyurtmachi xatidagi talablar (`inputs/01-buyurtmachi-xati.md`) ma'qulmi? | dasturchi | Ma'qul deb olinmagan, tasdiq kutilmoqda | PRD shu xatga tayanadi | hal qilindi | Ha, PRD 0.1 ga o'tkazildi (2026-12-21) |
| 2 | Topshirishning aniq sanasi qaysi? | dasturchi | Taxminan 2026-12-27 | 1-versiya hajmi shunga bog'liq | hal qilindi | 2026-12-27 gacha yakunlanadi (dasturchi tasdiqladi, 2026-12-21) |
| 3 | 1-versiya faqat bitta soha (Namuna Bank) bo'lsinmi? | dasturchi | - | 1-versiya hajmini belgilaydi | hal qilindi | Yo'q: mahsulot umumiy, har kim o'z hujjatini yuklaydi. Namuna Bank faqat test va namuna (2026-12-21) |
| 4 | Ish tartibi va yuklash cheklovlari (fayl turi, soni, hajmi, saqlash muddati) qanday bo'ladi? | dasturchi | Xatdagi taklif; aniq sonlar belgilanmagan | Muddat, xarajat va xavfsizlikka ta'sir qiladi | hal qilindi | 5 tagacha fayl, 10 MB gacha, 24 soat; sonlar Faza 2 da tekshiriladi (2026-12-21) |
| 5 | Foydalanuvchi maxfiy yoki shaxsiy ma'lumotli hujjat yuklasa, nima qilamiz? | buyurtmachi | Hech narsa taxmin qilinmadi | Matn tashqi LLM xizmatiga yuboriladi, foydalanuvchi buni bilishi kerak | hal qilindi | Yuklashdan oldin ogohlantirish va rozilik belgisi (2026-12-21) |
| 6 | Asosiy foydalanuvchi kim va birinchi ekranda nima ko'radi? | dasturchi | Taklif: Namuna Bank tayyor turadi, yonida "o'z hujjatingni yukla" | Birinchi ekran va PRD shunga tayanadi | hal qilindi | Namuna Bank tayyor turadi, yonida yuklash tugmasi (2026-12-21) |
| 7 | 40 ta test savoli va to'g'ri javoblarini kim yozadi va tekshiradi? | dasturchi | Taklif: kamida yarmini dasturchi yozadi, hammasini o'zi tekshiradi | Hujjat, savol va javobni faqat AI yozsa, natijaga ishonib bo'lmaydi | hal qilindi | 40 tasini ham AI yozadi, to'g'ri javoblarni dasturchi tekshiradi (2026-12-21) |
| 8 | Interfeys faqat o'zbekcha bo'lsinmi, telefonda ham ishlashi shartmi? | dasturchi | Interfeys o'zbekcha, telefon va kompyuterda ishlaydi | Dizayn va ish hajmiga ta'sir qiladi | hal qilindi | Ha, PRD 0.1 bilan tasdiqlandi (2026-12-21) |
| 9 | Foydalanuvchi hujjati qaysi AI xizmatiga yuboriladi va u ma'lumotni o'qitishga ishlatmasligi tekshirilganmi? | dasturchi | Bepul Gemini rejasi ishlatilmaydi (u yerda ma'lumot mahsulotni yaxshilashga ketadi) | PRD F11 ogohlantirishi va maxfiylik | hal qilindi | Gemini. Bepul rejada faqat namuna hujjatlar; yuklash faqat pullik rejada, u yerda ma'lumot mahsulotni yaxshilashga ishlatilmaydi (2026-12-23) |
| 10 | Tayyor vositalar (ChatGPT, NotebookLM) borligida mahsulotning asosiy farqi nima? | dasturchi | Taklif: tashkilot uchun umumiy hujjatlar bazasi va o'lchangan sifat; fayl yuklash umumiylikni ko'rsatadi | PRD, README va himoya suhbati shunga tayanadi | hal qilindi | Tashkilot uchun umumiy hujjatlar bazasi va o'lchangan sifat; fayl yuklash umumiylikni ko'rsatadi (2026-12-22) |
| 11 | 40 savolda RAG ni "hamma hujjatni birdan berish" usuli bilan solishtiramizmi? | dasturchi | Taklif: ha | RAG haqiqatan foyda berishini raqam bilan ko'rsatadi | hal qilindi | Ha: 40 savol ikkala usulda sinaladi va natijalar yonma-yon yoziladi (2026-12-22) |
| 12 | Gemini shartlari bepul rejani ochiq saytda ishlatishga ruxsat beradimi (davlat bo'yicha cheklov bormi)? | dasturchi | Ruxsat bor deb olindi, tekshirilmagan; AI shartlarni topib beradi | 3-bosqichdagi deploydan oldin kerak | ochiq | |
| 13 | Pullik Gemini rejasini yoqamizmi va xarajat chegarasi qancha bo'ladi? | dasturchi | Hozircha yo'q; kunlik $1 taxmin qilindi | Usiz 4-bosqich (yuklash) boshlanmaydi | ochiq | |
