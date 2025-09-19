from kafka import KafkaProducer
import psycopg2
import json
import time

producer = KafkaProducer(
    bootstrap_servers="localhost:9092",
    value_serializer=lambda v: json.dumps(v).encode("utf-8")
)

def fetch_from_db():
    conn = psycopg2.connect(
        dbname="binance_db",
        user="postgres",
        password="12345",
        host="localhost",
        port=5432
    )
    cur = conn.cursor()
    cur.execute("SELECT symbol, price, timestamp FROM symbol_prices ORDER BY id DESC LIMIT 5;")
    rows = cur.fetchall()
    conn.close()
    return rows

while True:
    rows = fetch_from_db()
    for row in rows:
        message = {"symbol": row[0], "price": float(row[1]), "timestamp": str(row[2])}
        producer.send("binance.symbol_prices", value=message)
        print("Sent:", message)
    producer.flush()
    time.sleep(5)
