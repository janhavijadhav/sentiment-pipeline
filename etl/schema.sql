CREATE TABLE IF NOT EXISTS products (
    id          SERIAL PRIMARY KEY,
    product_id  VARCHAR(50) UNIQUE NOT NULL,
    name        VARCHAR(255) NOT NULL,
    category    VARCHAR(100),
    created_at  TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS reviews (
    id              SERIAL PRIMARY KEY,
    review_id       VARCHAR(50) UNIQUE NOT NULL,
    product_id      VARCHAR(50) REFERENCES products(product_id),
    reviewer_name   VARCHAR(100),
    review_text     TEXT NOT NULL,
    rating          SMALLINT CHECK (rating BETWEEN 1 AND 5),
    source          VARCHAR(50),
    created_at      TIMESTAMPTZ DEFAULT NOW(),
    ingested_at     TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS sentiment_results (
    id              SERIAL PRIMARY KEY,
    review_id       VARCHAR(50) REFERENCES reviews(review_id),
    label           VARCHAR(20) NOT NULL,
    score           FLOAT NOT NULL,
    model_version   VARCHAR(100),
    processed_at    TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS pipeline_runs (
    id              SERIAL PRIMARY KEY,
    run_id          VARCHAR(100) UNIQUE NOT NULL,
    status          VARCHAR(20),
    records_in      INTEGER DEFAULT 0,
    records_out     INTEGER DEFAULT 0,
    errors          INTEGER DEFAULT 0,
    started_at      TIMESTAMPTZ DEFAULT NOW(),
    finished_at     TIMESTAMPTZ
);

CREATE INDEX IF NOT EXISTS idx_reviews_product_id ON reviews(product_id);
CREATE INDEX IF NOT EXISTS idx_sentiment_review_id ON sentiment_results(review_id);
CREATE INDEX IF NOT EXISTS idx_sentiment_label ON sentiment_results(label);
CREATE INDEX IF NOT EXISTS idx_reviews_created_at ON reviews(created_at);
