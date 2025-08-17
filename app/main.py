import os
from threading import Lock
from flask import Flask, jsonify, render_template , request, redirect , g, Response
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST
import time

app = Flask(
    __name__,
    template_folder=os.path.join(os.path.dirname(__file__), "templates")
)


_lock = Lock()
_counter = {"value": -1}  

def _bump() -> int:
    with _lock:
        _counter["value"] = (_counter["value"] + 1) % 10
        return _counter["value"]

def _reset() -> int:
    with _lock:
        _counter["value"] = -1
        return 0  

@app.get("/")
def index():
    count = _bump()
    return render_template("index.html", count=count)

@app.get("/reset")
def reset():
    _reset()
    
    if request.accept_mimetypes.accept_html:
        return redirect("/")
    
    return jsonify({"status": "ok", "counter": 0})

## Metrics endpoint
# Metrics
REQ_COUNT = Counter(
    'flask_requests_total',
    'Total HTTP requests',
    ['method', 'endpoint', 'http_status']
)
REQ_LATENCY = Histogram(
    'flask_request_latency_seconds',
    'Request latency in seconds',
    ['endpoint']
)

@app.before_request
def start_timer():
    g.start_time = time.time()

@app.after_request
def record_metrics(response):
    elapsed = time.time() - g.start_time
    endpoint = request.path
    REQ_LATENCY.labels(endpoint=endpoint).observe(elapsed)
    REQ_COUNT.labels(method=request.method, endpoint=endpoint, http_status=response.status_code).inc()
    return response

@app.route("/metrics")
def metrics():
    return Response(generate_latest(), mimetype=CONTENT_TYPE_LATEST)










if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.getenv("APP_PORT", "5000")),
        debug=True
    )
