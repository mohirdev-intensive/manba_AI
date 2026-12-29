## Now
1.0.0 is submitted (2026-12-26). 1.1.0 is live (2026-12-29): the developer restarted the service and the uploaded document was still there.
Next: check that the hourly wake workflow really runs, then choose between 1.2.0 (login) and review questions.

## Open
- [ ] Developer: check the 8 questions in eval/samples.json
- [ ] Russian answers sometimes say "сом" instead of "сум"
- [ ] Developer: check the 10 fresh questions in eval/holdout.json
- [ ] Find out why Gemini refuses the embedding model from the developer's computer (403)
- [ ] Developer: read the Russian and English page texts in app/static/texts.js
- [ ] Developer: check the 10 English questions in eval/english.json
- [ ] The hourly "wake the site" workflow had no runs 4 hours after the push: run it once by hand, check the schedule again
- [ ] Every database call adds about 1.3 s on the live site: decide whether a connection pool is worth it
- [ ] 1.2.0: login with roles
- [ ] Developer: answer questions 15-17 in docs/OPEN_QUESTIONS.md

## Phases
- [ ] 7. After the submission: 1.2.0

## Done
- [x] Uploaded documents survive a restart, checked on the live site: PostgreSQL with pgvector (1.1.0)
- [x] Submitted by the developer (1.0.0)
- [x] Phase 6. Reflect: PORTFOLIO.md, ai-log/PROGRESS.md (1.0.0)
- [x] Phase 5. Ship: live URL, docs/DEPLOY.md with rollback steps (0.5.0)
- [x] Phase 4. Build (0.5.0)
- [x] Own files on the free tier with a warning (0.5.0)
- [x] Phone layout C and page language switch (0.5.0)
- [x] Live test on a real phone (0.4.2)
- [x] Sample files work without the embedding model (0.4.2)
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
