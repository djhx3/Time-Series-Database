INSERT INTO standard_market_ticks (tick_time, symbol, price, volume)
SELECT tick_time - (interval '7 days' * i), symbol, price, volume
FROM standard_market_ticks, generate_series(1, 50) as i;


INSERT INTO market_ticks (tick_time, symbol, price, volume)
SELECT tick_time - (interval '7 days' * i), symbol, price, volume
FROM market_ticks, generate_series(1, 50) as i;

CALL refresh_continuous_aggregate('market_1m_summaries', NULL, NULL);
