from flask import Flask, request, jsonify
import uuid

app = Flask(__name__)

orders = {}

@app.route("/create-order", methods=["POST"])
def create_order():
    data = request.json
    order_id = str(uuid.uuid4())

    orders[order_id] = {
        "product": data["product"],
        "amount": data["amount"],
        "status": "PENDING"
    }

    return jsonify({
        "order_id": order_id,
        "status": "PENDING"
    })

@app.route("/orders", methods=["GET"])
def get_orders():
    return jsonify(orders)

if __name__ == "__main__":
    app.run(port=6000)
