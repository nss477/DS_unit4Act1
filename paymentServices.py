from flask import Flask, request, jsonify

app = Flask(__name__)
payments = {}

@app.route("/prepare-payment", methods=["POST"])
def prepare_payment():
    data = request.json
    txn_id = data["txn_id"]
    amount = data["amount"]

    payments[txn_id] = "PREPARED"
    return jsonify({"status": "YES"})

@app.route("/commit-payment", methods=["POST"])
def commit_payment():
    txn_id = request.json["txn_id"]
    payments[txn_id] = "COMMITTED"
    return jsonify({"status": "COMMITTED"})

@app.route("/rollback-payment", methods=["POST"])
def rollback_payment():
    txn_id = request.json["txn_id"]
    payments[txn_id] = "ABORTED"
    return jsonify({"status": "ABORTED"})

if __name__ == "__main__":
    app.run(port=6001)
