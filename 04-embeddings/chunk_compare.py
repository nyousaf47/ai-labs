from pathlib import Path

ARTICLES_DIR = Path(__file__).parent / "articles"


def load_articles() -> dict[str, str]:
    articles = {}
    for path in sorted(ARTICLES_DIR.glob("*.md")):
        articles[path.stem] = path.read_text()
    return articles


def chunk_fixed(text: str, size: int = 100, overlap: int = 20) -> list[str]:
    words = text.split()
    step = size - overlap
    chunks = []
    for start in range(0, len(words), step):
        chunk = words[start : start + size]
        chunks.append(" ".join(chunk))
        if start + size >= len(words):
            break
    return chunks


def chunk_by_heading(text: str) -> list[tuple[str, str]]:
    chunks = []
    heading = ""
    lines = []
    for line in text.splitlines():
        if line.startswith(("## ", "# ")):
            if lines:
                chunks.append((heading, " ".join(lines)))
            heading = line.lstrip("# ")
            lines = []
        elif line.strip():
            lines.append(line.strip())
    if lines:
        chunks.append((heading, " ".join(lines)))
    return chunks


def chunk_combined(
    text: str, size: int = 100, overlap: int = 20
) -> list[tuple[str, str]]:
    chunks = []
    for heading, section in chunk_by_heading(text):
        for piece in chunk_fixed(section, size, overlap):
            chunks.append((heading, piece))
    return chunks


def report(name: str, sizes: list[int]) -> None:
    average = sum(sizes) // len(sizes)
    print(
        f"{name:<9} {len(sizes):>3} chunks"
        f"   min {min(sizes):>3}   max {max(sizes):>3}   avg {average:>3}"
    )


if __name__ == "__main__":
    articles = load_articles()
    fixed_sizes = []
    heading_sizes = []
    combined_sizes = []
    for text in articles.values():
        fixed_sizes += [len(chunk.split()) for chunk in chunk_fixed(text)]
        heading_sizes += [len(t.split()) for _, t in chunk_by_heading(text)]
        combined_sizes += [len(t.split()) for _, t in chunk_combined(text)]

    report("fixed", fixed_sizes)
    report("heading", heading_sizes)
    report("combined", combined_sizes)
