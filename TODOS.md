## Now
Phase 4, deadline 2026-12-27. 0.4.2 is live: both sample files upload there and are answered without the embedding model.
On 2026-12-25 the developer tested it on a real phone: 5 of 5 Namuna Bank questions right, but the phone layout leaves too little room for the chat.
Next: the developer picks a phone layout in docs/design/telefon.html; then build it.

## Open
- [ ] Developer: check the 8 questions in eval/samples.json
- [ ] Russian answers sometimes say "сом" instead of "сум"
- [ ] Developer: check the 10 fresh questions in eval/holdout.json
- [ ] Find out why Gemini refuses the embedding model from the developer's computer (403)
- [ ] Phone layout: developer picks A, B or C in docs/design/telefon.html
- [ ] Language switch for the page (Uzbek, Russian, English), asked for by the developer
- [ ] Developer: check the 10 English questions in eval/english.json
- [ ] Next version: login with roles
- [ ] Developer: answer questions 15-17 in docs/OPEN_QUESTIONS.md

## Phases
- [ ] 4. Build: stage by stage, VERSION + CHANGELOG + git tag per stage
- [ ] 5. Ship: live URL, docs/DEPLOY.md with rollback steps
- [ ] 6. Reflect: PORTFOLIO.md, ai-log/PROGRESS.md

## Done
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
