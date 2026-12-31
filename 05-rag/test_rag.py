# Tests for the parts that need no model, no network and no key:
# chunk ids, keyword search, RRF, citation checks and the hit count.

from ai_labs.knowledge import Chunk, chunk_article, load_chunks
from answer import Answer, citation_problem
from hybrid import rrf
from keyword_search import KeywordIndex, tokenize
from questions import hits


def make_chunk(chunk_id: str, text: str = "") -> Chunk:
    return Chunk(id=chunk_id, doc=chunk_id.rsplit("-", 1)[0], heading="", text=text)


def test_chunk_ids_are_unique_and_carry_the_heading():
    chunks = load_chunks()
    assert len({chunk.id for chunk in chunks}) == len(chunks)
    assert all(chunk.text.startswith(f"{chunk.heading}: ") for chunk in chunks)


def test_long_section_is_split_and_keeps_its_heading():
    text = "# Title\n\n## Long part\n\n" + "word " * 150
    chunks = chunk_article("demo", text)
    assert [chunk.id for chunk in chunks] == ["demo-1", "demo-2"]
    assert all(chunk.heading == "Long part" for chunk in chunks)


def test_tokenize_lowercases_and_drops_punctuation():
    assert tokenize("Do you take PayPal?") == ["do", "you", "take", "paypal"]


# BM25 needs a few chunks: with only 2, a word in 1 of them gets weight 0.
def test_keyword_search_finds_exact_word_and_skips_no_match():
    chunks = [
        make_chunk("pay-1", "We accept PayPal and cards."),
        make_chunk("ship-1", "Delivery takes three days."),
        make_chunk("account-1", "Reset your password by email."),
    ]
    results = KeywordIndex(chunks).search("paypal")
    assert [chunk.id for chunk, _ in results] == ["pay-1"]


def test_rrf_prefers_a_chunk_both_lists_like():
    a, b, c = make_chunk("a-1"), make_chunk("b-1"), make_chunk("c-1")
    keyword = [(a, 9.0), (b, 5.0)]
    vector = [(c, 0.9), (b, 0.8)]
    merged = rrf(keyword, vector)
    assert merged[0][0].id == "b-1"
    assert round(merged[0][1], 4) == round(2 / 62, 4)


def test_citations_must_be_chunks_that_were_sent():
    sent = [make_chunk("refunds-2")]
    good = Answer(answerable=True, answer="5 to 7 days.", sources=["refunds-2"])
    invented = Answer(answerable=True, answer="5 days.", sources=["refunds-9"])
    no_source = Answer(answerable=True, answer="5 days.", sources=[])
    unknown = Answer(answerable=False, answer="I don't know.", sources=[])
    assert citation_problem(good, sent) is None
    assert "not sent" in citation_problem(invented, sent)
    assert citation_problem(no_source, sent) == "answers without a source"
    assert citation_problem(unknown, sent) is None


def test_hits_counts_facts_in_the_top_3():
    results = [(make_chunk(i), 1.0) for i in ["x-1", "refunds-2", "y-1", "returns-5"]]
    assert hits(results, [{"refunds-2"}]) == "1/1"
    assert hits(results, [{"returns-5"}, {"refunds-2"}]) == "1/2"
    assert hits(results, []) == "-"
