# Arxitektura

> Faza 3, dasturchi 2026-12-23 da tasdiqladi. Savol-javob 0.1.0 da, sahifa va cheklovlar 3-bosqichda qurildi, hujjat yuklash 0.4.0 da qo'shildi. Tanlovlar sababi `decisions.md` da, faktlar `RESEARCH.md` da.
> Sonlar (**ASSUMPTION**) testda yoki deployda tekshiriladi.

## 1. Umumiy ko'rinish
```mermaid
flowchart LR
  subgraph Oldindan["Oldindan, bir marta"]
    Docs[Namuna Bank hujjatlari] --> Chunk[Bandlarga bo'lish] --> EmbD[Embedding] --> Index[(Indeks fayli)]
  end
  User[Foydalanuvchi] --> Page[HTML sahifa] --> API[FastAPI]
  API --> Limit[So'rov va xarajat cheklovi] --> Search[Qidiruv: embedding + kalit so'z]
  Index --> Search
  Upload[(Yuklangan hujjatlar, Neon PostgreSQL)] --> Search
  Search --> LLM[Gemini: javob yozish] --> Check[Manbani tekshirish] --> Page
```

## 2. Stack
| Qatlam | Texnologiya | Nega |
|---|---|---|
| Frontend | Bitta HTML sahifa, CSS va JavaScript | Build bosqichi yo'q, FastAPI o'zi tarqatadi |
| Backend | Python, FastAPI | Cheklovlar serverda turadi; dasturchi backendni o'rganadi |
| LLM | `gemini-3.5-flash-lite` (sozlamada almashtiriladi) | Bepul rejasi bor, pullikda arzon |
| Embedding | `gemini-embedding-2`, 768 o'lcham | Shu kalit bilan ishlaydi |
| Saqlash | Namuna Bank: indeks fayli. Yuklangan hujjatlar: Neon PostgreSQL + pgvector (`DATABASE_URL` bo'lmasa, server xotirasi) | Server qayta ishga tushsa ham yuklangan hujjat yo'qolmaydi |
| Hosting | Render, bepul reja | Python server uchun mos, git orqali deploy |
| Auth | Foydalanuvchi hisobi yo'q, bitta umumiy kirish kodi (bepul Gemini davrida) | 1-versiya doirasidan tashqari; yuklangan fayl tasodifiy sessiya kaliti bilan ajratiladi |
| Test | pytest, GitHub Actions | Test o'tmasa deploy bo'lmaydi |

## 3. Ma'lumotlar modeli
- **Hujjat:** `id`, nomi, tili, kuchga kirgan sanasi, egasi (`namuna` yoki sessiya kaliti).
- **Bo'lak (chunk):** `id`, `hujjat_id`, band raqami yoki sahifa, sarlavha, matn, embedding.
- **Sessiya:** tasodifiy kalit (cookie), yuklangan hujjatlari, tugash vaqti.
- **So'rov yozuvi:** vaqt, model, prompt versiyasi, tokenlar, narx, davomiyligi, holati. **Savol matni yozilmaydi**, chunki unda shaxsiy ma'lumot bo'lishi mumkin.

### Baza jadvallari (`app/database.py`)
```mermaid
erDiagram
  documents ||--o{ passages : "o'chsa, bo'laklari ham o'chadi"
  documents {
    text id PK
    text owner_hash "cookie'ning SHA-256 hash'i"
    text title
    text size "8 sahifa"
    timestamptz expires_at "yuklangan vaqt + 24 soat"
  }
  passages {
    text document_id PK, FK
    integer number PK
    text section
    text place "4-sahifa"
    text text
    vector embedding "768 o'lcham, kichik faylda bo'sh"
  }
```
Jadvallarni server birinchi murojaatda o'zi yaratadi. Bazada asl fayl ham, cookie'ning o'zi ham yo'q.

## 4. Asosiy oqimlar

### Savol-javob
1. Server so'rovlar sonini, kirish kodini, savol uzunligini va kunlik xarajatni tekshiradi. So'rovlar soni koddan oldin tekshiriladi, shunda kodni tez-tez urinib topib bo'lmaydi.
2. Savol embeddingga aylantiriladi. Eng yaqin 5 ta band olinadi. Kalit so'z (BM25) va gibrid qidiruv ham yozilgan, lekin testda yutqazgani uchun yoqilmagan. Yuklangan hujjatlarda jami 15 tagacha bo'lak bo'lsa, bu qadam bo'lmaydi: hamma bo'lak modelga beriladi (`FEW_PASSAGES`).
3. Model savol, javob tili (uni server aniqlaydi) va shu bandlarni oladi, belgilangan shaklda qaytaradi: holat (`answered`, `not_found`, `conflict`), matn va band `id` lari.
4. **Server qaytgan `id` larni tekshiradi:** topilgan bandlar ichida yo'q manba ko'rsatilmaydi. Haqiqiy manba qolmasa, javob o'rniga "topilmadi" chiqadi.
5. Sahifa javobni va manbalarni ko'rsatadi; manba bosilsa, bandning asl matni ochiladi.

Tekshiruv manba haqiqatan mavjudligini kafolatlaydi, lekin javob unga to'liq mosligini emas. Moslik 40 savolli testda o'lchanadi.

### Hujjat yuklash (jonli saytda sozlamasiz faqat `documents/namuna-fayllar`; o'z fayli `UPLOADS=free` yoki `UPLOADS=paid` bilan)
1. Foydalanuvchi ogohlantirishni o'qib, rozilik beradi. Rozilikni server ham tekshiradi.
2. Server turi, soni (5 tagacha) va hajmini (10 MB gacha) tekshiradi, matnni alohida jarayonda oladi (`app/extract.py`: `pypdf`, `python-docx`; vaqt va xotira chegarasi bor, API kalit berilmaydi). Matn 81 000 belgidan oshsa, o'qish darhol to'xtaydi. Server bir vaqtda bitta faylni qabul qiladi va o'qiydi, bir odam kuniga 30 ta fayl yuklay oladi. Asl fayl saqlanmaydi.
3. Matn raqamli band, topilmasa sahifa, sarlavha yoki xatboshi bo'yicha bo'linadi (`app/uploads.py`); bo'lak va embeddinglar bazaga yoziladi (namuna va 15 tagacha bo'lakli faylniki faqat qidiruv kerak bo'lganda hisoblanadi). PDF manbasida sahifa, Word'da bo'lim nomi ko'rsatiladi. Savol faqat tanlangan to'plamdan qidiriladi.
   Egasi tasodifiy kalitli cookie bilan aniqlanadi (`HttpOnly`, `SameSite=Strict`).
4. Har so'rovda egasi va muddat tekshiriladi: begona yoki muddati o'tgan hujjat bazadan chiqmaydi. 24 soatdan keyin hujjat darhol ko'rinmay qoladi, bazadan esa server ishga tushganda va har soatda o'chiriladi. Render uxlab qolsa, `.github/workflows/wake.yml` saytni uyg'otadi: jadvalda har soat, amalda taxminan 5 soatda bir.
5. Katta fayldan qidiruvni pgvector bajaradi (`<=>`, to'liq qidiruv). Bir odamda ko'pi bilan 450 bo'lak bor, shuning uchun vektor indeksi yo'q.
6. Baza javob bermasa, faqat yuklangan hujjatlar ishlamaydi (`503`), Namuna Bank ishlayveradi. Bazani bir vaqtda ko'pi bilan 5 ta so'rov kutadi, shunda sekin baza butun saytni to'xtatmaydi. `/health` bazaga murojaat qilmaydi, aks holda bepul baza uxlamay, oylik soati tugaydi.

### Sifat testi
`eval/` skripti 40 savolni o'tkazadi va quyidagilarni alohida yozadi: to'g'ri band birinchi 5 tada bormi, javob to'g'rimi, "topilmadi" to'g'ri aytildimi, narx va vaqt.
Qidiruvning uch turi (embedding, kalit so'z, ikkalasi) va "hamma hujjatni promptga berish" usuli solishtiriladi.

### Tarix va kunlik statistika
- **Tarix** brauzerda (`localStorage`) saqlanadi, 100 tagacha savol. Eski savol ochilsa, saqlangan javob ko'rsatiladi, model qayta chaqirilmaydi.
- **Statistika** serverda, xotirada: bugungi (Toshkent vaqti) savollar soni, holati va keltirilgan hujjat va bandlar. Savol matni saqlanmaydi. Server qayta ishga tushsa yoki uxlasa, nolga qaytadi.

## 5. Xavfsizlik va xarajat
- `GEMINI_API_KEY` faqat serverda, `.env` yoki Render sozlamasida. Brauzerga chiqmaydi.
- Hujjat matni promptda alohida ajratiladi va "bu ma'lumot, buyruq emas" deb belgilanadi. Test to'plamida buyruq yashirilgan hujjat ham bo'ladi.
- Sahifa javob va hujjat matnini HTML sifatida emas, oddiy matn sifatida chiqaradi (XSS dan himoya).
- Sahifa faqat o'z serveridan skript yuklaydi (Content-Security-Policy), shuning uchun begona skript ishlamaydi.
- Cheklov: bir IP dan daqiqasiga 10 ta, hammadan jami 60 ta savol; savol 500 belgigacha.
- Kirish kodi `ACCESS_CODE` sozlamasida, kodda va repoda yo'q. Render'da u unutilsa, server ishga tushmaydi; sayt kodsiz faqat `PUBLIC_ACCESS=true` bilan ochiladi.
- Bir vaqtda ko'pi bilan 5 ta savolga javob yoziladi, qolganiga darrov "band" deyiladi. Google 20 soniyada javob bermasa, so'rov to'xtatiladi. Shunda sekin javoblar butun saytni to'xtatib qo'ymaydi.
- Javob ko'pi bilan 2000 token: bitta savol narxi cheklangan.
- Kunlik limit: $0,30, taxminan 600 savol (`DAILY_BUDGET_USD`). Limit tugasa, model chaqirilmaydi va foydalanuvchiga xabar chiqadi.
- **Zaif joy:** hisoblagich xotirada, server qayta ishga tushsa nolga qaytadi. Bepul rejada pul yechilmaydi. Pullik rejani yoqishdan oldin Google tomonidagi xarajat chegarasi yoki doimiy hisoblagich kerak (`OPEN_QUESTIONS.md`, 13).
- Bepul rejada savollar ham Google mahsulotini yaxshilashga ishlatiladi. Sahifada "savolingiz Google xizmatiga yuboriladi, shaxsiy ma'lumot yozmang" deb yoziladi.

## 6. Papkalar tuzilmasi (reja)
```text
app/
  main.py          # FastAPI: sahifa, /api/ask, /api/documents, /health
  chunking.py      # hujjatni bandlarga bo'lish
  search.py        # embedding + BM25 qidiruv
  uploads.py       # faylni o'qish, bo'laklash, xotirada saqlash
  database.py      # yuklangan hujjatlarni PostgreSQL'da saqlash va qidirish
  build_index.py   # indeksni qayta hisoblash (hujjat o'zgarganda)
  llm.py           # Gemini bilan ishlash; boshqa xizmatga almashtirish shu yerda
  answer.py        # oqim va manbani tekshirish
  limits.py        # so'rov va xarajat cheklovi
  stats.py         # kunlik statistika (savol matnisiz)
  static/          # HTML, CSS, JavaScript; texts.js: sahifa matnlarining ruscha va inglizchasi
prompts/           # versiyalangan promptlar
documents/namuna-bank/   # o'ylab topilgan namuna hujjatlar
index/             # tayyor indeks; server ishga tushganda qayta hisoblanmaydi
eval/              # 40 savol, skript, natijalar
tests/             # pytest
```
