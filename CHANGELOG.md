# Changelog

Notable changes to this project. Newest first. Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), versions: [SemVer](https://semver.org/).

<!--
Every release (end of a stage) gets one entry. The version in parentheses equals the VERSION file.

## YYYY-MM-DD — Short description (X.Y.Z)
Source: <who asked>, <date> (<their words or the reason>)

### Added
- One item per bullet; the first line stands alone.
### Changed
### Fixed
### Removed

Then: git tag -a vX.Y.Z -m "Short description" && git push --tags
-->

## 2026-12-26 — Uploaded documents survive a server restart (1.1.0)
Source: developer, 2026-12-26 ("when the server restarts, the files are lost")

### Added
- Uploaded documents are kept in Neon PostgreSQL with pgvector for 24 hours when `DATABASE_URL` is set. The original file is not stored.
- The site is opened every hour by a GitHub workflow, so expired documents are deleted even when nobody visits.
### Changed
- The upload window says that the text stays in a database for 24 hours.
- The page opens without waiting for the list of uploads. When the database does not answer, Namuna Bank questions still work.
- Reading documents is limited to 60 requests a minute per visitor.

## 2026-12-26 — First full version, ready to submit (1.0.0)
Source: developer, 2026-12-26 (portfolio answers in their own words)

### Added
- The portfolio, the progress report and the cost log are filled in.
### Changed
- README describes the current site with new screenshots, measured results and limits. The site itself works as in 0.5.0.

## 2026-12-25 — New phone layout and page language (0.5.0)
Source: developer, 2026-12-25 (tested on a real phone: "the question and answer part is very small"; chose sample C)

### Added
- The page itself can be switched to Russian or English, including error messages. Uzbek stays the default.
- Visitors can upload their own files on the free Gemini tier when the owner sets `UPLOADS=free`; a warning says Google may use the text.
### Changed
- On a phone the chat takes almost the whole screen. The document list opens from the bottom; a file is uploaded from there or with "+" next to the question.
- A short own file (up to 15 passages) uploads even when the search model is refused.
- On a phone the privacy note under the question is one short line.

## 2026-12-25 — Sample files work without the search model (0.4.2)
Source: developer, 2026-12-25 ("the second file does not upload"; chose to answer without search)

### Changed
- Questions about a few short documents (up to 15 passages in total) go to the answer model with the whole text, without a search.
### Fixed
- The sample files upload even when Gemini refuses the embedding model, as it did on the live site.

## 2026-12-25 — Sample files on the live site (0.4.1)
Source: developer, 2026-12-24 ("let us take the free way, add the sample files")

### Added
- Two invented files, a PDF and a Word document, can be uploaded with one click in the upload window.
### Changed
- The live site accepts these two files; other files still need the paid Gemini tier.

## 2026-12-24 — Answers from your own documents (0.4.0)
Source: developer, 2026-12-24 ("the main idea is that people get answers from their own document")

### Added
- Upload PDF, Word or text files and ask about them; the source shows the page, section or line.
- Uploaded files are visible only to the person who sent them and are deleted within 24 hours.
- Questions and answers in English; the page itself stays in Uzbek.
- 10 English test questions; results are in `eval/README.md`.
### Changed
- The page has three parts: documents, chat, and a source pane that opens on demand.
- On the live site uploads stay switched off until the paid Gemini tier is on (`UPLOADS=paid`).
### Fixed
- An answer that mixes languages or alphabets is written once more.
- Problems found by an independent review of uploads, such as one small file blocking the whole site.

## 2026-12-24 — Web page and live site (0.3.0)
Source: developer, 2026-12-24 (chose design 5, then confirmed that answers and history work on the live site)

### Added
- Live site: https://manba-ai.onrender.com. Asking a question needs an access code.
- A page with the document list, the answer with its exact clauses, and a light/dark switch. It adapts to phones.
- Question history, kept only in the visitor's browser, and anonymous daily statistics.
- Limits: 10 questions a minute per visitor, 5 at the same time, and a daily budget.
- `docs/DEPLOY.md`: how to deploy, check and roll back.
### Fixed
- Problems found by an independent review before launch, such as slow questions freezing the whole site.

## 2026-12-23 — Measured quality and correct answer language (0.2.0)

### Added
- A 40-question quality test, checked by the developer, that measures search and answers separately.
- 10 fresh questions to see whether a prompt fix also works outside the test set.
- First results, limits and a comparison with putting all documents in the prompt: `eval/README.md`.
### Fixed
- Russian questions are answered in Russian; before, some were answered in Uzbek.
- The sample tariff for early loan repayment now says the 1% is a fee.

## 2026-12-23 — Question-answering core (0.1.0)

### Added
- `POST /api/ask` answers in Uzbek or Russian from the sample documents and returns the exact clause as the source.
- Says "not found" when the documents have no answer, and shows both sources when two documents disagree.
- The server drops every source the model invents.
- 17 fictional Namuna Bank documents, split into 157 numbered passages, with a saved search index.
- `GET /health` returns the version. Tests run without an API key.
