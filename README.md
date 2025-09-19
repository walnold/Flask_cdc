# Documentation Guide: PostgreSQL + Kafka CDC Project (Without Docker) V1

## Prequisites
- Ubuntu/ WSL environment
- PostgreSQL 14+ installed and running
- Apache Kafka Installed (downloaded from [Apache Kafka](Kafka.apache.org))
- Python 3.12+ with venv and dependancies:

```
pip install psycopg2 kafka-python

```
## Preparing PostgreSQL for CDC (Logical Replication)
**1. Edit PostgreSQL config file:**

```
sudo nano /etc/postgresql/17/main/postgresql.conf
```

**Enable WAL (Write-Ahead Log) logical replication:**

```
    wal_level = logical
    max_wal_senders = 5
    max_replication_slots = 5

```

**2. Edit** *pg_hba.conf* **to allow replication:**

Add line:

```
host replication postgres 127.0.0.1/21 md5

```
**3. Restart PostgreSQL:**

```
sudo systemctl restart postgresql
```

**4. Create test database and table:**
```
    CREATE DATABASE binance_db;
    \c binance_db;
    CREATE TABLE symbol_prices (
        id SERIAL PRIMARY KEY,
        symbol VARCHAR(10),
        price DECIMAL,
        tumestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

```

**5. Insert sample data:**
```
INSERT INTO symbol_prices(symbol, price) VALUES ('BTCUSDT', 45000.50), ('ETHUSDT', 3200.50);
```

## 2. Start Kafka Services
**1. Start Zookeeper:**
```
bin/zookeeper-server-start.sh config/zookeeper.properties
```
**2. Start Kafka broker:**
```
    bin/kafka-server-start.sh config/server.properties
```
**3. Create a topic for symbol prices:**
```
    bin/kafka-topics.sh --create --topic binance.symbol_prices \
    --bootstrap-server localhost:9092 --partitions 1 --replication-factor 1
```
**4. Verify topic:**
```
bin/kafka-topics.sh --list --bootstrap-server localhost:9092
```

## 3. Project Structure
```
FLASK_CDC/
│
├── binance_app/
│   ├── app.py
│   ├── config.py
│   ├── models.py
│   └── requirements.txt
│
├── consumer_app/
│   ├── consumer_app.py   
│   ├── producer_app.py   
│   └── requirements.txt
│
├── flask_cdc/            
├── sample.py
└── .gitignore

```

##5. Python Producer (Publishing DB Rows to Kafka)
```
python3 consumer_app/producer_app.py
```
## 6. Verifying Producer with Kafka Consumer
```
bin/kafka-console-consumer.sh \
  --bootstrap-server localhost:9092 \
  --topic binance.symbol_prices \
  --from-beginning

```
Expected output (messages from Postgres):

```
{"id": 1, "symbol": "BTCUSDT", "price": "45000.50", "timestamp": "2025-09-19 18:00:00"}
{"id": 2, "symbol": "ETHUSDT", "price": "3200.25", "timestamp": "2025-09-19 18:00:00"}
```
## Achievements 
- Configure Postgres for logical replication (CDC-ready).
- Installed and started Kafka & Zookeeper (native, no Docker)
- Created Kafka topic for symbol prices.
- Built a Python producer that fetches DB rows and sends them to kafka.
- Successifylly consumed messages from kafka topic using console consumer.

## Next Steps (Improvements)
- Automate replication with Debezium instead of manual polling
- Add Docker Compose to containerize Kafka + Postgres + Debezium.
- Add monitor with Kafka UI/ Conduktor.









