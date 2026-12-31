# The 10 test questions. For each one: did vector, hybrid and hybrid + rerank
# put the right chunks in their top 3, and what did the LLM answer?

from ai_labs.knowledge import Results
from ai_labs.store import connect
from answer import citation_problem, generate
from pg_search import db_index
from rerank import rerank

# Each question lists the chunks a good answer needs. Each group is one fact;
# any id in the group counts (the return policy is split over two chunks).
# An empty list means the answer is not in the articles.
QUESTIONS: list[tuple[str, list[set[str]]]] = [
    # Answerable from one chunk
    ("Can I return something I bought in the sale?", [{"returns-1", "returns-2"}]),
    ("I was charged twice for one order", [{"failed-payments-2"}]),
    ("How much does express delivery cost?", [{"delivery-options-3"}]),
    ("My parcel says delivered but it is not here", [{"order-tracking-4"}]),
    ("How long until I get my money back?", [{"refunds-2"}]),
    # Not in the articles: the right answer is "I don't know"
    ("Do you have a student discount?", []),
    ("What are the opening hours of your shop?", []),
    ("Can I add gift wrapping to my order?", []),
    # Needs two chunks
    (
        "I sent a return back. How long until the money is in my bank?",
        [{"returns-5"}, {"refunds-2"}],
    ),
    (
        "My card was declined. What else can I pay with?",
        [{"failed-payments-1"}, {"payment-methods-1"}],
    ),
]


# How many of the needed facts are in the top 3, like "1/2". "-" if none needed.
def hits(results: Results, needed: list[set[str]]) -> str:
    if not needed:
        return "-"
    found = {chunk.id for chunk, _ in results[:3]}
    return f"{sum(1 for group in needed if group & found)}/{len(needed)}"


if __name__ == "__main__":
    index = db_index(connect())
    totals = {"vector": 0, "hybrid": 0, "rerank": 0}

    for number, (question, needed) in enumerate(QUESTIONS, start=1):
        vector = index.vector.search(question, 3)
        hybrid = index.search(question, 10)
        reranked = rerank(question, hybrid, k=3)
        row = {"vector": vector, "hybrid": hybrid, "rerank": reranked}
        for name, results in row.items():
            found = {chunk.id for chunk, _ in results[:3]}
            totals[name] += sum(1 for group in needed if group & found)

        chunks = [chunk for chunk, _ in reranked]
        answer = generate(question, chunks)
        print(f"\n{number}. {question}")
        print(
            "   top 3 hits: "
            + "   ".join(
                f"{name} {hits(results, needed)}" for name, results in row.items()
            )
        )
        print(f"   sent: {', '.join(chunk.id for chunk in chunks)}")
        print(f"   answer: {answer.answer}")
        print(f"   sources: {', '.join(answer.sources) or 'none'}")
        print(f"   citations: {citation_problem(answer, chunks) or 'ok'}")

    needed_total = sum(len(needed) for _, needed in QUESTIONS)
    print(f"\nFacts found in the top 3 (of {needed_total}):")
    for name, total in totals.items():
        print(f"  {name:<7} {total}")
