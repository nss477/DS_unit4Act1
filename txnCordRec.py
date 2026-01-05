from flask import Flask, request, jsonify
import requests
import uuid
import json
import os
import time

app = Flask(__name__)

LOG_FILE = "transaction_log.json"
TIMEOUT = 2
RETRIES = 2

PAYMENT_SERVICE = "http://localhost:6001"
INVENTORY_SERVICE = "http://localhost:6002"

# ---------- LOG HANDLING ----------

def load_log():
    if os.path.exists(LOG_FILE):
        with open(LOG_FILE, "r") as f:
            return json.load(f)
    return {}

def save_log(log):
    with open(LOG_FILE, "w") as f:
        json.dump(log, f, indent=2)

transaction_log = load_log()

# ---------- PARTICIPANT SELECTION ----------

def select_participants(data):
    participants = []
    if data["payment_type"] == "ONLINE":
        participants.append("payment")
    if data["product_type"] == "PHYSICAL":
        participants.append("inventory")
    return participants

# ---------- SAFE REQUEST ----------

def safe_post(url, payload):
    for _ in range(RETRIES):
        try:
            r = requests.post(url, json=payload, timeout=TIMEOUT)
            return r.json()
        except:
            time.sleep(1)
    return {"status": "NO"}

# ---------- TRANSACTION API ----------

@app.route("/start-transaction", methods=["POST"])
def start_transaction():
    data = request.json
    txn_id = str(uuid.uuid4())

    participants = select_participants(data)

    transaction_log[txn_id] = {
        "participants": participants,
        "status": "STARTED"
    }
    save_log(transaction_log)

    # -------- PREPARE PHASE --------
    prepare_results = []

    for p in participants:
        if p == "payment":
            res = safe_post(
                f"{PAYMENT_SERVICE}/prepare-payment",
                {"txn_id": txn_id, "amount": data["amount"]}
            )
        else:
            res = safe_post(
                f"{INVENTORY_SERVICE}/prepare-inventory",
                {"product": data["product"]}
            )

        prepare_results.append(res["status"])

    # -------- DECISION --------
    if all(r == "YES" for r in prepare_results):
        transaction_log[txn_id]["status"] = "PREPARED"
        save_log(transaction_log)
        commit(txn_id, participants, data)
    else:
        abort(txn_id, participants)

    return jsonify({
        "transaction_id": txn_id,
        "status": transaction_log[txn_id]["status"]
    })

# ---------- COMMIT & ABORT ----------

def commit(txn_id, participants, data):
    for p in participants:
        if p == "payment":
            safe_post(
                f"{PAYMENT_SERVICE}/commit-payment",
                {"txn_id": txn_id}
            )
        else:
            safe_post(
                f"{INVENTORY_SERVICE}/commit-inventory",
                {"product": data["product"]}
            )

    transaction_log[txn_id]["status"] = "COMMITTED"
    save_log(transaction_log)

def abort(txn_id, participants):
    for p in participants:
        if p == "payment":
            safe_post(
                f"{PAYMENT_SERVICE}/rollback-payment",
                {"txn_id": txn_id}
            )
        else:
            safe_post(
                f"{INVENTORY_SERVICE}/rollback-inventory",
                {}
            )

    transaction_log[txn_id]["status"] = "ABORTED"
    save_log(transaction_log)

# ---------- RECOVERY ON RESTART ----------

def recover_transactions():
    print("Recovering incomplete transactions...")
    for txn_id, txn in transaction_log.items():
        if txn["status"] == "PREPARED":
            abort(txn_id, txn["participants"])


if __name__ == "__main__":
    app.run(port=6005)
