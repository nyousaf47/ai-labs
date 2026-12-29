from chunk_compare import (
    chunk_by_heading,
    chunk_combined,
    chunk_fixed,
    load_articles,
)

ARTICLE = """# Returns

## Our policy

Return items within 30 days.

## Send it back

Print the label.
Drop off the parcel.
"""


def test_fixed_repeats_the_overlap():
    words = [str(n) for n in range(10)]
    chunks = chunk_fixed(" ".join(words), size=5, overlap=2)
    assert chunks == ["0 1 2 3 4", "3 4 5 6 7", "6 7 8 9"]


def test_short_text_is_one_chunk():
    assert chunk_fixed("Print the label.") == ["Print the label."]


def test_heading_gives_one_chunk_per_section():
    assert chunk_by_heading(ARTICLE) == [
        ("Our policy", "Return items within 30 days."),
        ("Send it back", "Print the label. Drop off the parcel."),
    ]


def test_combined_splits_only_long_sections():
    chunks = chunk_combined(ARTICLE, size=5, overlap=1)
    assert chunks == [
        ("Our policy", "Return items within 30 days."),
        ("Send it back", "Print the label. Drop off"),
        ("Send it back", "off the parcel."),
    ]


def test_real_articles_lose_no_text():
    for text in load_articles().values():
        for heading, section in chunk_by_heading(text):
            pieces = [t for h, t in chunk_combined(text) if h == heading]
            words = pieces[0].split()
            for piece in pieces[1:]:
                words += piece.split()[20:]
            assert words == section.split()
            assert all(0 < len(piece.split()) <= 100 for piece in pieces)
