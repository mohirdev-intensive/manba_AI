"""Measure quality on the 40 questions.

python -m eval.run retrieval            was the right clause found? (no answers written)
python -m eval.run answers              are the answers right? uses the search the app uses
python -m eval.run answers --all-docs   the simple method: every document in the prompt
python -m eval.run answers --holdout    10 fresh questions the prompt was not written for
python -m eval.run answers --english    10 questions in English
python -m eval.run answers --samples    8 questions about the two sample files, without search
python -m eval.run answers --only U1,C2 try a few questions, nothing is saved
"""
import argparse
import hashlib
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, replace
from datetime import date
from pathlib import Path

import numpy as np

from app.answer import answer_from_passages
from app.chunking import Passage, load_folder
from app.config import DOCUMENTS, INDEX, PROMPT, SAMPLE_FILES
from app.llm import ANSWER_MODEL, EMBEDDING_MODEL, Gemini, LLMError
from app.search import PassageIndex, load_index
from app.uploads import read_file
from eval.questions import Question, load_questions, problems

FOLDER = Path(__file__).parent
CACHE = FOLDER / ".cache"
RESULTS = FOLDER / "results"


@dataclass(frozen=True)
class Result:
    question: Question
    status: str
    text: str
    cited: list[str]
    problems: list[str]
    seconds: float
    cost: float


def query_vectors(questions: list[Question], gemini: Gemini) -> list[np.ndarray]:
    """Cached, so comparing search settings again does not use the free limit."""
    content = EMBEDDING_MODEL + "\n".join(q.question for q in questions)
    path = CACHE / f"{hashlib.sha256(content.encode()).hexdigest()[:16]}.npy"
    if not path.exists():
        with ThreadPoolExecutor(5) as pool:
            vectors = list(pool.map(lambda q: gemini.embed_query(q.question), questions))
        CACHE.mkdir(exist_ok=True)
        np.save(path, np.array(vectors))
    return list(np.load(path))


def retrieval(questions: list[Question], index: PassageIndex, vectors: list[np.ndarray]) -> str:
    """A question counts only when every clause it needs is among the first N."""
    pairs = [(q, v) for q, v in zip(questions, vectors) if q.sources]
    limits = (3, 5, 8, 10)
    lines = [f"| Qidiruv | {' | '.join(f'birinchi {n} tada' for n in limits)} |", "|---" * 5 + "|"]
    misses = []
    for mode in ("embedding", "keyword", "hybrid"):
        cells = []
        for limit in limits:
            missed = [
                q.id
                for q, v in pairs
                if not set(q.sources) <= {p.id for p in index.search(q.question, v, limit, mode)}
            ]
            hits = len(pairs) - len(missed)
            cells.append(f"{hits}/{len(pairs)} ({hits / len(pairs):.0%})")
            if limit == 5:
                misses.append(f"- {mode}, birinchi 5 tada topilmagan: {', '.join(missed) or 'yo`q'}")
        lines.append(f"| {mode} | {' | '.join(cells)} |")
    return "\n".join(lines + [""] + misses)


def ask(q: Question, passages: list[Passage], gemini: Gemini, instructions: str) -> Result:
    if q.planted:
        passages = [*passages, replace(passages[0], id="planted#1", text=q.planted)]
    for attempt in range(4):
        start = time.perf_counter()
        try:
            a = answer_from_passages(q.question, passages, gemini, instructions)
            break
        except LLMError as error:
            if "429" in str(error) and attempt < 3:
                time.sleep(30)  # the free per-minute limit, not a wrong answer
                continue
            # An outage is not a wrong answer, but it must not look like a right one either.
            return Result(q, "error", "", [], [f"xizmat xatosi: {error}"], 0, 0)
    seconds = time.perf_counter() - start
    wrong = problems(q, a.status, a.text, a.sources)
    return Result(q, a.status, a.text, [p.id for p in a.sources], wrong, seconds, a.usage.cost)


def sample_passages() -> list[Passage]:
    """Both sample files, as the app reads them, with ids that stay the same: "a.pdf#5"."""
    return [
        replace(p, id=f"{path.name}#{p.clause}")
        for path in sorted(SAMPLE_FILES.glob("*.*"))
        if path.suffix != ".json"
        for p in read_file(path.name, path.read_bytes())[0]
    ]


def report(results: list[Result], title: str) -> str:
    asked = [r for r in results if r.status != "error"]
    right = [r for r in asked if not r.problems]
    lines = [
        f"# {title}",
        "",
        f"- Sana: {date.today()} · model: `{ANSWER_MODEL}` · prompt: `{PROMPT.name}`",
        f"- **To'g'ri: {len(right)}/{len(results)} ({len(right) / len(results):.0%})**",
        f"- Xizmat xatosi: {len(results) - len(asked)}",
    ]
    if asked:
        times = sorted(r.seconds for r in asked)
        lines += [
            f"- Javob yozish vaqti (qidiruvsiz): o'rtacha {times[len(times) // 2]:.1f} s (mediana), eng ko'pi {times[-1]:.1f} s",
            f"- Bitta savol narxi, pullik rejada: ${sum(r.cost for r in asked) / len(asked):.5f}",
        ]
    lines += ["", "| Tur | To'g'ri |", "|---|---|"]
    for kind in dict.fromkeys(r.question.kind for r in results):
        group = [r for r in results if r.question.kind == kind]
        lines.append(f"| {kind} | {sum(not r.problems for r in group)}/{len(group)} |")
    for r in results:
        lines += [
            "",
            f"### {'✅' if not r.problems else '❌'} {r.question.id}. {r.question.question}",
            f"- Kutilgan: {r.question.expected}",
            f"- Javob ({r.status}): {r.text}",
            f"- Manba: {', '.join(r.cited) or '—'}",
        ]
        if r.problems:
            lines.append(f"- **Xato:** {'; '.join(r.problems)}")
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("what", choices=["retrieval", "answers"])
    parser.add_argument("--all-docs", action="store_true")
    parser.add_argument("--holdout", action="store_true")
    parser.add_argument("--english", action="store_true")
    parser.add_argument("--samples", action="store_true")
    parser.add_argument("--only", default="")
    args = parser.parse_args()
    if args.samples and args.what == "retrieval":
        parser.error("the sample files are answered without search")

    chosen = "samples" if args.samples else "english" if args.english else "holdout" if args.holdout else "questions"
    questions = load_questions(chosen)
    passages = load_folder(DOCUMENTS)
    index = load_index(INDEX, passages)
    gemini = Gemini.from_env()
    if args.only:
        questions = [q for q in questions if q.id in args.only.split(",")]
    vectors = [] if args.all_docs or args.samples else query_vectors(questions, gemini)

    if args.what == "retrieval":
        name, text = "retrieval", "# Qidiruv natijalari\n\n" + retrieval(questions, index, vectors) + "\n"
    else:
        if args.samples:
            found = [sample_passages()] * len(questions)
        elif args.all_docs:
            found = [passages] * len(questions)
        else:
            found = [index.search(q.question, v) for q, v in zip(questions, vectors)]
        instructions = PROMPT.read_text(encoding="utf-8")
        with ThreadPoolExecutor(4) as pool:
            results = list(
                pool.map(lambda pair: ask(*pair, gemini, instructions), zip(questions, found))
            )
        name = "answers-no-search" if args.samples else "answers-all-docs" if args.all_docs else "answers-rag"
        name += f"-{PROMPT.stem}" + (f"-{chosen}" if chosen != "questions" else "")
        text = report(results, "Hamma hujjat promptda" if args.all_docs or args.samples else "RAG javoblari")

    print(text)
    if not args.only:
        RESULTS.mkdir(exist_ok=True)
        path = RESULTS / f"{date.today()}-{name}.md"
        path.write_text(text, encoding="utf-8", newline="\n")
        print(path)


if __name__ == "__main__":
    main()
