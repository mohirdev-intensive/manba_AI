# Decisions

Every decision someone could question later: a library, database, architecture,
hosting, data format, or an approach tried and rejected. Newest first.
Never edit an old entry: add a new one that supersedes it and say so.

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
