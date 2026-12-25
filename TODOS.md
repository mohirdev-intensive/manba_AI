## Now
Phase 4: Stage 4 (0.4.0) is built: document upload, the three-part page and English questions. Deadline: 2026-12-27.
0.4.1 is live. The PDF sample works there; the Word sample did not upload. Its reading works locally, and Gemini answers the same request with 200 or 403 in turn, and the live page shows the message for a refused provider request. Questions are answered. Next: store the vectors of the two sample files in advance, so uploading them needs no Gemini call (0.4.2).

## Open
- [ ] Developer: check the 10 fresh questions in eval/holdout.json
- [ ] Find out why Gemini refuses the embedding model from the developer's computer (403)
- [ ] Live site: upload bino-qoidalari.docx and ask about it (the PDF sample is done)
- [ ] Developer: check the 10 English questions in eval/english.json
- [ ] Next version: login with roles
- [ ] Developer: answer questions 15-17 in docs/OPEN_QUESTIONS.md
- [ ] Developer: open the live site on a real phone and ask one question

## Phases
- [ ] 4. Build: stage by stage, VERSION + CHANGELOG + git tag per stage
- [ ] 5. Ship: live URL, docs/DEPLOY.md with rollback steps
- [ ] 6. Reflect: PORTFOLIO.md, ai-log/PROGRESS.md

## Done
- [x] Sample files on the live site (0.4.1)
- [x] Stage 4: document upload, three-part page, independent review, English questions (0.4.0)
- [x] Stage 3: page, history, limits, independent review and live site (0.3.0)
- [x] Stage 2: 40-question quality test, search choice and answer language (0.2.0)
- [x] Stage 1: question-answering core with checked citations (0.1.0)
- [x] Phase 3: stack, architecture and stages confirmed by the developer (0.0.0)
- [x] Phase 2: research with sources, developer tested ChatGPT and NotebookLM (0.0.0)
- [x] Phase 1: brainstorm, open questions and PRD v0.1 confirmed (0.0.0)
- [x] Choose the project: idea 3, AI assistant (0.0.0)
- [x] Create the repo from the template and adapt it (0.0.0)
