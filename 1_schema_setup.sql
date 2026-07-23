CREATE EXTENSION IF NOT EXISTS timescaledb;

DROP TABLE IF EXISTS standard_market_ticks CASCADE;
DROP TABLE IF EXISTS market_ticks CASCADE;
DROP MATERIALIZED VIEW IF EXISTS market_1m_summaries CASCADE;


CREATE TABLE standard_market_ticks (
    tick_time TIMESTAMPTZ NOT NULL,
    symbol VARCHAR(10) NOT NULL,
    price DOUBLE PRECISION NOT NULL,
    volume INT NOT NULL
);

CREATE INDEX ix_std_symbol_time ON standard_market_ticks (symbol, tick_time DESC);


CREATE TABLE market_ticks (
    tick_time TIMESTAMPTZ NOT NULL,
    symbol VARCHAR(10) NOT NULL,
    price DOUBLE PRECISION NOT NULL,
    volume INT NOT NULL
);

SELECT create_hypertable('market_ticks', 'tick_time');
CREATE INDEX ix_symbol_time ON market_ticks (symbol, tick_time DESC);


CREATE MATERIALIZED VIEW market_1m_summaries
WITH (timescaledb.continuous) AS
SELECT 
    time_bucket('1 minute', tick_time) AS bucket,
    symbol,
    FIRST(price, tick_time) AS open_price,
    MAX(price) AS high_price,
    MIN(price) AS low_price,
    LAST(price, tick_time) AS close_price,
    SUM(volume) AS total_volume
FROM market_ticks
GROUP BY bucket, symbol;