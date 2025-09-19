from flask import Flask, jsonify
from kafka import KafkaConsumer
import threading
import json

app = Flask(__name__)

# In-memory storage for latest prices
latest_prices = {}

def consume_kafka():
    consumer = KafkaConsumer(
        "binance.symbol_prices",
        bootstrap_servers="localhost:9092",
        auto_offset_reset="earliest",
        enable_auto_commit=True,
        group_id="flask-consumer",
        value_deserializer=lambda x: json.loads(x.decode("utf-8"))
    )

    for message in consumer:
        payload = message.value
        # Debezium format → extract the "after" values
        if "payload" in payload and "after" in payload["payload"]:
            data = payload["payload"]["after"]
            symbol = data["symbol"]
            price = float(data["price"])
            latest_prices[symbol] = price


@app.route("/latest-prices", methods=["GET"])
def get_prices():
    return jsonify(latest_prices)


@app.route("/latest-price/<symbol>", methods=["GET"])
def get_price(symbol):
    price = latest_prices.get(symbol.upper())
    if price:
        return jsonify({symbol: price})
    else:
        return jsonify({"error": "Symbol not found"}), 404


if __name__ == "__main__":
    # Run Kafka consumer in a background thread
    t = threading.Thread(target=consume_kafka, daemon=True)
    t.start()

    app.run(port=5001, debug=True)
