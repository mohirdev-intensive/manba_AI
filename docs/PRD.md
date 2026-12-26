# PRD — manba_AI

> Nima va nega quramiz. Qanday quramiz: `ARCHITECTURE.md`.
> Buyurtmachi o'ylab topilgan, uni AI o'ynaydi: `inputs/01-buyurtmachi-xati.md`. Hali tasdiqlanmagan joylar **ASSUMPTION** deb belgilangan.

- **Versiya:** 0.5 · **Sana:** 2026-12-24 · **Holat:** 0.1 dasturchi tasdiqlagan (2026-12-21); 0.2 da asosiy farq qo'shildi (2026-12-22); 0.3 da texnik yo'nalish va undan kelib chiqqan cheklovlar qo'shildi (2026-12-23); 0.4 da savollar tarixi va kunlik statistika qo'shildi (2026-12-24); 0.5 da hujjat yuklash 1-versiyaning asosiy qismi bo'ldi, login keyingi versiyaga o'tdi, uch qismli sahifa qo'shildi (dasturchi, 2026-12-24)

## 1. Muammo
Kerakli javob ko'pincha uzun va ko'p hujjatlar ichida bo'ladi. Uni qo'lda qidirish sekin, oddiy AI chat esa
manbasiz javob beradi yoki o'ylab topadi, shuning uchun unga tekshirmasdan ishonib bo'lmaydi.

Misol (Namuna Bank): mijoz liniyada kutib turganda yangi operator javobni o'nlab qoidadan qidiradi, ikki operator
bir savolga ikki xil javob beradi, noto'g'ri javob esa qimmatga tushadi.

## 2. Maqsad va muvaffaqiyat mezonlari
**Asosiy farq (0.2 da qo'shildi):** bir kishi bir necha hujjat bilan ishlasa, ChatGPT yoki NotebookLM yetadi
(sinov: `RESEARCH.md`). manba_AI **tashkilot** uchun: ko'p xodim bitta umumiy hujjatlar bazasidan javob oladi,
sifati o'lchangan va ochiq yozilgan, zid hujjatlarda xatti-harakat bir xil, model, narx va ulash nazorat ostida.
Fayl yuklash tizim har qanday sohada ishlashini ko'rsatadi.

Foydalanuvchi o'z hujjatlari bo'yicha oddiy so'zlar bilan savol beradi va qisqa, manbasini tekshirsa bo'ladigan javob oladi.

| Ko'rsatkich | Maqsad | Qanday o'lchanadi |
|---|---|---|
| To'g'ri band topilishi | kamida 90% | Namuna Bank, 40 savolli test |
| Javob to'g'riligi | kamida 85% | shu test; to'g'ri javoblarni dasturchi tekshirgan |
| Javob vaqti | odatda 10 soniyagacha | shu testda |

Bular maqsad, natija emas. O'lchangan raqam past chiqsa, o'shasi yoziladi.

## 3. Foydalanuvchilar (personas)
| Rol | Kim | Asosiy ehtiyoj |
|---|---|---|
| Hujjat egasi | Istalgan sohadagi odam, o'z hujjatlari bor | Hujjatini yuklab, tez va ishonchli javob olish |
| Operator (namuna) | Namuna Bank aloqa markazining yangi xodimi | Mijoz kutayotganda qoidani bandi bilan topish |
| Birinchi marta kirgan odam | Loyihani ko'rayotgan tekshiruvchi yoki ish beruvchi | Hujjat qidirmasdan darrov sinab ko'rish |

## 4. Asosiy foydalanish ssenariylari (user stories)
- Men hujjat egasi sifatida fayl yuklab savol bermoqchiman, chunki hammasini o'qib chiqishga vaqtim yo'q.
- Men operator sifatida javob yonida hujjat nomi va bandini ko'rmoqchiman, chunki mijozga aniq gapirishim kerak.
- Men operator sifatida javob yo'qligini ochiq bilmoqchiman, chunki noto'g'ri va'da qimmatga tushadi.
- Men birinchi marta kirgan odam sifatida tayyor namunada sinab ko'rmoqchiman, chunki qo'limda hujjat yo'q.

## 5. Funksional talablar
| ID | Talab | Muhimlik |
|---|---|---|
| F1 | Hujjatlar bo'yicha o'zbekcha, ruscha va inglizcha savolga shu tilda qisqa javob | Must |
| F2 | Har javobda hujjat nomi va bandi; bosilsa asl matn ochiladi | Must |
| F3 | Javob hujjatda bo'lmasa, "topilmadi" deydi, taxmin qilmaydi | Must |
| F4 | Ikki hujjat bir-biriga zid bo'lsa, shuni aytadi va ikkala manbani ko'rsatadi | Must |
| F5 | Namuna Bank hujjatlari (15-20 ta) birinchi ekranda tayyor turadi | Must |
| F6 | 40 savolli sifat testi: band topilishi va javob to'g'riligi alohida o'lchanadi | Must |
| F6a | Shu 40 savol "hamma hujjatni birdan promptga berish" usulida ham sinaladi; to'g'rilik, narx va vaqt RAG bilan yonma-yon ko'rsatiladi | Should |
| F7 | Har savolning tokeni va narxi yoziladi, kunlik limit bor | Must |
| F8 | Promptlar alohida, versiyalangan faylda; o'zgarsa, sifat testi qayta ishlaydi | Must |
| F9 | Hujjat yuklash: PDF, Word, matn; 5 tagacha fayl, har biri 10 MB va taxminan 30 betgacha (bepul Gemini chegarasi; server xotirasida hali sinalmagan). Jonli saytda faqat pullik AI rejasida yoqiladi | Must |
| F10 | Yuklangan fayl faqat egasiga ko'rinadi va 24 soat saqlanadi. 1.1.0 dan server qayta ishga tushsa ham yo'qolmaydi: matni bazada turadi, asl fayl saqlanmaydi (sahifada yoziladi) | Must, F9 bilan birga |
| F11 | Yuklashdan oldin "matn tashqi AI xizmatiga yuboriladi, maxfiy hujjat yuklamang" ogohlantirishi va rozilik belgisi | Must, F9 bilan birga |
| F16 | Uch qismli sahifa: chapda hujjatlar va ularning holati (o'qilmoqda, tayyor, xato), o'rtada chat, o'ngda manba oynasi, faqat "Manbalar" bosilganda ochiladi va strelka bilan yopiladi. Telefonda bitta ustun | Must |
| F17 | Manbada PDF uchun sahifa raqami va belgilangan matn. **ASSUMPTION:** Word va matn faylida sahifa raqami saqlanmaydi, shuning uchun bo'lim nomi ko'rsatiladi | Must, F9 bilan birga |
| F18 | **ASSUMPTION:** foydalanuvchi hujjatlari va Namuna Bank alohida to'plam, savol faqat tanlangan to'plamga beriladi | Must, F9 bilan birga |
| F11a | Asosiy ekranda "savolingiz Google xizmatiga yuboriladi, shaxsiy ma'lumot yozmang" yozuvi | Must |
| F13 | Savollar tarixi: foydalanuvchining o'z savollari va javoblari, faqat uning brauzerida (dasturchi qo'shdi, 2026-12-24) | Should |
| F14 | Kunlik statistika: bugun qaysi hujjat va band bo'yicha ko'p savol berildi, nechta savolga javob topilmadi (dasturchi qo'shdi, 2026-12-24) | Should |
| F15 | Login: xodim o'z hisobi bilan kiradi va faqat o'z tarixini ko'radi; admin statistikani va javobi topilmagan savollarni ismsiz ko'radi (dasturchi, 2026-12-24) | Keyingi versiya |
| F12 | Javobga foydali/foydasiz bahosi | Could |

Login (F15) keyingi versiyada. Vaqt yetmasa, avval F12, keyin yuklashda Word (F9 ning bir qismi) qisqartiriladi. PDF yuklash qoladi: bu asosiy g'oya.

## 6. Nofunksional talablar
- **Umumiylik:** kod, prompt va interfeysda sohaga xos so'z bo'lmaydi.
- **Xavfsizlik:** hujjat ichidagi matn buyruq emas, ma'lumot; ochiq sahifada so'rovlar soni cheklanadi; kalitlar kodda turmaydi.
- **Byudjet:** iloji boricha bepul; pullik xizmat faqat dasturchi roziligi bilan.
- **Qurilma:** telefon va kompyuterda ishlaydi.
- **Interfeys tili:** o'zbekcha.
- **Muddat:** 2026-12-27 (dasturchi tasdiqlagan).

## 7. Doiradan tashqari (Out of scope)
Skaner qilingan PDF, login va hisoblar (keyingi versiyada, F15), hujjatlarni doimiy saqlash, bank mijozi uchun chat, ovoz, CRM bilan ulash,
moliyaviy maslahat, haqiqiy bank hujjatlari yoki mijozlarning shaxsiy ma'lumoti.

## 8. Ekranlar / sahifalar ro'yxati
1. **Asosiy ekran:** chapda "+ Hujjat yuklash" va hujjatlar holati, o'rtada chat, o'ngda manba oynasi. Birinchi kirganda Namuna Bank tanlangan.
2. **Manba oynasi:** hujjatning asl matni, sahifa yoki band raqami, kerakli joy ajratib ko'rsatilgan. Telefonda javobdan ochiladi.
3. **Yuklash oynasi:** ogohlantirish, rozilik belgisi, fayl tanlash, cheklovlar.

## 9. Texnik yo'nalish
FastAPI va bitta HTML sahifa, Gemini (embedding va javob), Render. Baza yo'q. Batafsil: `ARCHITECTURE.md`, ish tartibi: `STAGES.md`, sabablari: `decisions.md`.

## 10. Xavf va taxminlar
| Xavf | Nima qilamiz |
|---|---|
| Muddat juda qisqa | Ish tartibi: savol-javob va manba → sifat testi → jonli sayt → yuklash → topshirish; login keyingi versiyada |
| Namuna hujjatlar va test savollarini AI yozadi, natija sun'iy yaxshi chiqishi mumkin | To'g'ri javoblarni dasturchi tekshiradi; README da shu cheklov ochiq yoziladi |
| Sifat faqat bank namunasida o'lchanadi | README da boshqa hujjatlarda natija boshqacha bo'lishi mumkinligi yoziladi |
| O'zbekcha matnda qidiruv sifati past bo'lishi mumkin | Uch xil qidiruv 40 savolda solishtiriladi (2-bosqich) |
| Ochiq sayt xarajatni oshirib yuborishi mumkin | Kunlik limit va so'rovlar cheklovi |
