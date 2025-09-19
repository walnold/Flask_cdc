from flask import Flask, jsonify
from flask_sqlalchemy import SQLAlchemy
from models import db, SymbolPrice
import requests
import config

def create_app():
    app = Flask(__name__)
    app.config.from_object(config)
    db.init_app(app)

    with app.app_context():
        db.create_all()

    @app.route("/fetch-prices", methods=["GET"])
    def fetch_prices():
        url = "https://api.binance.com/api/v3/ticker/price"
        response = requests.get(url)
        data = response.json()

        # Save to DB
        for item in data:
            record = SymbolPrice(symbol=item["symbol"], price=float(item["price"]))
            db.session.add(record)
        db.session.commit()

        return jsonify({"status": "success", "records_inserted": len(data)})

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(debug=True)
