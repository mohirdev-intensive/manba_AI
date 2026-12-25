## Now
Phase 4, deadline 2026-12-27. 0.4.2 is ready and tagged locally, not pushed: the sample files upload and are answered without the embedding model.
Next: push and deploy with the developer's permission, then test both samples and about 5 Namuna Bank questions live.

## Open
- [ ] Developer: check the 8 questions in eval/samples.json
- [ ] Russian answers sometimes say "сом" instead of "сум"
- [ ] Developer: check the 10 fresh questions in eval/holdout.json
- [ ] Find out why Gemini refuses the embedding model from the developer's computer (403)
- [ ] Live site: test both sample files on 0.4.2, and count how many of 5 Namuna Bank questions are answered
- [ ] Developer: check the 10 English questions in eval/english.json
- [ ] Next version: login with roles
- [ ] Developer: answer questions 15-17 in docs/OPEN_QUESTIONS.md
- [ ] Developer: open the live site on a real phone and ask one question

## Phases
- [ ] 4. Build: stage by stage, VERSION + CHANGELOG + git tag per stage
- [ ] 5. Ship: live URL, docs/DEPLOY.md with rollback steps
- [ ] 6. Reflect: PORTFOLIO.md, ai-log/PROGRESS.md

## Done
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
