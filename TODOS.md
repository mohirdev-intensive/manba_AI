## Now
Phase 4, Stage 2 (0.2.0): the 40 questions and the measuring script are written, not yet run as a full test. Deadline: 2026-12-27.
Next step: the developer checks eval/TEKSHIRUV.md, then we measure and only after that tune.

## Open
- [ ] Developer: read the sample documents and check that the four planned conflicts are the only ones
- [ ] Developer: note the daily free limit of gemini-3.5-flash-lite in AI Studio
- [ ] Developer: check the 40 questions in eval/TEKSHIRUV.md
- [ ] Stage 2: run the full test and save the first results before any tuning
- [ ] Stage 2: known miss, a Russian question was answered in Uzbek (R2)
- [ ] Stage 2: compare embedding, keyword and hybrid search, and the number of passages
- [ ] Stage 2: known miss, the early loan repayment conflict is not noticed (02, 1.2 is not in the top 5)
- [ ] Stage 2: known miss, the answer sometimes mixes Cyrillic words into Uzbek text
- [ ] Stage 2: compare with whole documents in the prompt (F6a)

## Phases
- [ ] 4. Build: stage by stage, VERSION + CHANGELOG + git tag per stage
- [ ] 5. Ship: live URL, docs/DEPLOY.md with rollback steps
- [ ] 6. Reflect: PORTFOLIO.md, ai-log/PROGRESS.md

## Done
- [x] Stage 1: question-answering core with checked citations (0.1.0)
- [x] Phase 3: stack, architecture and stages confirmed by the developer (0.0.0)
- [x] Phase 2: research with sources, developer tested ChatGPT and NotebookLM (0.0.0)
- [x] Phase 1: brainstorm, open questions and PRD v0.1 confirmed (0.0.0)
- [x] Choose the project: idea 3, AI assistant (0.0.0)
- [x] Create the repo from the template and adapt it (0.0.0)
