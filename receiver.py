import socket
import psycopg2
import traceback
from datetime import datetime, timedelta, timezone

# ==========================================
# CONFIGURATION
# ==========================================
DB_HOST = "localhost"
DB_PORT = "5433"
DB_NAME = "quant_lab_db"
DB_USER = "postgres"
DB_PASS = "quantpassword"

SOCKET_HOST = "0.0.0.0"
SOCKET_PORT = 9000

def start_gateway():
    print("Initializing Python Database Gateway...")
    
    try:
        conn = psycopg2.connect(
            dbname=DB_NAME,
            user=DB_USER,
            password=DB_PASS,
            host=DB_HOST,
            port=DB_PORT
        )
        conn.autocommit = True  
        cursor = conn.cursor()
        print("[OK] Connected to TimescaleDB.")
    except Exception as e:
        print(f"[FAIL] Database connection failed: {e}")
        return

    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1) 
    
    try:
        server_socket.bind((SOCKET_HOST, SOCKET_PORT))
        server_socket.listen(1)
        print(f"[OK] TCP Gateway listening on port {SOCKET_PORT}...")
        
        while True:
            client_socket, addr = server_socket.accept()
            print(f"[NETWORK] C-Simulator connected from {addr}")
            
            try:
                stream = client_socket.makefile('r')
                batch_count = 0
                
                # Start exactly 30 minutes in the past
                current_sim_time = datetime.now(timezone.utc) - timedelta(minutes=30) 
                
                for row in stream:
                    row = row.strip()
                    if not row: continue
                    
                    parts = row.split(',')
                    
                    if len(parts) >= 4:
                        symbol = parts[1].strip()
                        price = float(parts[2].strip())
                        volume = int(parts[3].strip())
                    elif len(parts) == 3:
                        symbol = parts[0].strip()
                        price = float(parts[1].strip())
                        volume = int(parts[2].strip())
                    else:
                        continue 
                    
                    # Add exactly 12 milliseconds per row to sequence them perfectly
                    current_sim_time += timedelta(milliseconds=12)
                    
                    cursor.execute("""
                        INSERT INTO market_ticks (tick_time, symbol, price, volume) 
                        VALUES (%s, %s, %s, %s)
                    """, (current_sim_time, symbol, price, volume))
                    
                    batch_count += 1
                    
                    if batch_count % 5000 == 0:
                        try:
                            cursor.execute("""
                                SELECT close_price, macd_value, trading_signal 
                                FROM live_trading_signals 
                                WHERE symbol = 'AAPL' 
                                ORDER BY bucket DESC 
                                LIMIT 1;
                            """)
                            signal_data = cursor.fetchone()
                            
                            if signal_data:
                                current_price, macd_val, signal = signal_data
                                
                                if signal != 'HOLD':
                                    print(f"\n=========================================")
                                    print(f"    ALGO ALERT: {signal} ")
                                    print(f"    Asset: AAPL | Price: ${current_price:.2f}")
                                    print(f"    MACD Histogram: {macd_val}")
                                    print(f"=========================================\n")
                                else:
                                    print(f"[INGEST] Streamed {batch_count} ticks... MACD: {macd_val} (HOLD)")
                            else:
                                print(f"[INGEST] Streamed {batch_count} ticks... (Calculating Averages...)")
                        except Exception as alert_e:
                            print(f"[DEBUG SQL ERROR] {alert_e}")
                            
                print(f"[SUCCESS] Stream complete. Total ticks: {batch_count}")
                
            except Exception as e:
                print(f"[ERROR] Ingestion error: {e}")
                traceback.print_exc()
            finally:
                client_socket.close()
                print("[NETWORK] Connection closed. Waiting for next stream...")

    except KeyboardInterrupt:
        print("\n[SHUTDOWN] Closing gateway...")
    finally:
        server_socket.close()
        cursor.close()
        conn.close()

if __name__ == "__main__":
    start_gateway()
