## Now
Phase 4: Stage 1 (0.1.0) is done, the API answers questions with sources. Deadline: 2026-12-27.
Next step: Stage 2 (0.2.0), the 40-question quality test. No search or prompt tuning before it exists.

## Open
- [ ] Developer: read the sample documents and check that the four planned conflicts are the only ones
- [ ] Developer: note the daily free limit of gemini-3.5-flash-lite in AI Studio
- [ ] Stage 2: write 40 questions; the developer checks the expected answers and clauses
- [ ] Stage 2: script that measures retrieval and answers separately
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
