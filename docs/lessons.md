# Lessons

One line per mistake that was corrected or gotcha that was found, plus the rule
that prevents it next time. Newest first.

<!--
- YYYY-MM-DD — <what happened> → Rule: <what we do from now on>
  e.g. 2026-12-20 — Deploy failed because .env was missing on the server → Rule: every new env var goes into .env.example in the same commit.
-->

- 2026-12-30 — The README promised deletion within 1–2 hours because the GitHub schedule said hourly, but it really ran about every 5 hours → Rule: do not promise a time that depends on another service's schedule before measuring it.
- 2026-12-29 — 1.1.0 was thought to be deployed, but Render had started no new deploy and `DATABASE_URL` was only in the local `.env` → Rule: a deploy is done when Render's Events shows the new commit as live and `/health` returns the new version.
- 2026-12-26 — README still said 0.5.0 in the submitted 1.0.0 → Rule: at every release search the README for the old version number.
- 2026-12-23 — The Gemini key was pasted into .env but the file was never saved, so the value stayed empty → Rule: check that a key is present (its length, never its value) before relying on it.
- 2026-12-23 — Building the index failed with HTTP 429: every text in a batch counts toward the free limit of 100 per minute → Rule: read the provider's error body for the exact limit before changing code.
- 2026-12-23 — The prompt did not say what to do when a question names no product, so two loan types were reported as a conflict → Rule: try real questions before release; passing unit tests with a fake model say nothing about the prompt.
- 2026-12-23 — The scoring rules would have passed an answer with the right number in the wrong language → Rule: read the passed answers too, not only the failed ones.
- 2026-12-23 — A tariff line said only "1%" without saying it is a fee; the developer caught it in review → Rule: every clause must make sense when read alone.
- 2026-12-24: The page followed the system dark theme although the developer had chosen a light design, so it looked changed without a request. Rule: do not add a look the developer has not seen and chosen.
- 2026-12-24 — Render sets FORWARDED_ALLOW_IPS=*, so uvicorn believes an X-Forwarded-For address the visitor typed, which defeats the per-visitor limit → Rule: start with `--no-proxy-headers` and test the limit on the live site with forged addresses.
- 2026-12-24 — Cutting retries from 3 to 2 made 2 of 40 questions fail when Google briefly returned 503 → Rule: retry quick failures, never repeat a timeout, and re-run the quality test after changing the client.
- 2026-12-24 — The developer chose sample B, but the page was built without its upload button and tabs → Rule: a chosen sample is a promise; if a part has to wait, ask before building, not after.
- 2026-12-24 — A limit was checked only after the whole file was read, so refusing a huge file was itself the attack → Rule: stop at the limit while reading, and test how long a refusal takes.
- 2026-12-24 — The provider suddenly refused our key with 403 while nothing in the code had changed → Rule: log and read the provider's own error text first, and do not leave the live demo for the last day.
- 2026-12-25 — The script passed an answer with the wrong currency ("сомов", the Kyrgyz som), and an older result has it too → Rule: a money fact in a test includes the currency, and passed answers are read as well.
- 2026-12-25 — The phone layout passed our checks with the document list closed; on a real phone, with the list open, the chat had almost no room → Rule: check a phone layout in every state, and on a real phone before the release.
- 2026-12-26 — A database that hangs stopped every page, because all pages share about 40 threads → Rule: for every outside service, limit how many requests may wait for it, and test with a server that accepts and never answers.
- 2026-12-26 — A new test for that passed without the fix too → Rule: switch the fix off once and see the test fail before trusting it.
