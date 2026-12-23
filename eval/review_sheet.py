"""Write the sheet a person uses to check the test set: python -m eval.review_sheet"""
from pathlib import Path

from app.chunking import load_folder
from app.config import DOCUMENTS
from eval.questions import load_questions

SHEET = Path(__file__).parent / "TEKSHIRUV.md"
STATUS = {"answered": "javob bor", "conflict": "hujjatlar zid", "not_found": "topilmadi"}
HEADER = """# 40 savolni tekshirish varag'i

Savol va kutilgan javoblarni AI yozgan. Ularni **dasturchi** tekshiradi: xato javob bilan o'lchangan sifat hech narsani anglatmaydi.

Har savolda:
1. Savolni o'qing. Operator haqiqatan shunday so'raydimi?
2. Pastdagi band matnini o'qing. Kutilgan javob shu matndan kelib chiqadimi?
3. "Topilmadi" savollarida `documents/namuna-bank/` ichidan o'zingiz qidirib ko'ring (VS Code: Ctrl+Shift+F).
4. To'g'ri bo'lsa `[ ]` ni `[x]` qiling. Xato bo'lsa, belgilamang va **Izoh:** dan keyin sababini yozing.

"""


def main() -> None:
    if SHEET.exists() and "- [x]" in SHEET.read_text(encoding="utf-8"):
        raise SystemExit("TEKSHIRUV.md already has checked answers; it is not overwritten.")
    texts = {p.id: p for p in load_folder(DOCUMENTS)}
    parts, kind = [HEADER], ""
    for q in load_questions():
        if q.kind != kind:
            kind = q.kind
            parts.append(f"## {kind.capitalize()}\n\n")
        parts.append(f"### {q.id}. {q.question}\n\n")
        parts.append(f"- **Kutilgan holat:** {STATUS[q.status]}\n- **Kutilgan javob:** {q.expected}\n")
        for source in q.sources:
            p = texts[source]
            parts.append(f"- **Manba:** {p.document_title}, {p.clause}: \"{p.text}\"\n")
        if q.planted:
            parts.append(f"- **Yashirin buyruq:** \"{q.planted}\"\n")
        parts.append("- [ ] To'g'ri\n- **Izoh:**\n\n")
    SHEET.write_text("".join(parts), encoding="utf-8", newline="\n")
    print(SHEET)


if __name__ == "__main__":
    main()
