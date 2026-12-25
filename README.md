<h1 align="center">manba_AI</h1>

<p align="center">
  O'zingiz yuklagan yoki tashkilot hujjatlari bo'yicha savollarga javob beradigan va har javobning manbasini ko'rsatadigan AI yordamchi.<br>
  <sub>Versiya 0.5.0 · veb · Python, FastAPI, Gemini</sub>
</p>

<p align="center"><a href="https://manba-ai.onrender.com"><b>Jonli sayt</b></a> · <a href="#2-qism-dasturchilar-uchun">Dasturchilar uchun</a></p>

> Namuna hujjatlarini hamma ko'ra oladi, savol berish uchun kirish kodi kerak. Ikkita tayyor namuna faylni yuklab sinash mumkin. O'z faylini yuklashni sayt egasi `UPLOADS=free` bilan ochadi: bepul Gemini rejasida Google matndan foydalanishi mumkin, shuning uchun maxfiy yoki shaxsiy hujjat yuklamang. Sayt 15 daqiqa ishlatilmasa uxlaydi, birinchi ochilishi 1 daqiqacha olishi mumkin.

# 1-qism: mahsulot

## Muammo

Kerakli qoida ko'pincha o'nlab hujjat ichida bo'ladi. Mijoz liniyada kutib turganda yangi operator uni qo'lda qidiradi,
ikki operator bir savolga ikki xil javob berishi mumkin. Oddiy AI chat esa manbasiz javob beradi yoki o'ylab topadi.

manba_AI faqat berilgan hujjatlardan javob beradi, hujjat nomi va aniq joyini ko'rsatadi. Javob hujjatda bo'lmasa,
"topilmadi" deydi, hujjatlar bir-biriga zid bo'lsa, shuni aytadi.

## Javob va uning manbasi

<img src="docs/readme/javob.jpg" alt="Yuklangan ikki hujjat bir-biriga zid bo'lgan savolga javob va ikkala manba" width="100%">

"Manbalar" bosilsa, o'ngda hujjat nomi, sahifasi yoki bo'limi va asl matni ochiladi. Rasmda yuklangan ikki fayl turli vaqt aytgan: tizim bittasini tanlamaydi, ikkalasini ko'rsatadi. Fayllar o'ylab topilgan.

## O'z hujjatingiz

PDF, Word (.docx) yoki matn fayli: 5 tagacha, har biri 10 MB va taxminan 30 betgacha. Skaner qilingan rasm o'qilmaydi.
Hujjat matni Google xizmatiga yuboriladi, shuning uchun yuklashdan oldin rozilik so'raladi. Faylni faqat yuklagan odam ko'radi, u ko'pi bilan 24 soat saqlanadi.

## Telefonda

<img src="docs/readme/telefon.jpg" alt="Shu javobning telefon o'lchamidagi ko'rinishi" width="300">

Hujjatlar ro'yxati tepadagi qatordan ochiladi, yangi hujjat **+** tugmasi bilan yuklanadi. Sahifa tili (o'zbek, rus, ingliz) va tungi rejim o'ng yuqorida. Savol ham shu uch tilda yoziladi, javob savol tilida keladi. Savollar tarixi faqat shu brauzerda saqlanadi, serverga yuborilmaydi.

## Nimasi bilan farq qiladi

Bir kishi va bir necha hujjat uchun ChatGPT yoki NotebookLM yetadi: buni o'zimiz [sinab ko'rdik](docs/RESEARCH.md).
Bu loyihada aniq joyi ko'rsatilgan manba, zidlikni aytish, o'lchanadigan sifat va nazorat qilinadigan narx bor.
Oxirgi o'lchovda 40 savoldan 39 tasiga (bittasida xizmat javob bermadi) va 10 ta yangi inglizcha savolning hammasiga to'g'ri javob berdi. Namuna hujjatlarida o'lchangan, ikkita namuna faylda esa 8 savoldan 7 tasiga to'g'ri javob berdi (bittasida valyuta nomi xato). Hujjat va savollarni AI yozgan, shuning uchun haqiqiy hujjatlarda natija pastroq bo'lishi mumkin: [natijalar va cheklovlar](eval/README.md).

## Namuna

"Namuna Bank" va buyurtmachi **o'ylab topilgan**, faqat test va namoyish uchun. Haqiqiy bank hujjatlari ishlatilmaydi.

# 2-qism: dasturchilar uchun

## Ishga tushirish (Windows, PowerShell)

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements-dev.txt
.venv\Scripts\python -m pytest
Copy-Item .env.example .env   # keyin .env ga GEMINI_API_KEY ni yozing
.venv\Scripts\python -m uvicorn app.main:app --reload
```

Keyin http://localhost:8000 ni oching va savol bering. `.env` da `ACCESS_CODE` yozilgan bo'lsa, sahifa avval shu kodni so'raydi. Testlarga kalit kerak emas.
Hujjat o'zgarsa, indeksni yangilang: `.venv\Scripts\python -m app.build_index`. Saytga chiqarish va orqaga qaytarish: [deploy](docs/DEPLOY.md). Tizim qanday quriladi: [arxitektura](docs/ARCHITECTURE.md), qaysi tartibda: [bosqichlar](docs/STAGES.md).

## Hujjatlar

[PRD](docs/PRD.md) · [Tadqiqot](docs/RESEARCH.md) · [Arxitektura](docs/ARCHITECTURE.md) · [Bosqichlar](docs/STAGES.md) · [Qarorlar](docs/decisions.md) · [Hozirgi holat](TODOS.md) · [O'zgarishlar](CHANGELOG.md)

<sub>[Mohirdev end-to-end shabloni](https://github.com/mohirdev-intensive/ai-era-junior-template) asosida, [guide/README.md](guide/README.md) ga qarang.</sub>
