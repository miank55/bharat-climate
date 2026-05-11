import requests
import time

url = "http://localhost:8000/advisory"
payload = {
    "image_path": "data/sample_images/heatwave_sample.jpg",
    "district": "Maharashtra",
    "hazard_type": "HEATWAVE",
}

for i in range(20):
    try:
        r = requests.post(url, json=payload, timeout=30)
        print(r.status_code)
        print(r.text)
        break
    except Exception as e:
        print("attempt", i, "failed:", e)
        time.sleep(1)
