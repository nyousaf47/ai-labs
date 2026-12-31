from pathlib import Path
from typing import Protocol

from pydantic import BaseModel

# The T04 help articles. They stay in the T04 folder; every lab reads them here.
ARTICLES_DIR = Path(__file__).resolve().parents[2] / "04-embeddings" / "articles"
CHUNK_SIZE = 100
CHUNK_OVERLAP = 20


# One searchable piece of an article. The id (like "refunds-2") is what the
# LLM cites. The text starts with the heading, the T04 "context" method.
class Chunk(BaseModel):
    id: str
    doc: str
    heading: str
    text: str


# A search result list: each chunk with its score, best first.
Results = list[tuple[Chunk, float]]


# Anything with this search() method can be used as an index: in memory or in
# Postgres. Like a TypeScript interface.
class SearchIndex(Protocol):
    def search(self, question: str, k: int = 10) -> Results: ...


# Read every article: file name without ".md" -> full text.
def load_articles(folder: Path = ARTICLES_DIR) -> dict[str, str]:
    return {path.stem: path.read_text() for path in sorted(folder.glob("*.md"))}


# Cut words into pieces of `size` words; each piece repeats the last
# `overlap` words of the one before.
def chunk_fixed(
    text: str, size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP
) -> list[str]:
    words = text.split()
    step = size - overlap
    pieces = []
    for start in range(0, len(words), step):
        pieces.append(" ".join(words[start : start + size]))
        if start + size >= len(words):
            break
    return pieces


# Cut an article at every "#" or "##" heading: (heading, section text) pairs.
def chunk_by_heading(text: str) -> list[tuple[str, str]]:
    sections = []
    heading = ""
    lines = []
    for line in text.splitlines():
        if line.startswith(("## ", "# ")):
            if lines:
                sections.append((heading, " ".join(lines)))
            heading = line.lstrip("# ")
            lines = []
        elif line.strip():
            lines.append(line.strip())
    if lines:
        sections.append((heading, " ".join(lines)))
    return sections


# The T04 winner: cut by heading, split long sections, put the heading back
# into the text. Ids count from 1 inside each article.
def chunk_article(doc: str, text: str) -> list[Chunk]:
    chunks = []
    for heading, section in chunk_by_heading(text):
        for piece in chunk_fixed(section):
            chunks.append(
                Chunk(
                    id=f"{doc}-{len(chunks) + 1}",
                    doc=doc,
                    heading=heading,
                    text=f"{heading}: {piece}",
                )
            )
    return chunks


# All chunks of all articles, in a fixed order.
def load_chunks(folder: Path = ARTICLES_DIR) -> list[Chunk]:
    chunks = []
    for doc, text in load_articles(folder).items():
        chunks += chunk_article(doc, text)
    return chunks
