import requests
import time

URL = "http://localhost:6004/start-transaction"
payload = {
    "product": "laptop",
    "amount": 0,
    "payment_type": "COD",
    "product_type": "PHYSICAL"
}

start = time.time()

for i in range(30):
    requests.post(URL, json=payload)

end = time.time()

throughput = 30 / (end - start)
print("Throughput (txn/sec):", throughput)
