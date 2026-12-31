# eval.py: measures retrieval and answer quality on a fixed test set
import csv
import time
from pathlib import Path
from rag.loader import load_pdf
from rag.chunker import chunk_pages
from rag.store import index_chunks, reset, search
from rag.qa import answer

# keyword = text a correct answer must contain (None = the PDF can't answer it)
TESTS = [
    {"q": "Who introduced the Fibonacci series to Europe?", "keyword": "Leonardo"},
    {"q": "In which year was Liber Abaci written?", "keyword": "1202"},
    # TODO: add 13 to 18 more answerable questions from your PDF
    {"q": "What is the capital of France?", "keyword": None},
    {"q": "Who won the 2018 football world cup?", "keyword": None},
    # TODO: add 2 to 3 more unanswerable questions
]

BASE_DIR = Path(__file__).parent
reset()
index_chunks(chunk_pages(load_pdf(BASE_DIR / "data" / "fs.pdf")))

rows, hit, acc, refused = [], 0, 0, 0
n_ans = sum(1 for t in TESTS if t["keyword"])
n_unans = len(TESTS) - n_ans

for t in TESTS:
    hits = search(t["q"], k=4)
    best = hits[0]["distance"] if hits else None
    text = answer(t["q"])["answer"].lower()

    if t["keyword"]:
        kw = t["keyword"].lower()
        r_ok = any(kw in h["text"].lower() for h in hits)
        a_ok = kw in text
        hit += r_ok
        acc += a_ok
        rows.append([t["q"], "answerable", r_ok, a_ok, best])
    else:
        ok = "not found in the document" in text
        refused += ok
        rows.append([t["q"], "unanswerable", "-", ok, best])

    print(f"{rows[-1][1]:<12} retrieval={rows[-1][2]!s:<5} answer={rows[-1][3]!s:<5} dist={best} | {t['q']}")
    time.sleep(5)   # stay under the free-tier rate limit

print("\n--- RESULTS ---")
print(f"Retrieval hit rate : {hit}/{n_ans} = {hit / max(n_ans, 1):.0%}")
print(f"Answer accuracy    : {acc}/{n_ans} = {acc / max(n_ans, 1):.0%}")
print(f"Correct refusals   : {refused}/{n_unans} = {refused / max(n_unans, 1):.0%}")

with open(BASE_DIR / "eval_results.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["question", "type", "retrieval_ok", "answer_ok", "best_distance"])
    w.writerows(rows)
    