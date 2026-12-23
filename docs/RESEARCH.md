# Research

> Faza 2. Har bir fakt manba havolasi va tekshirilgan sana bilan. Faktlar va fikrlar alohida.

- **Sana:** 2026-12-21 · **Holat:** tugadi; asosiy farq dasturchi tomonidan tanlandi (2026-12-22)

## 0. Tadqiqot rejasi
Muddat 2026-12-27 bo'lgani uchun tadqiqotga taxminan yarim kun ajratiladi. Faqat PRD dagi qarorga ta'sir qiladigan savollar o'rganiladi.

| # | Savol | Nega kerak (PRD) | Kim o'rganadi |
|---|---|---|---|
| R1 | O'xshash mahsulotlar hujjatdan qanday javob beradi va manbani qanday ko'rsatadi? | F2, F3 | dasturchi: 2 tasini o'zi sinaydi; AI: qolganini |
| R2 | Qaysi embedding modellar o'zbekcha va ruscha matnni yaxshi qidiradi? | 90% maqsad | AI |
| R3 | Qaysi LLM o'zbekcha javobni yaxshi yozadi va narxi qancha? | F1, byudjet | AI |
| R4 | Hujjatni qanday bo'laklarga bo'lish kerak, band raqami qanday saqlanadi? | F2 | AI |
| R5 | "Topilmadi" va zid hujjatlarni aniqlashning usullari qanday? | F3, F4 | AI |
| R6 | Retrieval va javob sifati qanday o'lchanadi? | F6 | AI |
| R7 | Qaysi bepul hosting va vektor bazalar mos keladi, limitlari qancha? | byudjet, F9-F10 | AI |
| R8 | PDF va Word'dan matnni qaysi vositalar yaxshi chiqaradi? | F9 | AI |
| R9 | Tokenni va narxni sanash, kunlik limit qo'yish, so'rovlarni cheklash qanday qilinadi? | F7 | AI |

> Qanday tekshirildi: internet qidiruvi va Anthropic'ning rasmiy hujjatlari, hammasi 2026-12-21 da.
> Ishonch tartibi: rasmiy hujjat > ilmiy maqola > blog yoki forum. Blogdagi raqamlar **(ikkilamchi)** deb belgilangan.
> Faza 3 dan oldin ularni rasmiy sahifadan qayta tekshirish kerak.

## 1. O'xshash loyihalar (R1)
| Loyiha | Havola | Nimasi yaxshi | Nimasi yomon (biz uchun) |
|---|---|---|---|
| NotebookLM (Google) | [FAQ](https://support.google.com/notebooklm/answer/16269187?hl=en) | Fayl yuklab savol berish, javobda manba. Bitta manba 500 000 so'zgacha yoki 200 MB gacha (rasmiy) | Bepul rejada bitta daftarga 50 ta manba (ikkilamchi: [fast.io](https://fast.io/resources/notebooklm-max-sources/)). Sifati o'zbekcha matnda o'lchab e'lon qilinmagan |
| ChatGPT fayl yuklash | dasturchi sinovi, 2026-12-21 | 4 savolning hammasiga to'g'ri javob, band raqami bilan; zidlikni ochiq aytdi | Zid savolga avval "Ha" deb javob berdi, zidlikni keyin aytdi |
| AnythingLLM | [sharh](https://dev.to/jovan_chan_9500711396d4e6/anythingllm-review-2026-best-self-hosted-rag-and-ai-agents-on-your-own-hardware-4f85) | Ochiq kodli, avval RAG, keyin chat | Rasmiy relizlar to'xtagan bo'lishi mumkin (ikkilamchi: [promptquorum](https://www.promptquorum.com/power-local-llm/anythingllm-vs-privategpt-vs-openwebui-rag)) |
| Kotaemon | [dev.co](https://dev.co/ai/rag/kotaemon) | Ochiq kodli, manbali javob, gibrid qidiruv, tayyor interfeys | O'z serveringizni ko'tarish kerak; o'zbekcha sinovi yo'q |
| RAGFlow | [taqqoslash](https://comparisons.customgpt.ai/contextual-ai-vs-ragflow) | Murakkab hujjatlarni (jadval, maket) yaxshi o'qiydi | Og'ir; bepul hostingga sig'maydi |
| Onyx | [onyx.app](https://onyx.app/insights/self-hosted-rag) | Korxona uchun, MIT litsenziya | Docker yoki Kubernetes va GPU kerak (sotuvchining o'zi yozgan) |

### Dasturchining sinovi (2026-12-21)
Hujjatlar: `docs/inputs/sinov/` dagi 2 ta fayl. Har vositaga bir xil 4 ta savol, bir martadan.

| Savol | ChatGPT | NotebookLM |
|---|---|---|
| 1. Ariza necha kunda ko'riladi? (javob bor) | To'g'ri, 2.3-band | To'g'ri, bo'lim ko'rsatilgan; ortiqcha ma'lumot ham qo'shgan |
| 2. 10 kun kechiksa? (hisob) | To'g'ri qoida, lekin 10 kunlik jamini hisoblamadi | To'g'ri, 1% deb hisobladi |
| 3. Erta yopishda jarima? (hujjatlar zid) | Zidlikni ochiq aytdi, ikkala bandni ko'rsatdi, lekin javobni "Ha" deb boshladi | Ikkala qoidani yonma-yon berdi, lekin zid ekanini aytmadi |
| 4. Ipoteka muddati? (javob yo'q) | "Ma'lumot mavjud emas" | "Ma'lumot keltirilmagan" |

**Xulosa:** ikkala vosita ham 2 ta qisqa hujjatda yaxshi ishladi. **Cheklov:** atigi 2 hujjat, 4 savol, bir marta;
20 ta hujjatda yoki ruscha savolda natija qanday bo'lishi noma'lum.

### Farqimiz (fikr, sinovdan keyin tuzatildi)
Avval bu yerda "manba, topilmadi va zid javoblar bizning farqimiz" deb yozilgan edi. Sinov buni **rad etdi**:
tayyor vositalar buni qila oladi. Bir kishi bir necha hujjat bilan ishlasa, ularning o'zi yetadi.

Bizning modelimiz ham yo'q: tayyor LLM ishlatamiz. Shuning uchun "aqlliroq" deb emas, tashkilot uchun **nazorat** bilan farqlanamiz:
- **O'lchangan sifat:** 40 savolli test, xato foizi ma'lum; prompt yoki model o'zgarsa, test qayta ishlaydi.
- **Belgilangan xatti-harakat:** zid hujjatda har doim bir xil ogohlantirish va ikkala sana (NotebookLM sinovda aytmadi).
- **Umumiy baza:** operatorlar bir xil, tayyor hujjatlardan javob oladi, har kim o'zi yuklamaydi.
- **Nazorat:** model almashtiriladi, har savol narxi va kunlik limit ko'rinadi, boshqa tizimga ulash mumkin.

Tayyor vositalarning biznes rejalarida bularning bir qismi bo'lishi mumkin, bu tekshirilmagan.

**Taklif:** 40 savolni oddiy yo'l bilan ham sinash: qidiruvsiz, hamma hujjatni birdan modelga berish. Hujjatlar kam bo'lsa,
RAG undan yaxshi chiqmasligi mumkin. Natija qanday bo'lsa, shunday yoziladi.

## 2. Qiyin qismlar va ularni hal qilish usullari

### R2. O'zbekcha qidiruv (embedding)
- MTEB da o'zbekcha uchun asosiy retrieval testi faqat Belebele ([arXiv 2612.09054](https://arxiv.org/html/2612.09054)).
- O'sha maqolaga ko'ra, Belebele o'zbekcha recall@1: multilingual-e5-large-instruct **86,3**, BGE-M3 **84,9** ([arXiv 2612.09054](https://arxiv.org/html/2612.09054)).
- EmbeddingGemma-300M o'zgartirilmagan holda to'g'ri parchani 59,7% savolda birinchi o'ringa qo'yadi ([arXiv 2612.01794](https://arxiv.org/html/2612.01794)).
- O'zbek huquqiy RAG maqolasi ([arXiv 2608.29284](https://arxiv.org/pdf/2608.29284)): eng ko'p foyda qidiruv modelini yaxshilashdan keladi, javob yozadigan modelni esa almashtirsa bo'ladi. Ochiq UTE-1 embedding modeli va test to'plamlari e'lon qilingan.
- UzHistQA ([Research Square](https://www.researchsquare.com/article/rs-11114152)) testida **javobi yo'q savollar** ham bor. Bu bizning "topilmadi" testimiz uchun yaxshi g'oya.
- Ehtiyot: bu raqamlar umumiy matnlarda olingan, bank qoidalarida emas. Mualliflar ko'pincha o'z modelini sinagan.

### R4. Bo'laklarga bo'lish va band raqami
- Namuna Bank hujjatlari band raqami bilan yoziladi, shuning uchun har band alohida bo'lak bo'ladi va "hujjat nomi, band" ma'lumoti yoniga saqlanadi (fikr).
- Yuklangan noma'lum hujjatlarda band bo'lmasligi mumkin. Bunday holda sarlavha va xatboshi bo'yicha bo'linadi, manba sifatida sahifa ko'rsatiladi (fikr).
- Band raqami yoki "4.2" kabi aniq so'zlarni embedding yomon topishi mumkin. Shuning uchun kalit so'z qidiruvi (BM25) bilan birga ishlatish (gibrid qidiruv) sinab ko'riladi; Kotaemon va RAGFlow ham gibrid qidiruvdan foydalanadi (yuqoridagi manbalar).

### R5. "Topilmadi" va zid hujjatlar
- "Topilmadi": qidiruv natijasi past bo'lsa javob yozilmaydi, prompt ham "hujjatda yo'q bo'lsa, shuni ayt" deydi. Ikkalasi testdagi javobi yo'q savollar bilan tekshiriladi (fikr).
- Zid hujjatlar: har bo'lakka hujjatning tahriri va kuchga kirgan sanasi qo'shiladi. Model zidlikni ko'rsa, ikkala manbani ko'rsatadi (fikr).
- Namuna: `docs/inputs/sinov/` dagi ikki fayl muddatidan oldin to'lash jarimasi bo'yicha ataylab zid yozilgan.

### R6. Sifatni o'lchash
- Retrieval: to'g'ri band birinchi 5 natija ichida bormi (recall@5). Javob: to'g'ri va manbaga tayanganmi (faithfulness).
- Ragas metrikalari: context recall (kerakli ma'lumot topildimi), faithfulness (javob topilgan matnga mosmi) ([NVIDIA hujjatlari](https://docs.nvidia.com/nemo-platform/latest/documentation/evaluate-models/metrics/rag-metrics)).
- 40 savol uchun oddiy o'z skriptimiz yetadi. Javob to'g'riligini LLM baholasa ham, dasturchi qo'lda tekshiradi (fikr; PRD dagi qaror).

### R8. PDF va Word'dan matn olish
| Vosita | Afzalligi | Kamchiligi | Manba |
|---|---|---|---|
| pypdf | Faqat Python, qo'shimcha dastur kerak emas; sinovda eng tez (17 ms, 96,7% moslik) | Skaner, jadval va murakkab maketni yomon o'qiydi | [itechguides](https://www.itechguides.com/7-python-pdf-extractors-compared-which-one-should-you-use-in-2026/) (ikkilamchi) |
| PyMuPDF | Tez, maketni yaxshiroq o'qiydi; LLM uchun PyMuPDF4LLM bor | AGPL litsenziya | [PyMuPDF hujjatlari](https://pymupdf.readthedocs.io/en/latest/about.html) |
| Docling | Jadval va tuzilmani eng yaxshi o'qiydi | Og'ir, maket modeli uchun GPU kerak bo'lishi mumkin | [Docling taqqoslash](https://docling-project.github.io/docling-pdf/comparison/) |
| python-docx | Word (.docx) matnini o'qiydi | — | Manba hali tekshirilmadi |

## 3. Stack va vositalar (R7, R9)

### Hosting va saqlash: faktlar
| Xizmat | Bepul rejada | Kamchiligi | Manba |
|---|---|---|---|
| Render (web service) | Oyiga 750 soat | 15 daqiqa so'rov bo'lmasa uxlaydi, uyg'onish ~1 daqiqa; fayllar qayta ishga tushganda o'chadi | [Render docs](https://render.com/docs/free) |
| Streamlit Community Cloud | Python ilova, bepul | 12 soat kirilmasa uxlaydi; xotira ~1 GB (ikkilamchi, rasmiy raqam topilmadi) | [Streamlit docs](https://docs.streamlit.io/deploy/streamlit-community-cloud/manage-your-app) |
| Hugging Face Spaces | Rasmiy hujjatda CPU Basic bepul | 2026 yil forumlarida yangi akkauntlarda bepul kvota 0 ekani aytilgan, noaniq | [HF docs](https://huggingface.co/docs/hub/main/spaces-gpus), [forum](https://discuss.huggingface.co/t/free-cpu-basic-quota-is-0-on-new-account/180764) |
| Supabase (pgvector) | Postgres + pgvector | 1 hafta faollik bo'lmasa to'xtaydi; 500 MB (ikkilamchi) | [Supabase docs](https://supabase.com/docs/guides/platform/free-project-pausing) |
| Qdrant Cloud | 1 GB RAM, 4 GB disk | 1 hafta ishlatilmasa to'xtatiladi, 4 haftada o'chiriladi | [Qdrant pricing](https://qdrant.tech/pricing) |

**Muhim xulosa (fikr):** bizda hujjatlar kam (20 ta namuna va 5 tagacha yuklangan fayl), yuklanganlar esa 24 soatdan keyin
o'chadi. Shuning uchun alohida vektor baza shart emas: vektorlarni server xotirasida yoki faylda saqlash yetadi.
Render'da fayllarning qayta ishga tushganda o'chishi bu yerda kamchilik emas, chunki fayllar baribir vaqtincha.

### Uchta stack varianti
| Variant | Afzalligi | Kamchiligi | Narx |
|---|---|---|---|
| A. Python API (FastAPI) + bitta HTML sahifa, Render | Backendni o'rganasiz; so'rovlarni cheklash va kunlik limitni to'g'ri qo'yish oson; frontend erkin | Ikki qism yoziladi (API va sahifa), ko'proq ish | Bepul hosting + API narxi |
| B. Streamlit, Community Cloud | Eng tez: fayl yuklash va chat tayyor komponentlar; data science uchun tanish | Har bir foydalanuvchi bo'yicha cheklash qiyin; dizayn cheklangan; 12 soatda uxlaydi | Bepul + API narxi |
| C. Next.js + Supabase pgvector, Vercel | Zamonaviy veb ko'rinish | JavaScript/TypeScript, baza, ko'p qism: 6 kunga og'ir | Bepul + API narxi |

## 4. AI modellar / API lar (R2, R3, R9)
| Model / API | Nima uchun | Narx | Cheklov | Manba |
|---|---|---|---|---|
| Claude Haiku 5.5 | Javob yozish | 1M token: kirish $0,10, chiqish $0,50 (100 000 tokengacha so'rovlarda) | Bepul reja yo'q | [Anthropic docs](https://platform.claude.com/docs/en/models/haiku-5-5/overview) |
| Gemini (Flash) | Javob yozish | Bepul reja bor | Bepul kunlik limit manbalarda har xil (20 dan 1 500 gacha, ikkilamchi). **Bepul rejada ma'lumot mahsulotni yaxshilashga ishlatiladi, pullikda yo'q** | [Gemini pricing](https://aistudio.google.com/docs/pricing), [rate limits](https://ai.google.dev/gemini-api/docs/rate-limits.md.txt) |
| Gemini Embedding 2 | Embedding | Bepul rejada bepul; pullikda 1M token $0,20 | Bepul: ~100 so'rov/daqiqa (ikkilamchi) | [Gemini pricing](https://aistudio.google.com/docs/pricing) |
| OpenAI text-embedding-3-small | Embedding | 1M token $0,02 | 8 191 tokengacha matn | [OpenAI model sahifasi](https://developers.openai.com/api/docs/models/text-embedding-3-small) |
| multilingual-e5-large-instruct / BGE-M3 | Embedding (ochiq model) | Bepul | O'z serverimizda ishlatish kerak, bepul hostingga og'ir | [arXiv 2612.09054](https://arxiv.org/html/2612.09054) |

**Bitta savol narxi (hisob, fikr):** Haiku 5.5 da kirish ~3 000 token + chiqish ~300 token, ya'ni
3 000 × $0,10 / 1M + 300 × $0,50 / 1M ≈ **$0,00045**. 40 savolli test ≈ $0,02. Kunlik limit $1 bo'lsa, taxminan 2 000 savol.

**R9. Narxni sanash:** API har javob bilan ishlatilgan token sonini qaytaradi. Uni narxga ko'paytirib yozamiz va kunlik
yig'indini limit bilan solishtiramiz (fikr; Faza 3 da aniq usul tanlanadi).

### Qayta tekshiruv: Gemini (2026-12-23)
Faza 3 da dasturchi Gemini'ni tanladi, shuning uchun raqamlar rasmiy sahifadan qayta olindi.
| Model | Bepul reja | Pullik narx, 1M token | Manba |
|---|---|---|---|
| `gemini-3.5-flash-lite` | Bor | Kirish $0,30, chiqish $2,50 | [Pricing](https://aistudio.google.com/docs/pricing) |
| `gemini-3.1-flash-lite` | Bor | Kirish $0,25, chiqish $1,50 | shu |
| `gemini-3.8-flash` | Bor | Kirish $0,75, chiqish $3,75; 2027-01-01 dan ikki baravar | shu |
| `gemini-embedding-2` | 2026-12-21 da bor deb yozilgan; bu safar qayta tasdiqlanmadi | 2026-12-21 da $0,20; qayta tasdiqlanmadi | [Embeddings](https://aistudio.google.com/docs/embeddings) |

- Embedding: 8 192 tokengacha matn, o'lcham 128 dan 3072 gacha. Vazifa turi alohida parametr emas, matn boshiga yoziladi. "100 dan ortiq til", lekin o'zbekcha nomma-nom aytilmagan.
- Bepul limitlar bu modellar uchun hujjatda e'lon qilinmagan, AI Studio'da ko'rinadi ([rate limits](https://aistudio.google.com/docs/rate-limits)). Dasturchi 1-bosqichda qaraydi.
- **O'zimiz o'lchadik (2026-12-23):** embedding bepul rejada ishlaydi, limiti daqiqasiga 100 ta matn (xato xabaridan). Bitta savol ~830 kirish va 25–162 chiqish token oldi, ya'ni pullik rejada taxminan $0,0005; pastdagi hisobdan arzonroq.
- Bepul rejada ma'lumot mahsulotni yaxshilashga ishlatiladi, pullikda yo'q (tasdiqlandi).
- **Bitta savol narxi (hisob):** 3 000 × $0,30 / 1M + 300 × $2,50 / 1M ≈ **$0,00165**. $1 ga taxminan 600 savol. Bu Haiku 5.5 dan (~$0,00045) qimmatroq; Gemini bepul boshlash va bitta kalit uchun tanlandi.

### Gemini shartlari va Render (2026-12-23)
- Bepul rejani ilovada boshqalarga ochish aniq taqiqlanmagan, lekin EEA, Shveytsariya va Buyuk Britaniyadagi foydalanuvchilarga **faqat pullik reja** mumkin ([Gemini shartlari](https://aistudio.google.com/docs/terms)).
- Bepul rejaga shaxsiy yoki maxfiy ma'lumot yuborib bo'lmaydi; matnni odamlar ko'rib chiqishi mumkin. Foydalanuvchi va ilova 18 yoshdan kattalar uchun (shu manba).
- O'zbekiston ruxsat etilgan davlatlar ro'yxatida ([ro'yxat](https://aistudio.google.com/docs/available-regions)).
- Render bepul: 512 MB xotira, 0,1 CPU, 15 daqiqa so'rovsiz uxlaydi, uyg'onishi taxminan 1 daqiqa ([Render free](https://render.com/docs/free)).
- Render "After CI Checks Pass" sozlamasi testlar o'tgandagina deploy qiladi ([deploys](https://render.com/docs/deploys)). Orqaga qaytarish bepul rejada bor, lekin build 7 kun saqlanadi va qaytarish avtomatik deployni o'chiradi ([rollbacks](https://render.com/docs/rollbacks)).

### Pullik reja xarajati (2026-12-24)
- Yangi hisob oldindan to'lovli (Prepay): eng kam to'lov odatda $5, 12 oy amal qiladi, qaytarilmaydi. Balans tugasa, xizmat to'xtaydi. Avtomatik to'ldirish ixtiyoriy ([billing](https://aistudio.google.com/docs/billing)).
- Loyihaga oylik chegara qo'yish mumkin, lekin u ~10 daqiqa kechikishi mumkin (shu manba).
- Google Cloud'ning $300 sinov puli Gemini API'ga ishlatilmaydi (shu manba).
- `gemini-embedding-2`: 1M token $0,20 (pricing sahifasining qisqartmasidan, to'lovdan oldin qayta ko'rish kerak).
- **Hisob:** bitta savol $0,00049 (40 savolda o'lchangan), embedding qo'shilsa ham ~$0,0005. $5 taxminan 10 000 savolga yetadi.

## 5. Tavsiya (fikr)
1. **Stack: A variant** (FastAPI + bitta sahifa, Render). Sabablari: so'rovlarni cheklash va kunlik limit loyiha
   qoidasi, ularni API'da to'g'ri qilish oson; backend esa sizning o'rganish imkoniyatingiz. Vaqt juda qisilsa, **B** (Streamlit) zaxira.
2. **Vektor baza kerak emas:** hujjatlar kam va vaqtincha.
3. **Embedding: ikkita API modelni o'zimizning 40 savolda solishtiramiz** (Gemini Embedding 2 va OpenAI text-embedding-3-small) va kalit so'z qidiruvini qo'shib ko'ramiz. Umumiy testdagi raqamlar bank qoidalarida qanday ishlashini aytmaydi.
4. **Javob yozish: arzon model** (masalan Claude Haiku 5.5). O'zbekcha sifati testda tekshiriladi, model esa almashtirsa bo'ladigan qilib yoziladi. Ehtiyot: bu tavsiyani Anthropic modeli yozyapti, shuning uchun raqib modelni ham testda solishtirish adolatli bo'ladi.
5. **Maxfiylik:** foydalanuvchi hujjatini bepul Gemini rejasiga yubormaymiz, chunki u yerda ma'lumot mahsulotni yaxshilashga ishlatiladi. Bu PRD dagi ogohlantirishga ham ta'sir qiladi.
6. **PDF uchun pypdf**, murakkab fayllar keyingi versiyada.

**Dasturchi tanlovi (2026-12-23):** A variant va Gemini. 3- va 4-banddagi ikki provayderni solishtirish g'oyasi o'rniga uch xil qidiruv solishtiriladi (`decisions.md`).

## Manbalar
Hammasi 2026-12-21 da tekshirildi.
- [NotebookLM FAQ](https://support.google.com/notebooklm/answer/16269187?hl=en)
- [fast.io: NotebookLM limitlari](https://fast.io/resources/notebooklm-max-sources/) (ikkilamchi)
- [AnythingLLM sharhi](https://dev.to/jovan_chan_9500711396d4e6/anythingllm-review-2026-best-self-hosted-rag-and-ai-agents-on-your-own-hardware-4f85), [promptquorum taqqoslash](https://www.promptquorum.com/power-local-llm/anythingllm-vs-privategpt-vs-openwebui-rag) (ikkilamchi)
- [Kotaemon](https://dev.co/ai/rag/kotaemon), [RAGFlow taqqoslash](https://comparisons.customgpt.ai/contextual-ai-vs-ragflow), [Onyx](https://onyx.app/insights/self-hosted-rag)
- [arXiv 2612.09054: Central Asian embedders](https://arxiv.org/html/2612.09054)
- [arXiv 2612.01794: Uzbek EmbeddingGemma](https://arxiv.org/html/2612.01794)
- [arXiv 2608.29284: Uzbek legal RAG](https://arxiv.org/pdf/2608.29284)
- [UzHistQA, Research Square](https://www.researchsquare.com/article/rs-11114152)
- [NVIDIA: RAG metrikalari (Ragas)](https://docs.nvidia.com/nemo-platform/latest/documentation/evaluate-models/metrics/rag-metrics)
- [itechguides: PDF vositalari](https://www.itechguides.com/7-python-pdf-extractors-compared-which-one-should-you-use-in-2026/) (ikkilamchi), [PyMuPDF](https://pymupdf.readthedocs.io/en/latest/about.html), [Docling](https://docling-project.github.io/docling-pdf/comparison/)
- [Render free](https://render.com/docs/free), [Streamlit Community Cloud](https://docs.streamlit.io/deploy/streamlit-community-cloud/manage-your-app), [Hugging Face Spaces](https://huggingface.co/docs/hub/main/spaces-gpus), [HF forum](https://discuss.huggingface.co/t/free-cpu-basic-quota-is-0-on-new-account/180764)
- [Supabase pausing](https://supabase.com/docs/guides/platform/free-project-pausing), [Qdrant pricing](https://qdrant.tech/pricing)
- [Claude Haiku 5.5](https://platform.claude.com/docs/en/models/haiku-5-5/overview)
- [Gemini pricing](https://aistudio.google.com/docs/pricing), [Gemini rate limits](https://ai.google.dev/gemini-api/docs/rate-limits.md.txt)
- [OpenAI text-embedding-3-small](https://developers.openai.com/api/docs/models/text-embedding-3-small)
