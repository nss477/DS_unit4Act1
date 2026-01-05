from flask import Flask, request, jsonify
import requests
import uuid
import datetime

app = Flask(__name__)

transaction_log = {}

PAYMENT_SERVICE = "http://localhost:6001"
INVENTORY_SERVICE = "http://localhost:6002"

@app.route("/start-transaction", methods=["POST"])
def start_transaction():
    data = request.json
    txn_id = str(uuid.uuid4())

    participants = select_participants(data)

    transaction_log[txn_id] = {
        "participants": participants,
        "status": "STARTED",
        "responses": {},
        "time": str(datetime.datetime.now())
    }

    # ---------- PREPARE PHASE ----------
    prepare_results = []

    for service in participants:
        response = call_prepare(service, txn_id, data)
        transaction_log[txn_id]["responses"][service] = response
        prepare_results.append(response)

    # ---------- DECISION ----------
    if all(r == "YES" for r in prepare_results):
        decision = "COMMIT"
        for service in participants:
            call_commit(service, txn_id, data)
    else:
        decision = "ABORT"
        for service in participants:
            call_abort(service, txn_id)

    transaction_log[txn_id]["status"] = decision

    return jsonify({
        "transaction_id": txn_id,
        "decision": decision,
        "log": transaction_log[txn_id]
    })

# ---------------- HELPER FUNCTIONS ----------------

def select_participants(data):
    participants = []

    if data["payment_type"] == "ONLINE":
        participants.append("payment")

    if data["product_type"] == "PHYSICAL":
        participants.append("inventory")

    return participants

def call_prepare(service, txn_id, data):
    if service == "payment":
        res = requests.post(
            f"{PAYMENT_SERVICE}/prepare-payment",
            json={"txn_id": txn_id, "amount": data["amount"]}
        ).json()
        return res["status"]

    if service == "inventory":
        res = requests.post(
            f"{INVENTORY_SERVICE}/prepare-inventory",
            json={"product": data["product"]}
        ).json()
        return res["status"]

def call_commit(service, txn_id, data):
    if service == "payment":
        requests.post(
            f"{PAYMENT_SERVICE}/commit-payment",
            json={"txn_id": txn_id}
        )

    if service == "inventory":
        requests.post(
            f"{INVENTORY_SERVICE}/commit-inventory",
            json={"product": data["product"]}
        )

def call_abort(service, txn_id):
    if service == "payment":
        requests.post(
            f"{PAYMENT_SERVICE}/rollback-payment",
            json={"txn_id": txn_id}
        )

    if service == "inventory":
        requests.post(
            f"{INVENTORY_SERVICE}/rollback-inventory",
            json={}
        )

if __name__ == "__main__":
    app.run(port=6004)
