CREATE OR REPLACE VIEW live_trading_signals AS
WITH live_1m_summaries AS (
    SELECT
        symbol,
        time_bucket('1 minute', tick_time) AS bucket,
        last(price, tick_time) AS close_price
    FROM market_ticks
    GROUP BY symbol, bucket
),
moving_averages AS (
    SELECT
        symbol,
        bucket,
        close_price,
        AVG(close_price) OVER (PARTITION BY symbol ORDER BY bucket ROWS BETWEEN 11 PRECEDING AND CURRENT ROW) AS sma_12,
        AVG(close_price) OVER (PARTITION BY symbol ORDER BY bucket ROWS BETWEEN 25 PRECEDING AND CURRENT ROW) AS sma_26
    FROM live_1m_summaries
),
macd_base AS (
    SELECT
        symbol,
        bucket,
        close_price,
        (sma_12 - sma_26) AS macd_hist,
        LAG(sma_12 - sma_26) OVER (PARTITION BY symbol ORDER BY bucket) AS prev_hist
    FROM moving_averages
)
SELECT
    symbol,
    bucket,
    close_price,
    ROUND(macd_hist::numeric, 4) AS macd_value,
    CASE
        WHEN prev_hist < 0 AND macd_hist > 0 THEN 'BUY '
        WHEN prev_hist > 0 AND macd_hist < 0 THEN 'SELL '
        ELSE 'HOLD'
    END AS trading_signal
FROM macd_base;


CREATE OR REPLACE VIEW live_vwap AS
SELECT
    symbol,
    time_bucket('1 minute', tick_time) AS bucket,
    ROUND(
        (SUM(price * volume) / NULLIF(SUM(volume), 0))::numeric,
        4
    ) AS vwap
FROM market_ticks
GROUP BY symbol, bucket
ORDER BY symbol, bucket;
