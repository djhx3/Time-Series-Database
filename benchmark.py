import psycopg2
import time

def run_benchmark():
    print("Connecting to database for automated benchmarking...")
    conn = psycopg2.connect(
        dbname="quant_lab_db",
        user="postgres",
        password="quantpassword",
        host="localhost",
        port="5433"
    )
    cursor = conn.cursor()

    # The two queries we are racing
    query_standard = """
        SELECT date_trunc('hour', tick_time) AS hour_bucket,
               MAX(price) AS high_price, MIN(price) AS low_price, SUM(volume) AS total_volume
        FROM standard_market_ticks
        WHERE symbol = 'AAPL'
        GROUP BY hour_bucket ORDER BY hour_bucket;
    """
    
    query_hypertable = """
        SELECT time_bucket('1 hour', bucket) AS hour_bucket,
               MAX(high_price) AS high_price, MIN(low_price) AS low_price, SUM(total_volume) AS total_volume
        FROM market_1m_summaries
        WHERE symbol = 'AAPL'
        GROUP BY hour_bucket ORDER BY hour_bucket;
    """

    def test_query(query, name, runs=100):
        print(f"Running test for {name} ({runs} iterations)...")
        times = []
        # Run a warmup query to cache memory, just like a real production environment
        cursor.execute(query) 
        
        for i in range(runs):
            start = time.time()
            cursor.execute(query)
            # Fetching ensures the database actually completes the data transfer
            cursor.fetchall() 
            end = time.time()
            times.append((end - start) * 1000) # Convert to milliseconds
            
        avg_time = sum(times) / len(times)
        return avg_time

    # Run the tests
    std_avg = test_query(query_standard, "Standard PostgreSQL Table")
    hyp_avg = test_query(query_hypertable, "TimescaleDB Hypertable")

    # Log the results to a file for the final report
    with open("benchmark_results.txt", "w") as f:
        report = (
            "--- FINAL BENCHMARKING RESULTS (7.5 Million Rows) ---\n"
            f"Standard Table Average Execution: {std_avg:.2f} ms\n"
            f"Hypertable Average Execution:     {hyp_avg:.2f} ms\n"
            f"Performance Gain: Hypertable is {(std_avg/hyp_avg - 1)*100:.1f}% faster.\n"
        )
        print("\n" + report)
        f.write(report)

    cursor.close()
    conn.close()

if __name__ == "__main__":
    run_benchmark()
