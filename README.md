<h1 align="center">manba_AI</h1>

<p align="center">
  Tashkilot hujjatlari bo'yicha savollarga javob beradigan va har javobning manbasini ko'rsatadigan AI yordamchi.<br>
  <sub>Versiya 0.2.0 · veb · Python, FastAPI, Gemini</sub>
</p>

> **Holat:** sahifa va savol-javob kompyuterda ishlaydi. Jonli sayt hali yo'q.

# 1-qism: mahsulot

## Muammo

Kerakli qoida ko'pincha o'nlab hujjat ichida bo'ladi. Mijoz liniyada kutib turganda yangi operator uni qo'lda qidiradi,
ikki operator bir savolga ikki xil javob berishi mumkin. Oddiy AI chat esa manbasiz javob beradi yoki o'ylab topadi.

manba_AI bitta umumiy hujjatlar bazasidan javob beradi, hujjat nomi va bandini ko'rsatadi. Javob hujjatda bo'lmasa,
"topilmadi" deydi, hujjatlar bir-biriga zid bo'lsa, shuni aytadi.

## Nimasi bilan farq qiladi

Bir kishi va bir necha hujjat uchun ChatGPT yoki NotebookLM yetadi: buni o'zimiz [sinab ko'rdik](docs/RESEARCH.md).
Bu loyiha tashkilot uchun: umumiy baza, 40 savolda o'lchanadigan sifat, nazorat qilinadigan narx.
40 savollik testda hammasiga, prompt moslanmagan 10 ta yangi savolda birinchi urinishda 9 tasiga to'g'ri javob berdi. Hujjat va savollarni AI yozgan, shuning uchun haqiqiy hujjatlarda natija pastroq bo'lishi mumkin: [natijalar va cheklovlar](eval/README.md).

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
Hujjat o'zgarsa, indeksni yangilang: `.venv\Scripts\python -m app.build_index`. Tizim qanday quriladi: [arxitektura](docs/ARCHITECTURE.md), qaysi tartibda: [bosqichlar](docs/STAGES.md).

## Hujjatlar

[PRD](docs/PRD.md) · [Tadqiqot](docs/RESEARCH.md) · [Arxitektura](docs/ARCHITECTURE.md) · [Bosqichlar](docs/STAGES.md) · [Qarorlar](docs/decisions.md) · [Hozirgi holat](TODOS.md) · [O'zgarishlar](CHANGELOG.md)

<sub>[Mohirdev end-to-end shabloni](https://github.com/mohirdev-intensive/ai-era-junior-template) asosida, [guide/README.md](guide/README.md) ga qarang.</sub>
