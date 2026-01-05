import requests
import time

URL = "http://localhost:6003/start-transaction"  # Classical
# URL = "http://localhost:6004/start-transaction"  # Optimized

payload = {
    "product": "laptop",
    "amount": 50000,
    "payment_type": "ONLINE",
    "product_type": "PHYSICAL"
}

latencies = []

for i in range(20):
    start = time.time()
    requests.post(URL, json=payload)
    end = time.time()
    latencies.append(end - start)

avg_latency = sum(latencies) / len(latencies)
print("Average Latency:", avg_latency)
