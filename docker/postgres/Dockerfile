# PostgreSQL 18 with two extensions:
# - pgvector: vector search (already in the base image)
# - pg_textsearch: BM25 keyword search, built from its source release
# Pinned by digest: the tag can be re-published, the digest is always the
# same image. The digest covers both amd64 and arm64 (Apple silicon).
FROM pgvector/pgvector:1.0.0-pg18-trixie@sha256:63e9cea029fb69c2afb405eadc3e39e40d0619028d7745d203c04fd3352d3f2d

ARG PG_TEXTSEARCH_VERSION=1.6.1
ARG PG_TEXTSEARCH_SHA256=bf4770a05137419ff94e8bde451c28b7b08aa8d8aa195b3a0a0bc1cb95b62746

# Download the release, check it is the exact file we expect, build and install
# it, then remove the build tools so the image stays small.
RUN set -eux; \
    apt-get update; \
    apt-get install -y --no-install-recommends \
        build-essential ca-certificates curl postgresql-server-dev-18; \
    curl -fsSL -o /tmp/pg_textsearch.tar.gz \
        "https://github.com/timescale/pg_textsearch/releases/download/v${PG_TEXTSEARCH_VERSION}/pg_textsearch-${PG_TEXTSEARCH_VERSION}.tar.gz"; \
    echo "${PG_TEXTSEARCH_SHA256}  /tmp/pg_textsearch.tar.gz" | sha256sum -c -; \
    tar -xzf /tmp/pg_textsearch.tar.gz -C /tmp; \
    make -C "/tmp/pg_textsearch-${PG_TEXTSEARCH_VERSION}" -j"$(nproc)"; \
    make -C "/tmp/pg_textsearch-${PG_TEXTSEARCH_VERSION}" install; \
    apt-get purge -y --auto-remove build-essential curl postgresql-server-dev-18; \
    rm -rf /var/lib/apt/lists/* /tmp/pg_textsearch*
