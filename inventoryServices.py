from flask import Flask, request, jsonify

app = Flask(__name__)

inventory = {
    "laptop": 10,
    "phone": 20
}

@app.route("/prepare-inventory", methods=["POST"])
def prepare_inventory():
    data = request.json
    product = data["product"]

    if inventory.get(product, 0) > 0:
        return jsonify({"status": "YES"})
    else:
        return jsonify({"status": "NO"})

@app.route("/commit-inventory", methods=["POST"])
def commit_inventory():
    product = request.json["product"]
    inventory[product] -= 1
    return jsonify({"status": "COMMITTED"})

@app.route("/rollback-inventory", methods=["POST"])
def rollback_inventory():
    return jsonify({"status": "ABORTED"})

if __name__ == "__main__":
    app.run(port=6002)
