from flask import Flask, request, jsonify
import requests
import uuid
import datetime

app = Flask(__name__)

# Transaction Log
transaction_log = {}

PAYMENT_SERVICE = "http://localhost:6001"
INVENTORY_SERVICE = "http://localhost:6002"

@app.route("/start-transaction", methods=["POST"])
def start_transaction():
    data = request.json
    txn_id = str(uuid.uuid4())

    transaction_log[txn_id] = {
        "status": "STARTED",
        "time": str(datetime.datetime.now()),
        "responses": {}
    }

    # -------- PHASE 1: PREPARE --------
    payment_response = requests.post(
        f"{PAYMENT_SERVICE}/prepare-payment",
        json={"txn_id": txn_id, "amount": data["amount"]}
    ).json()

    inventory_response = requests.post(
        f"{INVENTORY_SERVICE}/prepare-inventory",
        json={"product": data["product"]}
    ).json()

    transaction_log[txn_id]["responses"]["payment"] = payment_response["status"]
    transaction_log[txn_id]["responses"]["inventory"] = inventory_response["status"]

    # -------- DECISION --------
    if payment_response["status"] == "YES" and inventory_response["status"] == "YES":
        decision = "COMMIT"
        commit_transaction(txn_id, data["product"])
    else:
        decision = "ABORT"
        abort_transaction(txn_id)

    transaction_log[txn_id]["status"] = decision

    return jsonify({
        "transaction_id": txn_id,
        "decision": decision,
        "log": transaction_log[txn_id]
    })

def commit_transaction(txn_id, product):
    requests.post(
        f"{PAYMENT_SERVICE}/commit-payment",
        json={"txn_id": txn_id}
    )

    requests.post(
        f"{INVENTORY_SERVICE}/commit-inventory",
        json={"product": product}
    )

def abort_transaction(txn_id):
    requests.post(
        f"{PAYMENT_SERVICE}/rollback-payment",
        json={"txn_id": txn_id}
    )

    requests.post(
        f"{INVENTORY_SERVICE}/rollback-inventory",
        json={}
    )

if __name__ == "__main__":
    app.run(port=6003)
