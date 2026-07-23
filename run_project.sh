#!/bin/bash

# DBMS Lab Project: High-Frequency Financial Time-Series Database
# Automated Execution and Benchmarking Pipeline

export PGPASSWORD="quantpassword"

echo ""
echo "Building Schema and Hypertable..."
echo ""
psql -U postgres -h localhost -p 5433 -d quant_lab_db -f 1_schema_setup.sql

echo ""
echo ""
echo "Loading the Algorithmic Brain (Views)..."
echo " "
psql -U postgres -h localhost -p 5433 -d quant_lab_db -f 3_algo_signals.sql

echo ""
echo ""
echo "Seeding Initial Base Data..."
echo "Bulk-loading massive_market_data.csv into the database..."
echo " "
# Instantly bulk-load the CSV into the hypertable
psql -U postgres -h localhost -p 5433 -d quant_lab_db -c "\copy market_ticks FROM 'massive_market_data.csv' DELIMITER ',' CSV HEADER;"

# Sync the standard table with the same base data
psql -U postgres -h localhost -p 5433 -d quant_lab_db -c "INSERT INTO standard_market_ticks SELECT * FROM market_ticks;"

echo ""
echo ""
echo "Executing Synthetic Scaling (7.5+ Million Rows)..."
echo "This will take about 15-30 seconds. Please wait..."
echo ""
psql -U postgres -h localhost -p 5433 -d quant_lab_db -f 2_synthetic_scaling.sql

echo ""
echo ""
echo "Running Automated Performance Benchmarks..."
echo ""
python3 benchmark.py

echo ""
echo "Pipeline complete! The results have been saved to benchmark_results.txt."

unset PGPASSWORD
