from kafka import KafkaProducer
import json

producer = KafkaProducer(
    bootstrap_servers='localhost:9092',
    value_serializer=lambda v: json.dumps(v).encode('utf-8')
)


message = {"symbol": "BTCUSDT", "price": 67000.5}
producer.send("binance.symbol_prices", value=message)
producer.flush()
print("simulated")