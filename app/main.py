import os
from threading import Lock
from flask import Flask, jsonify, render_template , request, redirect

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

if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.getenv("APP_PORT", "5000")),
        debug=True
    )
