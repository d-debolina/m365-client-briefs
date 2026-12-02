-- GUIDE: one PostgreSQL store for hybrid (keyword + vector) retrieval with citations and dates.
-- Azure Database for PostgreSQL flexible server. Allow-list the extensions first
-- (server parameter azure.extensions = VECTOR, PG_DISKANN), then create them per database.
CREATE EXTENSION IF NOT EXISTS vector;
CREATE EXTENSION IF NOT EXISTS pg_diskann;   -- optional; HNSW from pgvector is fine for small corpora

CREATE TABLE source_chunk (
    chunk_id       text PRIMARY KEY,
    tenant_id      text        NOT NULL DEFAULT 'fabrikam',   -- ready for "license to other agencies"
    source_type    text        NOT NULL CHECK (source_type IN ('supplier_email','fact_sheet','voice_note','publication','sharepoint_doc','booking')),
    source_url     text        NOT NULL,
    source_date    date        NOT NULL,                       -- shown next to every claim
    hotel          text,
    city           text,
    allowed_roles  text[]      NOT NULL,                       -- Entra app roles allowed to see this chunk
    content        text        NOT NULL,
    content_tsv    tsvector GENERATED ALWAYS AS (to_tsvector('english', content)) STORED,
    embedding      vector(1536)                                -- text-embedding-3-small
);
CREATE INDEX ON source_chunk USING gin (content_tsv);
CREATE INDEX ON source_chunk USING diskann (embedding vector_cosine_ops);
CREATE INDEX ON source_chunk (tenant_id, source_date);

-- Hybrid query. $1 = question text, $2 = question embedding, $3 = caller's roles (from the Entra token),
-- $4 = tenant. Filters run BEFORE ranking, so a chunk the caller can't see never reaches the model.
WITH allowed AS (
    SELECT * FROM source_chunk
    WHERE tenant_id = $4 AND allowed_roles && $3::text[]
),
kw AS (
    SELECT chunk_id, row_number() OVER (ORDER BY ts_rank_cd(content_tsv, q) DESC) AS r
    FROM allowed, websearch_to_tsquery('english', $1) q
    WHERE content_tsv @@ q
    LIMIT 40
),
vec AS (
    SELECT chunk_id, row_number() OVER (ORDER BY embedding <=> $2) AS r
    FROM allowed
    ORDER BY embedding <=> $2
    LIMIT 40
),
fused AS (
    SELECT chunk_id, sum(1.0 / (60 + r)) AS rrf
    FROM (SELECT * FROM kw UNION ALL SELECT * FROM vec) u
    GROUP BY chunk_id
)
SELECT c.chunk_id, c.source_type, c.source_date, c.source_url, c.content,
       f.rrf * CASE WHEN current_date - c.source_date < 90 THEN 1.15 ELSE 1 END AS score
FROM fused f JOIN allowed c USING (chunk_id)
ORDER BY score DESC
LIMIT 5;

-- Expertise finder: plain SQL over bookings, no LLM involved.
-- SELECT advisor, count(*) AS bookings_24m, round(avg(client_rating),1) AS avg_rating
-- FROM booking WHERE hotel_id = $1 AND check_in > current_date - interval '24 months'
-- GROUP BY advisor ORDER BY sum(CASE WHEN check_in > current_date - interval '12 months' THEN 1 ELSE 0.5 END) * avg(client_rating) DESC
-- LIMIT 3;
