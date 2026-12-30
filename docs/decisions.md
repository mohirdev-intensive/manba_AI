# Decisions

Every decision someone could question later: a library, database, architecture,
hosting, data format, or an approach tried and rejected. Newest first.
Never edit an old entry: add a new one that supersedes it and say so.

## 2026-12-26 — Uploaded documents live in Neon PostgreSQL with pgvector (supersedes 2026-12-23, No database, for uploads only)
Why: asked for by the developer: when the server restarts or sleeps, uploaded files are lost. The old entry said to look again when documents must outlive the server, and now they must, for 24 hours. Namuna Bank stays in the `.npz` file.
How: two tables, `documents` and `passages`. Stored: title, passage text, page or section, vector (empty for a short file), a hash of the owner's cookie, the deadline. The original file is not stored. Every query names the owner and the deadline. PostgreSQL does the search among one visitor's passages, exactly and without a vector index: there are at most 450.
Limits, checked 2026-12-26 (https://neon.com/docs/introduction/plans): the free plan gives 1 GB and 100 CU-hours a month, about 400 hours of the smallest server, and it sleeps after 5 minutes. So `/health`, which the host asks for all the time, never touches the database.
Consequence: Neon now holds the text too, and can restore deleted data for up to 6 hours. The upload window names the database.
Rejected: Supabase and Qdrant (free projects pause after a week without use); a disk on Render (not on the free plan); keeping the original files (not needed for answers, more to lose).
Revisit when: login arrives, Namuna Bank also moves to the database, or the free hours run out.

## 2026-12-30 — ASSUMPTION: deleting expired documents within several hours is good enough
Why: this corrects the "1–2 hours" in the 2026-12-26 entry about the hourly ping. GitHub started the workflow only twice in the first night, more than 5 hours apart. An expired document is hidden at once anyway, so only the delete is late. The developer can overrule this.
Rejected: an outside cron service (one more account to look after); a paid server that never sleeps.
Revisit when: real private documents are uploaded, or the gap grows beyond a day.

## 2026-12-26 — Expired documents are deleted at the start, every hour, and with the help of an hourly ping
Why: an expired document is hidden at once, because every query checks the deadline. Deleting it needs a running server, and the free host sleeps. A GitHub workflow opens `/health` every hour; that starts the server, and it deletes at the start. The workflow needs no secret. Usually the row is gone within 1–2 hours after the deadline.
Limit: GitHub may run it late, and turns it off after 60 days without activity in the repository.
Rejected: `pg_cron` in the database (runs only while the database is awake); a GitHub job with `DATABASE_URL` (the developer wants the address only in `.env` and on Render).
Revisit when: the server runs all the time.

## 2026-12-26 — A slow database may hold only five threads (independent review)
Why: a fresh reviewer read the code before release and found no way to see another person's document and no leak of the address. It did find that a hanging database stopped the whole site, because all pages share about 40 threads. Measured with 55 waiting visitors: the page opened in 7.6 s before the fix and in 0.2 s after.
How: at most 5 connections at once, the rest are refused after a second; a silently dead connection is noticed in about 15 seconds; the page no longer waits for the list of uploads. Reading is limited to 60 requests a minute per visitor. Tests refuse to run on the live database or on one without "test" in its name.
Risk accepted: someone who opens the site every few minutes all month can use up the free database hours. Then uploads stop until the next month; nothing is charged. A database that stays connected but never replies can still block uploads for a while, not the site.
Rejected: a connection pool (one more package; a new connection per request is simple and lets the database sleep); an async rewrite.
Revisit when: many people upload at the same time, or the free hours run out.

## 2026-12-26 — Without DATABASE_URL uploads stay in memory
Why: anyone can still clone and run the project without a Neon account, and the older tests need no database. On the host an empty address writes a warning to the log. When the database does not answer, only uploads stop, Namuna Bank questions still work.
Rejected: a required database (harder first run); falling back to memory when the database fails (a visitor's files would seem to vanish later).
Revisit when: something else also needs the database.

## 2026-12-25 — Own files are allowed on the free Gemini tier, with a warning (supersedes 2026-12-24, only two sample files)
Why: the developer asked for it ("yangi fayl ham yuklanadigan qil"): a visitor who can only try our two files does not see the product. Google may still use text sent on the free tier and people may read it, so the upload window says exactly that and asks not to upload confidential or personal documents. The visitor must tick a box, and the server checks it.
How: a new setting, `UPLOADS=free`. Without it the live site still accepts only the two sample files, so the owner opens it on purpose. The access code stays. A file of up to 15 passages is no longer embedded at upload, so it works even when Gemini refuses the embedding model; a longer one still needs it.
Risk accepted: a visitor may ignore the warning and upload a private document. We cannot take that text back from Google.
Rejected: the paid tier ($30, not refundable); opening uploads without naming the risk.
Revisit when: the paid tier is on (`UPLOADS=paid`), or the site opens without an access code.

## 2026-12-25 — Page translations use the Uzbek text as the key
Why: asked for by the developer (a language button). All texts are in one file, `app/static/texts.js`, and the key is the Uzbek text itself, so messages from the server are translated in the browser and the server did not change. A test fails when any visible text has no Russian or English version.
Limit: changing an Uzbek text breaks its translation until the file is updated; the test catches that. The AI wrote the translations, a native speaker has not checked them. Answers are not translated: they are in the language of the question.
Rejected: a translation library (one more package for about 110 short texts); separate pages per language (three copies to keep equal).
Revisit when: a fourth language or long texts are added.

## 2026-12-25 — Phone layout C: the documents open from the bottom
Why: chosen by the developer from three samples (`docs/design/telefon.html`), with the logo kept on the left. On a real phone the document block took most of the screen. Now the bar is 56 pixels high, one line names the chosen documents and also shows how an upload is going. The computer layout stays, only the language button is new.
How: the same HTML for both, moved by CSS; the sheet is the browser's own popover, so Escape and a tap outside close it without extra code.
Rejected: sample A, a side menu (upload takes two taps); sample B, a bottom menu (takes room from the chat and gets in the way of the keyboard).
Revisit when: visitors do not find the document list.

## 2026-12-25 — Few uploaded passages are answered without search
Why: chosen by the developer. Gemini refused 6 of 6 embedding requests from the developer's computer that day (403), while the answer model worked. The two sample files have 13 passages together, so there is nothing to search: all of them go to the answer model. Up to 15 passages this way; more are searched as before.
Measured: 7 of 8 questions about the sample files right, at $0.0006 per question on the paid tier. The wrong one names the Kyrgyz som instead of the Uzbek one.
Consequence: a sample file is embedded only when a search is needed. Other uploads are still embedded at once, and Namuna Bank questions still need the embedding model.
Rejected: sample vectors stored in the repo (they need the refused requests, and every question would need one too); keyword search (22 of 34 on the main test); retrying on 403 to push past the refusal.
Revisit when: Namuna Bank questions are refused on the live site too; then choose another embedding provider.

## 2026-12-24 — No paid Gemini tier: the live site accepts only our two sample files
Why: Google asked this account for at least $30, not the usual $5, and it is not refundable; a few hundred questions need cents. Our invented files may go to the free tier, so a visitor can still see the main idea live: a file is really read and the answer names its page.
How it is kept safe: the visitor sends only a name from our list, never text; the server refuses any other file.
Rejected: paying $30; accepting any file on the free tier, where Google may use the text.
Revisit when: the minimum drops or the project gets real users.

## 2026-12-24 — Code checks the language of every answer, and questions may be in English
Why: 1 to 3 of 50 answers kept a word from another language ("25 000 so'm" in a Russian answer), and one live answer was half Cyrillic. A prompt alone did not stop it. Now code finds such words and asks the model once more; if the second answer is no better, the first one is shown, because its facts are right.
English was added in the same place. Measured: 10/10 new English questions, 10/10 earlier fresh ones, 39/40 of the main set (the missing one hit the free limit of 15 questions a minute and was right when asked alone).
Cost: a mixed answer is paid for twice. The page itself stays in Uzbek; translating it waits for the next version.
Rejected: changing letters by code (it cannot translate Russian words), a language-detection library (short questions confuse it, a word list is enough for three languages).
Limit: a very short English question without words like "how" or "is" is answered in Uzbek.
Revisit when: a fourth language is needed.

## 2026-12-24 — Upload limits are applied before the work, not after it (independent review)
Why: a fresh reviewer found no way to see another visitor's document, but one small file could stop the site. A 37 KB Word file with a huge heading would have spent $1.20 against the $0.30 daily budget, a 10 MB text file kept the server busy for 44 seconds, and ten unfinished uploads held 100 MB.
Changed: the reader stops at 81,000 characters (about 30 pages), a heading is cut to 200 characters, one file is received and read at a time, a visitor may upload 30 files a day, and the cookie is set before the first upload. The same attacks were repeated after the fix: every oversized file is refused in under 2 seconds, and ten unfinished uploads take 13 MB. Word text that was silently lost (tracked insertions, form fields, headings with nothing under them) is now read, and text files show line ranges.
Still open: the memory limit works only on Linux and has not run there yet; the reader is not a full sandbox; one long upload can use up the free tier's 100 texts a minute; people on several networks together could still fill the shared memory for a day.
Rejected: a queue on the server for many files at once (512 MB is too small for it).
Revisit when: the paid tier is on, or the server gets more memory.

## 2026-12-24 — Uploaded files are read in a separate process and kept only in memory
Why: a PDF or Word file from a stranger can be broken or hostile. The reader is a second Python process with a time limit, a memory limit (on the server's Linux) and no access to the API key, so a bad file cannot stop the site. The original file is thrown away; its text and vectors live in memory for at most 24 hours. The owner is known by a random secret in a cookie that scripts cannot read.
Limits: 5 files, 10 MB each, about 30 pages each, because the free Gemini tier embeds 100 texts a minute. Private documents never enter the public statistics.
The live site refuses files until `UPLOADS=paid` is set; on the developer's computer uploads work for invented files only.
Rejected: PyMuPDF (AGPL licence), a form parser for uploads (one more package, the file is simply the request body), saving files on disk.
Revisit when: the paid tier is on (longer files), or files must survive a restart (then a database is needed).

## 2026-12-24 — The source pane opens only on demand
Why: asked by the developer after trying the page. The chat gets the full width by default; "Manbalar" opens the third part and an arrow at its top closes it. A new question closes it too, so it never shows the sources of an older answer. Supersedes "the source stays visible next to the answer" in "Three-part page".
Rejected: a pane that is always open (empty most of the time).
Revisit when: visitors do not notice that sources can be opened.

## 2026-12-24 — Sample B: every source of an answer side by side
Why: chosen by the developer. When two documents disagree, both texts are visible at once, and on a phone they open under the answer without leaving the chat. The first step uses the Namuna Bank documents; the upload button appears together with the server part, so the page never shows a button that does nothing.
Rejected: sample A, one open page with more surrounding text (two conflicting sources have to be opened one after the other).
Revisit when: users ask to read whole pages next to the chat.

## 2026-12-24 — Document upload comes next, login moves to the next version
Why: decided by the developer. The main idea is getting answers from the user's own documents (PDF, Word), so version 1 must show it; login only adds comfort to that. Uploaded files are kept apart per browser with a random secret, so no accounts are needed. Supersedes the order in "Login comes after the live site": login leaves version 1, the rules for who sees whose history stay.
Rejected: login first (needs a lasting database and its own review, and would leave no time for uploads); both before 27 December (too much for three days).
Revisit when: version 1 is submitted. Uploads still stay off on the live site until the paid Gemini tier is on, because the free tier uses the text to improve Google's products.

## 2026-12-24 — Three-part page: documents, chat, source
Why: decided by the developer. The source stays visible next to the answer, with the page number and the marked text, so checking takes no extra click. Colours and style stay; phones get one column. Supersedes the layout of "Page design 5" and its rejection of chat and of two panes. ASSUMPTION: it only looks like a chat, each question is still answered on its own (docs/OPEN_QUESTIONS.md 15).
Rejected: charts and extra menus from the reference picture (the developer ruled them out).
Revisit when: the developer picks one of the two samples in docs/design/.

## 2026-12-24 — Independent review before going public: three serious problems fixed
Why: a fresh agent read the code without the author's conclusions and proved its findings with scripts. Fixed, each with a test, and the attacks repeated against a real server:
(1) the daily budget could be overshot: answers are now capped at 2,000 tokens, failed calls are charged what they may have cost, at most 5 questions run at once;
(2) visitors were not told apart safely behind a proxy: one configured header, checked as an IP address, a whole IPv6 /64 counts as one visitor;
(3) 40 slow questions froze the whole site: now 5 run, the rest get "busy" at once, and the health check answered in 0.002 s during the attack.
Also fixed: a hidden 50 MB body, strange provider replies, a forgotten or weak access code, 500 errors on malformed input, unpinned indirect packages.
Rejected: "wrong codes should not block a correct one". A correct guess would then get through the limit, so guessing would not be limited at all.
Revisit when: login is added (it needs its own review). Known and left: the budget and counters restart with the server, so before the paid tier set a spend cap at Google and keep automatic top-up off.

## 2026-12-24 — Login comes after the live site; an admin sees counts, not other people's history
Why: login needs a lasting database and its own security review, with three days to the deadline. The live site first means there is always something to submit. Employees may type customer details into questions, so as few people as possible should read them.
Rejected: history for the admin only (the employee needs it most); login before the site (both could end up half done). Uploads move to Stage 5, because they wait for the paid tier anyway.
Revisit when: the live site works; then history moves from the browser to the server.

## 2026-12-24 — Question history stays in the browser, the server only counts clauses
Why: the developer asked for a history page and daily statistics. There are no user accounts, so a history on the server would show one person's questions to everyone, and questions may hold personal data. The server therefore keeps only counts per document and clause.
Rejected: saving questions in a database (privacy, and a new part to run three days before the deadline).
Revisit when: users get accounts, or the statistics must survive a restart. The free Render server sleeps after 15 minutes without visitors and the counts are lost then.

## 2026-12-24 — Page design 5, a document list on the left
Why: the developer chose it from eight samples (docs/design/). The list shows what the assistant knows, and uploaded documents can join it later. The developer added a thicker question box with the logo above it, and the history button under the list.
Rejected: two panes with the open document (the assistant's suggestion), chat (the system does not remember earlier questions).
Revisit when: a collection has too many documents for a list.

## 2026-12-24 — Free Gemini tier with an access code first, paid tier later
Why: this is a learning project, so the developer wants no cost while building. Google's terms allow only the paid tier for users in the EEA, Switzerland and the UK, so a free site cannot be open to everyone; an access code keeps it to invited people. Uploads are built but stay off on the site until the paid tier.
Rejected: paying $5 now (about 10,000 questions, not refundable); a public site on the free tier (breaks the terms).
Revisit when: submitting (2026-12-26/27), because reviewers may not ask for a code; then either pay or show a video.

## 2026-12-23 — Code decides the answer language, the model only follows it
Why: "answer in the language of the question" failed on 2 of 40 questions with RAG and 6 with all documents, because the model followed the passages. The server now detects the language and sends it as a field; both methods have no wrong language left in the 40 questions.
Rejected: a stronger sentence in the prompt only (a request, not a check); translating the answer in a second call (double cost and time).
Revisit when: a third language is added. After the fix RAG has 40/40 and all documents 38/40, a small gap; RAG stays mainly for the cost.

## 2026-12-23 — Embedding search with 5 passages is final for version 1; RAG stays
Why: on 34 questions with a source, embeddings found every needed clause in the top 5; hybrid 26, keyword 22. RAG answered 38/40 against 32/40 for all documents in the prompt, at about a tenth of the cost ($0.0005 against $0.0047 per question). Most of the gap (6 against 2) is the wrong answer language, a prompt fault, so the comparison is repeated after the fix. Confirms the provisional entry below.
Rejected: hybrid search (keywords pull in documents in the question's language); all documents in the prompt.
Revisit when: real documents contain codes or article numbers that embeddings miss, or the repeated test closes the gap.

## 2026-12-23 — Answers are scored by fixed rules, not by another LLM
Why: an answer is right when the status matches, the expected facts (such as "30 000") are in the text and every needed clause is cited. The rules give the same verdict every time and anyone can check them. A person reads the failures, because a right answer in other words can fail.
Rejected: an LLM as judge (its own mistakes, more cost and free-limit use); reading 40 answers by hand after every change.
Revisit when: many right answers fail only because of wording.

## 2026-12-23 — Embedding search is the default until the 40-question test decides
Why: in six hand-asked questions hybrid search pushed the right clause (02, 3.2) out of the top 5 for a Russian question, because keyword search only matched Russian documents; embeddings ranked it first. Six questions are too few to settle it.
Rejected: hybrid as the default (the plan in ARCHITECTURE.md); tuning now, before a test set exists. Known cost: embeddings miss clause 02, 1.2 on early loan repayment, which hybrid finds.
Revisit when: Stage 2 results are in.

## 2026-12-23 — Gemini is called over plain HTTP with httpx
Why: we use two endpoints, and one small file is easy to read, fake in tests and replace.
Rejected: the google-genai SDK (more code to depend on for two calls).
Revisit when: we need streaming, file input or other SDK features.

## 2026-12-23 — Gemini stays after comparing it with Claude + Voyage
Why: the developer asked about Claude, saw the comparison and kept Gemini: one key and a free start. Claude has no embedding model, so it needs a second service.
Rejected: Claude Haiku 5.5 with Voyage embeddings (about $0.0005 per question against $0.0017 on paid Gemini, but payment from day one and two keys).
Revisit when: same conditions as the Gemini entry below.

## 2026-12-23 — FastAPI with one HTML page, hosted on Render's free plan
Why: rate limits and the daily budget belong on a server, the developer wants to learn the backend, and one Python service fits the four days left. The developer chose it from three options.
Rejected: Streamlit (faster, but per-visitor limits and design are harder; stays the fallback); Next.js + Supabase (a second language and a database, too much before 2026-12-27).
Revisit when: Stage 1 is not finished by the end of 2026-12-24, or the free plan's sleep (15 minutes idle) hurts the demo.

## 2026-12-23 — Gemini for both embedding and answers: free tier first, paid tier before uploads
Why: one key covers both jobs. On the free tier Google uses the data to improve its products, on the paid tier it does not (checked 2026-12-23). So the free tier only sees fictional Namuna Bank documents and visitors' questions, with a notice on the page; uploads stay off until the paid tier is on. The developer chose it.
Rejected: Claude Haiku + OpenAI embeddings (cheaper per question, but two keys and payment from day one); free tier only (uploads could never be enabled).
Revisit when: Uzbek answers miss the 85% target, or the free limits are too low for the 40-question test. Supersedes the RESEARCH.md idea of comparing two embedding providers: we compare embedding, keyword and hybrid search instead.

## 2026-12-23 — No database: a prebuilt index file and server memory
Why: about 20 sample documents and at most 5 temporary files per visitor fit in memory; free Supabase and Qdrant pause after a week without use, which would break a portfolio demo.
Rejected: pgvector, Qdrant.
Revisit when: documents must be stored permanently, there is more than one server, or the index stops fitting in memory.

## 2026-12-23 — The server checks every citation the model returns
Why: a model can invent a source. It must return passage ids, and the server drops any id that was not retrieved; with no valid source left the user sees "not found". This proves the source exists, not that the answer matches it, so correctness is still measured by the 40-question test.
Rejected: showing the source text the model writes itself.
Revisit when: the test shows correct answers being rejected by this check.

## 2026-12-23 — App-injected system text was removed from the raw log
Why: the developer asked for it. The hook had saved the app's own instructions and a local folder path in the 17:07:28 entry of `ai-log/raw/2026-12-22.md`. Only that block was replaced by a visible note; the developer's prompts are unchanged. Another one-time exception to "never edit the raw log".
Rejected: committing it as is; deleting the whole entry.
Revisit when: it happens again; then fix the hook to skip such blocks.

## 2026-12-22 — Run the 40-question test against a whole-documents-in-prompt baseline too
Why: the Namuna Bank set is small (15-20 documents) and may fit in one prompt, so RAG has to prove it beats the simple method on correctness, cost per question or time. The developer agreed. Results go side by side in the test report and README, whatever they show.
Rejected: testing RAG alone (no evidence it is needed); comparing only with ChatGPT/NotebookLM by hand (not repeatable).
Revisit when: time runs short before 2026-12-27; then the baseline is cut first, after the RAG test itself.

## 2026-12-22 — The product's main difference: a shared document base for an organization, with measured quality
Why: the developer's test (docs/RESEARCH.md) showed ChatGPT and NotebookLM answer 2 short documents well, so citations alone are not a difference. We use a ready LLM too; the value is a common base for many staff, a 40-question test with a known error rate, fixed behaviour on conflicting documents (NotebookLM did not flag the conflict), and control over model, cost and integration. File upload stays to show the system works in any field.
Rejected: "a smarter assistant than ChatGPT" (not true, we use the same kind of model); a personal tool competing with NotebookLM.
Revisit when: the 40-question test shows no advantage over ready tools, or ready tools add the same controls for free.

## 2026-12-21 — Version 1 must be finished by 2026-12-27
Why: confirmed by the developer; six days from today. Research is kept short (about half a day) so planning and building have time.
Rejected: none; the date is fixed by the intensive.
Revisit when: the organisers change the date.

## 2026-12-21 — One quoted prompt was removed from the raw log
Why: the developer asked for it. The quote came from an earlier conversation, inside a message from another session, and the developer does not want those prompts in this public repo. It was replaced by a visible note; nothing else in `ai-log/raw/2026-12-21.md` changed. One-time exception to "never edit the raw log".
Rejected: leaving the quote in; deleting the whole entry or file.
Revisit when: the hook saves another quote from an earlier conversation.

## 2026-12-21 — The AI writes all 40 test questions; the developer checks the expected answers
Why: the developer's choice. The earlier suggestion was that the developer writes at least 20. Because the AI also writes the sample documents, scores may look better than real use; the developer's check and a note in the README are the safeguards.
Rejected: the developer writing half of the questions.
Revisit when: the scores look suspiciously high, or real users' questions become available.

## 2026-12-21 — Version 1 scope: ready demo first, limited uploads, what to cut
Why: confirmed by the developer. Namuna Bank is preloaded so a visitor can ask at once. Uploads: up to 5 files, 10 MB each, deleted after 24 hours, with a warning and consent because the text goes to an external AI service. If time runs out, cut answer ratings first, then uploads.
Rejected: an empty first screen; uploads without a warning; cutting sources, "not found", the quality test or the live link.
Revisit when: Phase 2 shows the free-tier limits, which may change the upload numbers.

## 2026-12-21 — General product with user uploads; Namuna Bank is only the test and demo set
Why: decided by the developer (relayed by the preparation session): people upload documents from their own field and get answers from them, while Namuna Bank serves the quality test, README and submission. Proposed details, to confirm in the PRD: order is Q&A with sources, 40-question test, upload, deploy; upload moves to the next version if time runs out; PDF, Word and text with count and size limits, private to the uploader, stored temporarily. Supersedes the one-area plan in the entry below and "no uploads in version 1" in the entry after it.
Rejected: a version 1 limited to one subject area. Scanned PDFs, accounts and permanent storage in version 1 (too much for the deadline).
Revisit when: upload is not ready in time, or the bank test results do not carry over to other documents.

## 2026-12-21 — First subject area is a fictional bank call center, "Namuna Bank"
Why: confirmed by the developer (relayed by the preparation session). A shop has few documents; a bank has many that change often and mistakes are costly, so cited answers matter more. Proposed, not yet confirmed by the developer: version 1 covers only this area, a second area moves to version 2 and file uploads to version 3. Supersedes "Namuna Market" and the two-collection proof in the two entries below; the rule that code, prompts and UI stay independent of the subject area still holds.
Rejected: "Namuna Market" (too few documents). Two areas in version 1 (less time for quality before the deadline).
Revisit when: the developer rejects the one-area plan, or version 1 is released.

## 2026-12-21 — The product works for any subject area; Namuna Market is only the first sample
Why: the developer requires it (relayed by the preparation session). Proposed shape, not yet confirmed by the developer: documents live in separate collections, answers come only from the chosen collection, and a new area needs documents plus a small config, no code change. Version 1 proves it with two collections from different areas, measured separately (40 and about 10 test questions).
Rejected: a product for one company, as the first brief read. Uploading files from the site in version 1: the deadline is short and open uploads add security and cost risks.
Revisit when: the developer changes the proposed shape, or version 2 starts (uploads).

## 2026-12-21 — The AI plays a fictional client; the developer is only the developer
Why: the developer asked for this (relayed by the preparation session) to get a portfolio-level brief. The client is the invented retail chain "Namuna Market"; see `docs/inputs/01-buyurtmachi-xati.md`. It must never be presented as a real client. Overrides the "developer is also the stakeholder" rule in AGENTS.md section 12.
Rejected: the developer answering as their own client, which was the original setup.
Revisit when: the developer rejects the brief or a real client appears.

<!--
## YYYY-MM-DD — <the decision, one line>
Why: <the reason, with the number or evidence that settled it>
Rejected: <alternatives and why not>
Revisit when: <the condition that would change it>
-->
