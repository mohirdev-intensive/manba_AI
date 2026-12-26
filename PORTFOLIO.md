# Portfolio: manba_AI

> Bu faylni **o'zingiz** yozasiz. AI faqat savol beradi va matnni silliqlashga yordam beradi.
> Ish beruvchi "nima qurdingiz?" emas, "**nimani o'rgandingiz va qanday fikrlaysiz?**" deb qiziqadi.

## 1. Bir jumlada
manba_AI qoidalari va hujjatlari juda ko'p tashkilotlarning xodimlariga qulay.

**Muammo:** hujjatlardan qo'lda qidirish uzoq vaqt talab qiladi, oddiy AI esa o'zidan taxminiy javob qaytarishi mumkin.

**Farqi:** javobni bandi bilan ko'rsatadi. Hujjatlar bir-biriga zid bo'lsa, zidligini aytadi. Javob yo'q bo'lsa, javob mavjud emasligini aytadi.

## 2. Havolalar
- Jonli sayt: https://manba-ai.onrender.com
- Repo: https://github.com/mohirdev-intensive/manba_AI
- Dizayn: [docs/design/](docs/design/)
- Demo video: hozircha yo'q

## 3. Mening rolim va jarayon
**Hal qildim:**
- Mahsulot faqat bank uchun emas: har kim o'z hujjatini yuklasa bo'ladi.
- Avval hujjat yuklash, login keyingi versiyada.
- Dizaynlar.

**Tekshirdim:**
- ChatGPT va NotebookLM bilan solishtirdim.
- Jonli saytda 5 ta bank savolini berdim (5 tadan 5 tasi to'g'ri).
- Haqiqiy telefonda sinadim.

**"Yo'q, bunday emas" deganim:** noutbuk va telefon ekranining tuzilishi noqulay edi, to'g'ri tartibga keltirdik.

## 4. Texnik qarorlar
| Qaror | Nima tanladim | Nega | Muqobil |
|---|---|---|---|
| Stack | FastAPI va bitta HTML sahifa | Limit va byudjet serverda turadi, bitta Python servis muddatga sig'adi | Streamlit: limit va dizayn qiyinroq. Next.js + Supabase: ikkinchi til |
| Ma'lumotlar bazasi | Avval fayl va xotira. 1.1.0 da yuklangan hujjatlar uchun Neon PostgreSQL + pgvector (hozir alohida branch'da) | Server qayta ishga tushsa, yuklangan fayl yo'qolardi | Supabase, Qdrant: bepul rejasi bir hafta ishlatilmasa to'xtaydi |
| Hosting | Render, bepul reja | Byudjetdan kelib chiqib: pul ketmaydi va Python'ga mos. Kamchiligi: 15 daqiqada uxlaydi, birinchi ochilish sekin, xotira 512 MB | |

Batafsil: `docs/decisions.md`

## 5. Nimani o'rgandim (eng muhim bo'lim)
> `ai-log/LEARNING.md` dan eng muhim 3–5 tasini tanlang va o'z so'zlaringiz bilan yozing.

1. **Manbani serverda tekshirish.** Model manbani o'ylab topishi mumkin, server buni to'xtatadi. Lekin manba borligi javob to'g'ri degani emas. (`app/answer.py`)
2. **Yangi savollar bilan tekshirish.** Avval 9/10, tuzatilgach 10/10. Halol raqam 9/10, chunki xatoni ko'rib tuzatdik (data leakage). (`eval/README.md`)
3. **Xotira va baza farqi.** Xotira dastur bilan o'chadi, baza alohida turadi. Neon'da sinaldi: server qayta ishga tushdi, hujjat joyida qoldi. (`feat/neon-uploads` branch'i)

## 6. AI bilan qanday ishladim
- Loyiha qanchaga tushdi: taxminan 15,7 soat (23–26-dekabr; 21–22-dekabr vaqti yozilmagan), token va AI obunasi narxi noma'lum, Gemini va hosting $0 (`ai-log/COSTS.md`)
- Promptlar soni: 69 (1.0.0 gacha), o'rtacha baho: 4,0 (birinchi kun) → 4,2 (oxirgi kun), umumiy 3,8 (`ai-log/PROGRESS.md`)
- Eng yaxshi promptlarim va nega:
  - **"AI'lar yaxshi javob beryapti, bizning modelimiz nima uchun kerak?"** Tayyor vositalarni o'zim sinab ko'rib, loyihamiz haqiqatan kerakmi, deb shubhalandim. Shu savoldan keyin asosiy farqimiz aniq bo'ldi: tashkilot uchun umumiy hujjatlar bazasi va o'lchangan sifat.
  - **"Telefonda dizayn juda noqulay, qulayroq qilish kerak. Variantlar ber, o'zgartiramiz. Hujjat yuklash va hujjatlar yuqorida katta bo'lib turibdi (...), savol va javob qismi esa juda kichkina."** Nima katta, nima kichik ekanini aniq aytdim, telefonimdan skrinshot yubordim va darrov kod emas, variantlar so'radim. Natijada 3 ta namunadan birini tanladim va telefonda chatga joy kengaydi. To'liq matni: `ai-log/sessions/2026-12-25.md`
- AI xato qilgan joy va men uni qanday topdim:
  - **Yuklash tugmasi yo'q edi.** Telefondagi hujjatlar oynasida AI uni unutgan, testlar ham sezmagan. Ishlatib ko'rib topdim.
  - **Telefonda chat juda kichik edi.** AI ro'yxat yopiq holatdagina tekshirgan, men esa haqiqiy telefonda ko'rdim.
  - **Ikkinchi fayl yuklanmadi.** Jonli saytda topdim. Ehtimoliy sabab: Google so'rovni rad etgan.

## 7. Qiyinchiliklar
**Google embedding so'rovlarini rad etdi (403), Word fayl yuklanmadi.** Yechim: 15 tagacha bo'lak qidiruvsiz modelga beriladi. 8 savoldan 7 tasi to'g'ri. 403 sababi hali noma'lum.

**Baza javob bermay qolsa, butun sayt sekinlashardi** (1.1.0 branch'ida). Buni mustaqil AI tekshiruvi topdi. Ulanishlar 5 taga cheklangach, sahifa 7,6 o'rniga 0,2 soniyada ochildi.

## 8. Keyingi qadam
Login va rollar (1.2.0) yoki frontend asoslari.
