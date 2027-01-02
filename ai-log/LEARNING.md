# Bilim bo'shliqlari jurnali (Learning log)

> AI siz so'ramagan texnik qaror qilganda yoki siz bilmagan narsa chiqqanda shu yerga yozadi.
> Bu fayl portfoliongizning eng qimmatli qismi: u nimani **o'rganganingizni** ko'rsatadi.
> `savol` buyrug'i bilan `needs review` mavzulari bo'yicha o'zingizni tekshiring.

<!-- Format:
## YYYY-MM-DD — <Mavzu> (masalan: SQLite va PostgreSQL)
- **Faza / stage:**
- **Qaror / vaziyat:** nima bo'ldi
- **Nega:** oddiy tilda tushuntirish
- **Muqobil:** nima tanlanmadi va qachon u yaxshiroq bo'lardi
- **Tekshiruv savoli:** ...
- **Holat:** needs review | understood
-->

## 2026-12-21 — Brainstormda nimaga e'tibor beriladi
- **Faza / stage:** 1
- **Qaror / vaziyat:** Texnologiya tanlashdan oldin muammo, foydalanuvchi, chegara va "tayyor" mezonini aniqlaymiz.
- **Nega:** Muammo noaniq bo'lsa, yaxshi yozilgan kod ham keraksiz narsa bo'lib chiqadi. Hujjatdagi xatoni tuzatish koddagidan arzon.
- **Muqobil:** Darrov kichik prototip qurish. Texnik jihatdan bo'lish-bo'lmasligi noma'lum bo'lganda yaxshiroq.
- **Tekshiruv savoli:** "Qaysi bazani ishlatamiz?" nega brainstorm savoli emas?
- **Javob (2026-12-21):** "U texnik yechim, shuning uchun 3-fazaga qoldiramiz." To'g'ri. Qo'shimcha: baza talabga qarab tanlanadi (masalan, fayllar 24 soatda o'chishi), talab esa brainstormda aniqlanadi.
- **Holat:** understood

## 2026-12-21 — Tadqiqotda manbaga qanday ishonish
- **Faza / stage:** 2
- **Qaror / vaziyat:** Narx va limitlar rasmiy sahifadan olindi; blogdagi raqamlar "ikkilamchi" deb belgilandi.
- **Nega:** Bloglar eskiradi va bir-biridan ko'chiradi. Masalan, Gemini bepul kunlik limiti turli saytlarda 20 dan 1 500 gacha yozilgan.
- **Muqobil:** Bitta blogga ishonish tezroq, lekin noto'g'ri raqam butun byudjet hisobini buzadi.
- **Tekshiruv savoli:** Nega embedding modelini umumiy test (Belebele) natijasi bilan emas, o'zimizning 40 savolda tanlaymiz?
- **Javob (2026-12-21):** "Umumiy test o'rtacha natijani ko'rsatadi, ko'pincha boshqa til va mavzuda; bizga o'z foydalanuvchilarimiz savolida to'g'ri javob kerak." To'g'ri. Aniqlik: Belebele'da o'zbekcha qism bor, asosiy farq mavzu va savol turida.
- **Holat:** understood

## 2026-12-21 — Bepul AI reja va maxfiylik
- **Faza / stage:** 2
- **Qaror / vaziyat:** Bepul Gemini rejasida yuborilgan ma'lumot mahsulotni yaxshilashga ishlatiladi, pullikda yo'q.
- **Nega:** Foydalanuvchi hujjatini bunday xizmatga yuborish uning roziligisiz ma'lumotni uchinchi tomonga berish bo'ladi.
- **Muqobil:** Namuna Bank kabi ochiq namuna hujjatlar uchun bepul reja muammo emas.
- **Tekshiruv savoli:** "Bepul" xizmat narxini kim, qanday to'laydi?
- **Holat:** needs review

## 2026-12-21 — O'z RAG tizimimiz va tayyor vosita (build vs buy)
- **Faza / stage:** 2
- **Qaror / vaziyat:** Dasturchi sinovda ChatGPT va NotebookLM yaxshi javob berganini ko'rib, "bizniki nega kerak?" deb so'radi.
- **Nega:** Biz ham tayyor LLM ishlatamiz, shuning uchun farq modelning aqlida emas: o'lchangan sifat, umumiy baza, nazorat va ulash imkoniyatida.
- **Muqobil:** Bir kishi va bir necha hujjat uchun tayyor vosita arzonroq va tezroq.
- **Tekshiruv savoli:** Qanday holatda mijozga "o'zimiz qurmaylik, NotebookLM oling" deb aytasiz?
- **Holat:** needs review

## 2026-12-23 — Qachon vektor baza kerak emas
- **Faza / stage:** 3
- **Qaror / vaziyat:** Vektorlar bazada emas, indeks faylida va server xotirasida turadi.
- **Nega:** 20 ga yaqin hujjat bir necha yuz bo'lak beradi, hammasini solishtirish juda tez. Bepul bazalar bir hafta ishlatilmasa to'xtaydi va portfolio sayti ishlamay qoladi.
- **Muqobil:** pgvector yoki Qdrant: hujjat juda ko'p, doimiy saqlanadigan yoki server bir nechta bo'lsa.
- **Tekshiruv savoli:** Foydalanuvchi hujjatlari bir yil saqlanishi kerak bo'lsa, bu qarorimiz nega ishlamay qoladi?
- **Holat:** needs review

## 2026-12-23 — Manbani modelga ishonmay, serverda tekshirish
- **Faza / stage:** 3
- **Qaror / vaziyat:** Model band `id` sini qaytaradi, server bu band haqiqatan topilganlar ichida borligini tekshiradi.
- **Nega:** LLM ishonchli ko'rinadigan, lekin mavjud bo'lmagan manbani yozishi mumkin. Kod bunday `id` ni o'tkazmaydi.
- **Muqobil:** Promptda "manbani o'ylab topma" deyish. Yordam beradi, lekin kafolat emas.
- **Tekshiruv savoli:** Manba haqiqiy bo'lsa, javob ham albatta to'g'rimi?
- **Javob (2026-12-23):** "Har doim ham emas: model noto'g'ri tushungan yoki manba eskirgan bo'lishi mumkin." To'g'ri. Qo'shimcha: qidiruv kerakli bandni topmay, o'xshashini topgan bo'lishi ham mumkin. Shuning uchun band topilishi va javob to'g'riligi alohida o'lchanadi.
- **Takrorlash (2027-01-02):** Band haqiqiy, lekin javob uni noto'g'ri aytsa-chi? "Yo'q, kod faqat band borligini tekshiradi, ma'nosini emas." To'g'ri. Xatoni foydalanuvchi asl band matnidan, biz esa test savollaridan bilamiz; test jonli saytdagi yangi savollarni qamramaydi.
- **Holat:** understood

## 2026-12-23 — Hujjatni bandlarga bo'lish (chunking)
- **Faza / stage:** 4 / 1-bosqich
- **Qaror / vaziyat:** Har band alohida bo'lak. Qidiruv uchun unga hujjat nomi va bo'lim sarlavhasi qo'shiladi.
- **Nega:** "Muddati 12 oy" degan bandning o'zidan nima haqida ekani bilinmaydi. Sarlavha bilan qidiruv uni topa oladi, manba esa aniq bandni ko'rsatadi.
- **Muqobil:** Har 500 belgida kesish. Oson, lekin qoidani o'rtasidan bo'ladi va band raqami yo'qoladi.
- **Tekshiruv savoli:** Butun hujjatni bitta bo'lak qilsak, manba ko'rsatishda nima yomonlashadi?
- **Holat:** needs review

## 2026-12-23 — Kalit so'z qidiruvi va embedding qidiruvi
- **Faza / stage:** 4 / 1-bosqich
- **Qaror / vaziyat:** Ruscha savolda gibrid qidiruv to'g'ri bandni yo'qotdi, embedding esa topdi. Hozircha embedding yoqildi.
- **Nega:** Kalit so'z qidiruvi faqat bir xil so'zni topadi: "перевод" va "o'tkazma" uning uchun boshqa-boshqa so'z. Embedding ma'noni solishtiradi.
- **Muqobil:** Gibrid. Aniq raqam va atamalarda foydali; kreditni erta yopish savolida aynan u kerakli bandni topdi.
- **Tekshiruv savoli:** 6 ta savolda embedding yaxshi chiqdi. Nega shu asosda yakuniy qaror qilmadik?
- **Javob (2026-12-23):** "6 ta savol xulosa uchun yetarli emas." To'g'ri. Qo'shimcha: 6 tadan bittasi o'zgarsa, natija 17 foizga sakraydi, 40 tadan bittasi esa 2,5 foizga.
- **Holat:** understood

## 2026-12-23 — Avval o'lchash, keyin sozlash
- **Faza / stage:** 4 / 2-bosqich
- **Qaror / vaziyat:** Ruscha savolga o'zbekcha javob berilganini ko'rdik, lekin promptni darrov tuzatmadik.
- **Nega:** Boshlang'ich natija (baseline) bo'lmasa, tuzatish yaxshiladimi yoki boshqa joyni buzdimi, bilib bo'lmaydi.
- **Muqobil:** Ko'ringan xatoni darrov tuzatish. Tez, lekin foydasini isbotlab bo'lmaydi.
- **Tekshiruv savoli:** Promptni shu 40 savolga qarab tuzataversak, natija 100% ga chiqishi mumkin. Nega bu raqamga ishonib bo'lmaydi?
- **Javob (2026-12-23):** "Overfitting muammosi kabi bo'lib qolishi mumkin." To'g'ri: prompt shu savollarga moslashadi, yangi savolda esa xato qiladi.
- **Holat:** understood

## 2026-12-23 — Yangi savollar bilan tekshirish (holdout)
- **Faza / stage:** 4 / 2-bosqich
- **Qaror / vaziyat:** Prompt tuzatilgach, u hech qachon ko'rmagan 10 savolda sinaldi. Natija 9/10: yangi xato (lotincha yozilgan ruscha javob) chiqdi.
- **Nega:** ML dagi train va test bo'linishi kabi: moslangan savoldagi natija haqiqiy sifatni oshirib ko'rsatadi.
- **Muqobil:** Faqat 40 savolga ishonish. 100% ko'rinadi, lekin yangi xato foydalanuvchida chiqadi.
- **Tekshiruv savoli:** H6 ni tuzatganimizdan keyin holdout natijasi 10/10 bo'ldi. Nega README da 9/10 ni ko'rsatamiz?
- **Javob (2026-12-23):** "Data leakage bo'lgan bo'lishi mumkin." To'g'ri: savoldagi xatoni ko'rib promptni tuzatdik, savol testdan o'rganish ma'lumotiga aylandi.
- **Holat:** understood

## 2026-12-24 — Ochiq endpointni himoyalash
- **Faza / stage:** 4 / 3-bosqich
- **Qaror / vaziyat:** Har savolda server avval so'rovlar sonini, keyin kirish kodini, keyin kunlik xarajatni tekshiradi. Model eng oxirida chaqiriladi.
- **Nega:** Pul va limit faqat modelga borilganda ketadi, shuning uchun arzon tekshiruvlar oldinda turadi.
- **Muqobil:** Tekshiruvni sahifadagi JavaScript'da qilish. Uni chetlab, API ga to'g'ridan-to'g'ri so'rov yuborish mumkin.
- **Tekshiruv savoli:** So'rovlar sonini nega kirish kodidan OLDIN tekshiramiz? Teskari bo'lsa, nima bo'lardi?
- **Holat:** needs review

## 2026-12-24 — Ma'lumot qayerda saqlanadi: brauzer yoki server
- **Faza / stage:** 4 / 3-bosqich
- **Qaror / vaziyat:** Savollar tarixi brauzerda (`localStorage`), umumiy statistika serverda, faqat sonlar.
- **Nega:** Saytda foydalanuvchi hisobi yo'q. Tarix serverda tursa, kim kimniki ekanini ajratib bo'lmaydi va savollar boshqalarga ko'rinib qoladi.
- **Muqobil:** Baza va login. Tarix hamma qurilmada ko'rinadi, lekin yangi qism va ko'proq mas'uliyat qo'shiladi.
- **Tekshiruv savoli:** Telefoningizda bergan savolingiz kompyuteringizdagi tarixda ko'rinadimi? Nega?
- **Holat:** needs review

## 2026-12-24 — Mustaqil tekshiruv va bir vaqtdagi so'rovlar
- **Faza / stage:** 4 / 3-bosqich
- **Qaror / vaziyat:** Yangi agent kodni tekshirib, 3 ta jiddiy muammo topdi. Biri: 40 ta sekin savol butun saytni to'xtatib qo'yardi.
- **Nega:** Server so'rovlarni cheklangan sondagi "ishchi"lar (thread) bilan bajaradi. Hammasi Google javobini kutsa, oddiy sahifani ochishga ham bo'sh ishchi qolmaydi. Endi savolga ko'pi bilan 5 tasi ajratiladi.
- **Muqobil:** Kattaroq server olish. Pul ketadi, muammo esa faqat kechikadi.
- **Tekshiruv savoli:** 6-savolga "kuting" deb navbatga qo'yish o'rniga nega darrov "band" deymiz?
- **Javob (2026-12-24):** "Sayt ochiq qolishi uchun, chunki sayt qotib qolishi mumkin." To'g'ri: navbatda kutgan savol ham ishchini (thread) band qiladi, ishchilar tugasa sahifa ham ochilmaydi.
- **Holat:** understood

## 2026-12-24 — PDF va Word: sahifa raqami qayerdan olinadi
- **Faza / stage:** 4 / 4-bosqich
- **Qaror / vaziyat:** PDF manbasida sahifa raqami, Word manbasida bo'lim nomi ko'rsatiladi (dasturchi tasdig'i kutilmoqda).
- **Nega:** PDF tayyor sahifalardan iborat. Word faylida esa matn oqimi saqlanadi, sahifalarga uni ochgan dastur bo'ladi: shrift yoki qog'oz o'lchami boshqa bo'lsa, sahifa ham boshqacha chiqadi.
- **Muqobil:** Word'ni avval PDF ga aylantirish. Buning uchun serverga og'ir dastur kerak, bepul 512 MB xotiraga to'g'ri kelmasligi mumkin.
- **Tekshiruv savoli:** Bir Word fayl sizda 10 sahifa, boshqa kompyuterda 11 sahifa chiqdi. Nega?
- **Holat:** needs review

## 2026-12-24 — Begona faylni xavfsiz o'qish
- **Faza / stage:** 4 / 4-bosqich
- **Qaror / vaziyat:** Yuklangan fayl asosiy serverda emas, alohida jarayonda (process) o'qiladi. Unga 30 soniya beriladi, API kalit berilmaydi.
- **Nega:** Kichik Word fayl ochilganda gigabaytlarga aylanishi ("zip bomb") yoki buzuq PDF dasturni qotirib qo'yishi mumkin. Alohida jarayon yiqilsa, sayt ishlayveradi.
- **Muqobil:** Faylni to'g'ridan-to'g'ri serverda o'qish. Kod qisqaroq, lekin bitta yomon fayl hammaga saytni to'xtatadi.
- **Tekshiruv savoli:** Fayl nomi "shartnoma.pdf" bo'lsa, uning haqiqatan PDF ekaniga ishonsa bo'ladimi? Nega?
- **Holat:** needs review

## 2026-12-24 — Mustaqil tekshiruv va "rad etish ham bepul emas"
- **Faza / stage:** 4 / 4-bosqich
- **Qaror / vaziyat:** Yuklash kodini uni yozmagan yangi agent tekshirdi. U 3 ta jiddiy muammo topdi, garchi hamma test o'tgan bo'lsa ham.
- **Nega:** Testni kod muallifi yozadi, shuning uchun u o'ylamagan holat testda ham yo'q. Masalan, juda uzun fayl to'g'ri rad etilardi, lekin rad etishning o'zi 44 soniya olardi.
- **Muqobil:** Faqat o'z testlarimizga ishonish. Tezroq, lekin bu muammolar jonli saytda chiqardi.
- **Tekshiruv savoli:** Hamma test o'tsa, kod xavfsiz degani bo'ladimi? Nega?
- **Holat:** needs review

## 2026-12-24 — Promptga ishonma, natijani kod bilan tekshir
- **Faza / stage:** 4 / 4-bosqich
- **Qaror / vaziyat:** Modelga "faqat bitta tilda yoz" deyilgan edi, lekin u ba'zan boshqa tildagi so'zni qoldirardi. Endi kod javobni tekshiradi va kerak bo'lsa qayta yozdiradi.
- **Nega:** Prompt iltimos, kafolat emas. Kod esa har safar bir xil ishlaydi. Xuddi shu usul bilan manbalar ham tekshiriladi.
- **Muqobil:** Promptni yana kuchaytirish. Arzon, lekin xato kamayadi, yo'qolmaydi.
- **Tekshiruv savoli:** Eski test 40/40 ko'rsatgan, lekin aralash javoblar bor edi. Test nega buni sezmagan?
- **Holat:** understood (2027-01-02; savol: promptda aytilgan bo'lsa ham, nega kod bilan tekshiramiz? Dasturchi: "prompt buyruq, kod esa nazorat")

## 2026-12-24 — Teg nima uchun kerak
- **Faza / stage:** 4 / 4-bosqich
- **Qaror / vaziyat:** Har versiyaga teg qo'yiladi (`v0.4.0`).
- **Nega:** Teg bitta commitga doimiy nom beradi. Orqaga qaytarish kerak bo'lsa, "ishlagan versiya"ni commitlar orasidan qidirmaymiz.
- **Muqobil:** Faqat commit. Texnik jihatdan yetadi, lekin qaysi biri chiqarilgan versiya ekani ko'rinmaydi.
- **Tekshiruv savoli:** Nega har versiyaga teg qo'yamiz, commitning o'zi yetmaydimi?
- **Holat:** understood (dasturchi: "teg unga ishora qiladi, ya'ni commitga nom bergandek")

## 2026-12-25 — Qidiruv qachon kerak emas
- **Faza / stage:** 4 / 0.4.2
- **Qaror / vaziyat:** Yuklangan hujjatlarda jami 15 tagacha bo'lak bo'lsa, hammasi javob modeliga beriladi, qidiruv ishlatilmaydi.
- **Nega:** Qidiruv ko'p matndan keraklisini ajratadi. Matn oz bo'lsa, ajratadigan narsa yo'q, qidiruv esa yana bitta tashqi xizmatga bog'lab qo'yadi. U rad etsa, hammasi to'xtaydi.
- **Muqobil:** Vektorlarni oldindan hisoblab saqlash. Hujjat ko'p bo'lsa shu to'g'ri, lekin har savolga baribir embedding kerak.
- **Tekshiruv savoli:** Nega Namuna Bank uchun ham shunday qilib, hamma hujjatni modelga bermaymiz?
- **Holat:** understood (2026-12-30; dasturchi: "hujjatlar ko'p, hammasini yuborsak limit tez tugaydi")

## 2026-12-25 — Bitta HTML, ikki xil ko'rinish (responsive dizayn)
- **Faza / stage:** 4 / 0.5.0
- **Qaror / vaziyat:** Telefon uchun alohida sahifa yozilmadi. HTML bitta, joylashuvni CSS `@media (max-width: 52rem)` qoidasi o'zgartiradi.
- **Nega:** Ikki sahifa bo'lsa, har o'zgarishni ikki joyda qilish kerak va biri esdan chiqadi.
- **Muqobil:** Alohida mobil sahifa yoki ilova. Telefonda butunlay boshqa vazifa bajarilsa, shu to'g'ri bo'ladi.
- **Tekshiruv savoli:** Avvalgi dizayn ham telefonga moslangan edi va testlar o'tgan edi. Nega noqulayligi faqat haqiqiy telefonda bilindi?
- **Holat:** needs review

## 2026-12-25 — Xavfsiz standart sozlama (safe default)
- **Faza / stage:** 4 / 0.5.0
- **Qaror / vaziyat:** O'z faylini yuklash `UPLOADS=free` yozilgandagina ochiladi. Yozilmasa yoki xato yozilsa, faqat namuna fayllar qoladi.
- **Nega:** Sozlamani unutish yoki imlo xatosi odamlarning matnini Google'ga ochib qo'ymasligi kerak. Xavfli holatni egasi ataylab yoqadi.
- **Muqobil:** Hammasi ochiq turib, xavflisini egasi o'chiradi. Unutilsa, zarar ko'riladi.
- **Tekshiruv savoli:** Serverda `UPLOADS=fre` deb xato yozilsa nima bo'ladi va nega shunday qildik?
- **Holat:** needs review

## 2026-12-26 — Ma'lumot xotirada yoki bazada
- **Faza / stage:** 4 / 1.1.0
- **Qaror / vaziyat:** Yuklangan hujjatlar server xotirasidan Neon PostgreSQL bazasiga o'tdi.
- **Nega:** Xotira dastur bilan birga yo'qoladi, baza esa alohida serverda turadi. Bepul Render uxlaganda ham dastur to'xtaydi.
- **Muqobil:** Xotirada qoldirish: tez va sodda, lekin qayta ishga tushganda hammasi yo'qoladi.
- **Tekshiruv savoli:** Nega hujjat egasini cookie'ning o'zi bilan emas, uning hash'i bilan saqlaymiz?
- **Holat:** understood (2027-01-02; dasturchi: "xesh cookie'ni himoya qiladi, lekin hujjat matni bazada ochiq turadi")

## 2026-12-26 — Yashirish va o'chirish bir narsa emas
- **Faza / stage:** 4 / 1.1.0
- **Qaror / vaziyat:** Muddati o'tgan hujjat so'rovdagi `expires_at` sharti bilan darhol yashiriladi, keyin alohida o'chiriladi.
- **Nega:** O'chirish uchun server uyg'oq bo'lishi kerak. Faqat o'chirishga tayansak, server uxlaganda eski hujjat keyin ko'rinib qolardi.
- **Muqobil:** Faqat jadval bo'yicha o'chirish: kechiksa, muddati o'tgan hujjat ko'rinadi.
- **Tekshiruv savoli:** Nega `/health` bazaga murojaat qilmasligi kerak?
- **Holat:** understood (2026-12-30, ishora bilan; savol: muddati o'tgan, lekin hali o'chmagan hujjat nega ko'rinmaydi? Dasturchi: "faqat muddati tugamagan hujjatlarni ber")
