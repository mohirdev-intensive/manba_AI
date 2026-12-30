<h1 align="center">manba_AI</h1>

<p align="center">
  O'zingiz yuklagan yoki tashkilot hujjatlari bo'yicha savollarga javob beradigan va har javobning manbasini ko'rsatadigan AI yordamchi.<br>
  <sub>Versiya 1.1.0 · veb · Python, FastAPI, PostgreSQL, Gemini</sub>
</p>

<p align="center"><a href="https://manba-ai.onrender.com"><b>Jonli sayt</b></a> · <a href="#2-qism-dasturchilar-uchun">Dasturchilar uchun</a> · <a href="CHANGELOG.md">O'zgarishlar</a></p>

> Namuna hujjatlarini hamma ko'ra oladi, savol berish va fayl yuklash uchun kirish kodi kerak. Sayt 15 daqiqa ishlatilmasa uxlaydi, birinchi ochilishi 1 daqiqacha olishi mumkin.

# 1-qism: mahsulot

## Muammo

Kerakli qoida ko'pincha o'nlab hujjat ichida bo'ladi. Mijoz liniyada kutib turganda yangi operator uni qo'lda qidiradi,
ikki operator bir savolga ikki xil javob berishi mumkin. Oddiy AI chat esa manbasiz javob berishi yoki o'ylab topishi mumkin.

manba_AI faqat berilgan hujjatlardan javob beradi, hujjat nomi va aniq joyini ko'rsatadi. Javob hujjatda bo'lmasa,
"topilmadi" deydi, hujjatlar bir-biriga zid bo'lsa, shuni aytadi.

## Javob va uning manbasi

<img src="docs/readme/javob.jpg" alt="Yuklangan ikki hujjat bir-biriga zid bo'lgan savolga javob va ikkala manba" width="100%">

"Manbalar" bosilsa, o'ngda hujjat nomi, sahifasi yoki bo'limi va asl matni ochiladi. Rasmda yuklangan ikki fayl turli vaqt aytgan: tizim bittasini tanlamaydi, ikkalasini ko'rsatadi. Fayllar o'ylab topilgan.

## O'z hujjatingizni yuklash

<img src="docs/readme/yuklash.jpg" alt="Hujjat yuklash oynasi: o'z faylingiz, Google haqidagi ogohlantirish, rozilik belgisi va ikkita namuna fayl" width="80%">

PDF, Word (.docx) yoki matn fayli: 5 tagacha, har biri 10 MB va taxminan 30 betgacha. Skaner qilingan rasm o'qilmaydi. Tayyor ikkita namuna fayl bilan ham sinash mumkin.

**Maxfiy yoki shaxsiy hujjat yuklamang.** Sayt bepul Gemini rejasida ishlaydi: Google matndan foydalanishi va uni odamlar o'qishi mumkin. Shuning uchun yuklashdan oldin rozilik so'raladi. Saytning o'zida hujjatni faqat yuklagan odam ko'radi. Asl fayl saqlanmaydi, uning matni ma'lumotlar bazasida (Neon) 24 soat turadi va keyin o'chiriladi.

## Telefonda va uch tilda

<img src="docs/readme/telefon.jpg" alt="Shu javobning telefon o'lchamidagi ko'rinishi" width="300">

Hujjatlar ro'yxati tepadagi qatordan ochiladi, fayl shu yerdan yoki savol yonidagi **+** bilan yuklanadi. Sahifa tili (o'zbek, rus, ingliz) va tungi rejim o'ng yuqorida. Savol ham shu uch tilda yoziladi, javob savol tilida keladi. Savollar tarixi faqat shu brauzerda saqlanadi.

## Qanchalik to'g'ri javob beradi

| Test | To'g'ri javob |
|---|---|
| Namuna Bank bo'yicha 40 savol | 39 (bittasida bepul reja chegarasi tufayli javob kelmadi) |
| Yangi 10 ta inglizcha savol | 10 |
| Ikkita namuna fayl bo'yicha 8 savol | 7 (bittasida valyuta nomi xato) |

O'lchangan sana: 2026-12-24 va 2026-12-25. Hujjat va savollarni AI yozgan, shuning uchun haqiqiy hujjatlarda natija pastroq bo'lishi mumkin: [natijalar va cheklovlar](eval/README.md).

## Nimasi bilan farq qiladi

Bir kishi va bir necha hujjat uchun ChatGPT yoki NotebookLM yetadi: buni o'zimiz [sinab ko'rdik](docs/RESEARCH.md).
Bu loyihada aniq joyi ko'rsatilgan manba, zidlikni aytish, o'lchanadigan sifat va nazorat qilinadigan narx bor.

## Hozirgi cheklovlar

- Har savol alohida tushuniladi, oldingi savol eslab qolinmaydi.
- Foydalanuvchi hisobi (login) yo'q, hamma bitta kirish kodi bilan kiradi.
- Yuklangan hujjat 24 soatdan keyin darhol ko'rinmay qoladi, bazadan esa keyinroq, odatda bir necha soat ichida o'chiriladi (sayt uxlab yotgan bo'lsa, uni GitHub taxminan 5 soatda bir uyg'otyapti). Neon o'chirilgan ma'lumotni 6 soatgacha tiklay oladi.
- Ruscha javobda "сум" o'rniga ba'zan "сом" chiqadi.

"Namuna Bank" va buyurtmachi **o'ylab topilgan**, faqat test va namoyish uchun. Haqiqiy bank hujjatlari ishlatilmaydi.

# 2-qism: dasturchilar uchun

## Qanday ishlaydi

```mermaid
flowchart LR
  Q[Savol] --> L[Kirish kodi va cheklovlar] --> S[Eng yaqin 5 ta band]
  D[(Hujjatlar)] --> S
  S --> G[Gemini javob yozadi] --> C[Server manbani tekshiradi] --> A[Javob va manbalar]
```

Bu usul RAG deyiladi: model butun hujjatni emas, savolga yaqin bandlarni oladi. Yuklangan hujjatlar kichik bo'lsa (jami 15 tagacha bo'lak), qidiruvsiz hammasi beriladi. Model ko'rsatgan manba berilgan bandlar ichida bo'lmasa, u chiqarilmaydi; birorta ham haqiqiy manba qolmasa, javob o'rniga "topilmadi" chiqadi.

| Joyi | Vazifasi |
|---|---|
| `app/main.py` | API va sahifani tarqatish |
| `app/chunking.py`, `app/search.py`, `app/answer.py` | Bandlarga bo'lish, qidiruv, javob va manbani tekshirish |
| `app/uploads.py`, `app/extract.py` | Yuklangan fayl; matni alohida jarayonda o'qiladi |
| `app/database.py` | Yuklangan hujjatlar PostgreSQL'da: saqlash, qidirish, muddatida o'chirish |
| `app/limits.py` | So'rovlar soni va kunlik xarajat chegarasi |
| `app/static/` | Sahifa: HTML, CSS, JavaScript va tarjimalar |
| `prompts/` | Modelga beriladigan ko'rsatmalar |
| `documents/`, `index/` | Namuna hujjatlar va ularning tayyor indeksi |
| `eval/`, `tests/` | Sifat testi va kod testlari |

## Ishga tushirish (Windows, PowerShell)

Python 3.13 va [Google AI Studio](https://aistudio.google.com/) dan olingan Gemini kaliti kerak.

```powershell
git clone https://github.com/mohirdev-intensive/manba_AI.git
cd manba_AI
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements-dev.txt
.venv\Scripts\python -m pytest
Copy-Item .env.example .env   # keyin .env ga GEMINI_API_KEY ni yozing
.venv\Scripts\python -m uvicorn app.main:app --reload
```

Keyin http://localhost:8000 ni oching va savol bering. `.env` da `ACCESS_CODE` yozilgan bo'lsa, sahifa avval shu kodni so'raydi. Testlarga kalit kerak emas, ular har push'da GitHub'da ham ishlaydi. `DATABASE_URL` bo'sh bo'lsa, yuklangan hujjatlar xotirada turadi va server to'xtasa yo'qoladi; baza testlari `TEST_DATABASE_URL` bo'lsa ishlaydi.

Hujjat o'zgarsa, indeksni yangilang: `.venv\Scripts\python -m app.build_index`. Boshqa sozlamalar [.env.example](.env.example) da izohlangan.

## Deploy

Sayt Render'ning bepul rejasida turadi. Noldan chiqarish, sozlamalar va orqaga qaytarish: [docs/DEPLOY.md](docs/DEPLOY.md).

## Hujjatlar

[PRD](docs/PRD.md) · [Tadqiqot](docs/RESEARCH.md) · [Arxitektura](docs/ARCHITECTURE.md) · [Bosqichlar](docs/STAGES.md) · [Qarorlar](docs/decisions.md) · [Dizayn namunalari](docs/design/) · [Hozirgi holat](TODOS.md) · [O'zgarishlar](CHANGELOG.md) · [Portfolio](PORTFOLIO.md)

<sub>[Mohirdev end-to-end shabloni](https://github.com/mohirdev-intensive/ai-era-junior-template) asosida, [guide/README.md](guide/README.md) ga qarang.</sub>
