import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from fastapi.testclient import TestClient
from app.main import app

def run_benchmark():
    with TestClient(app) as client:
        # 1. Health check
        res_health = client.get("/health")
        print(f"GET /health: {res_health.status_code} - {res_health.json()}")
        assert res_health.status_code == 200

        # 2. Ready check
        res_ready = client.get("/ready")
        print(f"GET /ready: {res_ready.status_code} - {res_ready.json()}")
        assert res_ready.status_code == 200

        # 3. Docs check
        res_docs = client.get("/docs")
        print(f"GET /docs: {res_docs.status_code}")
        assert res_docs.status_code == 200

        # 4. Predict endpoint (First call - ONNX Inference)
        image_path = Path(__file__).resolve().parent.parent.parent / "test_images" / "tomato.JPG"
        with open(image_path, "rb") as f:
            image_bytes = f.read()

        t0 = time.perf_counter()
        res_predict1 = client.post(
            "/predict",
            files={"file": ("tomato.JPG", image_bytes, "image/jpeg")}
        )
        t1 = time.perf_counter()
        latency_ms_1 = (t1 - t0) * 1000

        print(f"\n--- First Prediction (Cold/Cache Miss) ---")
        print(f"Status Code: {res_predict1.status_code}")
        print(f"Latency: {latency_ms_1:.2f} ms")
        print(f"Response: {res_predict1.json()}")

        # 5. Predict endpoint (Second call - Cache Hit)
        t0 = time.perf_counter()
        res_predict2 = client.post(
            "/predict",
            files={"file": ("tomato.JPG", image_bytes, "image/jpeg")}
        )
        t1 = time.perf_counter()
        latency_ms_2 = (t1 - t0) * 1000

        print(f"\n--- Second Prediction (Cache Hit) ---")
        print(f"Status Code: {res_predict2.status_code}")
        print(f"Latency: {latency_ms_2:.2f} ms")
        print(f"Response: {res_predict2.json()}")

if __name__ == "__main__":
    run_benchmark()
